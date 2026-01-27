"""
LLM API 路由
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from ..llm import (
    ask_about_heritage, 
    get_llm_client,
    FUND_SYSTEM_PROMPT,
    FUND_PROMPT_TEMPLATE,
)

router = APIRouter(prefix="/llm", tags=["LLM"])


class HeritageChatRequest(BaseModel):
    """世界遗产聊天请求"""
    name: str
    country: str


class FundChatRequest(BaseModel):
    """基金聊天请求"""
    code: str
    name: str


class ChatRequest(BaseModel):
    """通用聊天请求"""
    prompt: str
    system_prompt: str | None = None


@router.post("/heritage/chat")
async def chat_about_heritage(request: HeritageChatRequest):
    """
    询问关于世界遗产的信息（非流式）
    """
    try:
        result = await ask_about_heritage(request.name, request.country, stream=False)
        return {"success": True, "content": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/heritage/chat/stream")
async def chat_about_heritage_stream(request: HeritageChatRequest):
    """
    询问关于世界遗产的信息（流式）
    """
    try:
        async def generate():
            generator = await ask_about_heritage(request.name, request.country, stream=True)
            async for chunk in generator:
                yield f"data: {chunk}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(
            generate(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat")
async def general_chat(request: ChatRequest):
    """通用聊天接口"""
    try:
        client = get_llm_client()
        result = await client.chat(request.prompt, request.system_prompt)
        return {"success": True, "content": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/fund/chat/stream")
async def chat_about_fund_stream(request: FundChatRequest):
    """
    询问关于基金的信息（流式）
    """
    try:
        async def generate():
            client = get_llm_client()
            prompt = FUND_PROMPT_TEMPLATE.format(code=request.code, name=request.name)

            generator = await client.chat_stream(prompt, FUND_SYSTEM_PROMPT)
            async for chunk in generator:
                yield f"data: {chunk}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(
            generate(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/fund/chat")
async def chat_about_fund(request: FundChatRequest):
    """
    询问关于基金的信息（非流式，更稳定）
    """
    try:
        client = get_llm_client()
        prompt = FUND_PROMPT_TEMPLATE.format(code=request.code, name=request.name)
        result = await client.chat(prompt, FUND_SYSTEM_PROMPT)
        return {"success": True, "content": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
def health_check():
    """健康检查"""
    client = get_llm_client()
    return {
        "status": "ok",
        "model": client.model_name,
        "configured": bool(client.api_key)
    }
