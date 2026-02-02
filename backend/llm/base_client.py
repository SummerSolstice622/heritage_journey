"""
LLM 基础客户端
"""

import json
from typing import AsyncGenerator, Optional

import httpx

from ..common.logger import get_llm_logger
from .config import (
    DEFAULT_API_KEY,
    DEFAULT_MAX_TOKENS,
    DEFAULT_MODEL_NAME,
    DEFAULT_TEMPERATURE,
    DEFAULT_TIMEOUT,
    MINIMAX_API_URL,
    STREAM_TIMEOUT,
)

logger = get_llm_logger()


class BaseLLMClient:
    """
    LLM 基础客户端

    支持的模型：
    - MiniMax-M2.1
    - 可扩展支持其他模型
    """

    def __init__(self, model_name: str = "", api_key: str = ""):
        self.model_name = model_name or DEFAULT_MODEL_NAME
        self.api_key = api_key or DEFAULT_API_KEY

        if not self.api_key:
            logger.warning("LLM_API_KEY 未配置，LLM 功能不可用")

    async def chat(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = DEFAULT_TEMPERATURE,
        max_tokens: int = DEFAULT_MAX_TOKENS,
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
            async with httpx.AsyncClient(timeout=DEFAULT_TIMEOUT) as client:
                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})
                messages.append({"role": "user", "content": prompt})

                response = await client.post(
                    MINIMAX_API_URL,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": self.model_name,
                        "messages": messages,
                        "temperature": temperature,
                        "max_tokens": max_tokens,
                        "stream": False,
                    },
                )

                if response.status_code == 200:
                    data = response.json()
                    content = (
                        data.get("choices", [{}])[0]
                        .get("message", {})
                        .get("content", "")
                    )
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
        temperature: float = DEFAULT_TEMPERATURE,
        max_tokens: int = DEFAULT_MAX_TOKENS,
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
            async with httpx.AsyncClient(timeout=STREAM_TIMEOUT) as client:
                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})
                messages.append({"role": "user", "content": prompt})

                async with client.stream(
                    "POST",
                    MINIMAX_API_URL,
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": self.model_name,
                        "messages": messages,
                        "temperature": temperature,
                        "max_tokens": max_tokens,
                        "stream": True,
                    },
                ) as response:
                    if response.status_code != 200:
                        await response.aread()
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
