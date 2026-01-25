"""
LLM 调用模块
支持多种大语言模型的调用
"""
import os
from typing import AsyncGenerator, Optional

import httpx
from dotenv import load_dotenv

from ..common.logger import get_llm_logger

# 加载环境变量
load_dotenv()

logger = get_llm_logger()


class LLMClient:
    """
    LLM 客户端

    支持的模型：
    - MiniMax-M2.1
    - 可扩展支持其他模型
    """

    # MiniMax API 配置
    MINIMAX_API_URL = "https://api.minimax.chat/v1/text/chatcompletion_v2"

    def __init__(self):
        self.model_name = os.getenv("LLM_MODEL_NAME", "MiniMax-M2.1")
        self.api_key = os.getenv("LLM_API_KEY", "")

        if not self.api_key:
            logger.warning("LLM_API_KEY 未配置，LLM 功能不可用")

    async def chat(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> str:
        """
        发送聊天请求（非流式）

        Args:
            prompt: 用户输入
            system_prompt: 系统提示词
            temperature: 温度参数
            max_tokens: 最大生成 token 数

        Returns:
            模型生成的文本
        """
        if not self.api_key:
            return "LLM 服务未配置"

        logger.info(f"发送请求到 {self.model_name}")

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})
                messages.append({"role": "user", "content": prompt})

                response = await client.post(
                    self.MINIMAX_API_URL,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model_name,
                        "messages": messages,
                        "temperature": temperature,
                        "max_tokens": max_tokens,
                        "stream": False
                    }
                )

                if response.status_code == 200:
                    data = response.json()
                    content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
                    logger.info(f"请求成功，返回 {len(content)} 字符")
                    return content
                else:
                    error_msg = f"API 错误: {response.status_code} - {response.text}"
                    logger.error(error_msg)
                    return error_msg

        except Exception as e:
            error_msg = f"请求失败: {str(e)}"
            logger.error(error_msg)
            return error_msg

    async def chat_stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
    ) -> AsyncGenerator[str, None]:
        """
        发送聊天请求（流式）

        Args:
            prompt: 用户输入
            system_prompt: 系统提示词
            temperature: 温度参数
            max_tokens: 最大生成 token 数

        Yields:
            生成的文本片段
        """
        if not self.api_key:
            yield "LLM 服务未配置"
            return

        logger.info(f"发送流式请求到 {self.model_name}")

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})
                messages.append({"role": "user", "content": prompt})

                async with client.stream(
                    "POST",
                    self.MINIMAX_API_URL,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model_name,
                        "messages": messages,
                        "temperature": temperature,
                        "max_tokens": max_tokens,
                        "stream": True
                    }
                ) as response:
                    if response.status_code != 200:
                        error_text = await response.aread()
                        error_msg = f"API 错误: {response.status_code}"
                        logger.error(error_msg)
                        yield error_msg
                        return

                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data_str = line[6:]
                            if data_str == "[DONE]":
                                break

                            try:
                                import json
                                data = json.loads(data_str)
                                delta = data.get("choices", [{}])[0].get("delta", {})
                                content = delta.get("content", "")
                                if content:
                                    yield content
                            except json.JSONDecodeError:
                                continue

                logger.info("流式请求完成")

        except Exception as e:
            error_msg = f"请求失败: {str(e)}"
            logger.error(error_msg)
            yield error_msg


# 世界遗产提示词模板
HERITAGE_SYSTEM_PROMPT = """你是一位专业的世界遗产专家和旅行顾问。请用简洁、专业的语言回答用户关于世界遗产的问题。
回答应包含以下方面（如适用）：
1. 遗产简介和历史背景
2. 主要特色和亮点
3. 最佳游览时间
4. 交通方式
5. 门票和开放时间
6. 游览建议

请用中文回答，保持信息准确、实用。"""

HERITAGE_PROMPT_TEMPLATE = """请介绍世界遗产「{name}」（位于{country}），包括其简介、特色、交通方式和游览建议。"""


# 单例客户端
_client: Optional[LLMClient] = None


def get_llm_client() -> LLMClient:
    """获取 LLM 客户端单例"""
    global _client
    if _client is None:
        _client = LLMClient()
    return _client


async def ask_about_heritage(name: str, country: str, stream: bool = True):
    """
    询问关于世界遗产的信息

    Args:
        name: 遗产名称
        country: 所在国家
        stream: 是否使用流式返回

    Returns:
        如果 stream=False，返回完整文本
        如果 stream=True，返回 AsyncGenerator
    """
    client = get_llm_client()
    prompt = HERITAGE_PROMPT_TEMPLATE.format(name=name, country=country)

    if stream:
        return client.chat_stream(prompt, HERITAGE_SYSTEM_PROMPT)
    else:
        return await client.chat(prompt, HERITAGE_SYSTEM_PROMPT)
