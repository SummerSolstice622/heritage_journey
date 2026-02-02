"""
领域特定的 LLM 服务
"""

from typing import AsyncGenerator, Optional, Union

from .base_client import BaseLLMClient
from .prompts import (
    FUND_PROMPT_TEMPLATE,
    FUND_SYSTEM_PROMPT,
    HERITAGE_PROMPT_TEMPLATE,
    HERITAGE_SYSTEM_PROMPT,
    MOVIE_PROMPT_TEMPLATE,
    MOVIE_SYSTEM_PROMPT,
)


class HeritageLLMService:
    """世界遗产 LLM 服务"""

    def __init__(self, client: Optional[BaseLLMClient] = None):
        self.client = client or BaseLLMClient()

    async def ask(
        self, name: str, country: str, stream: bool = True
    ) -> Union[str, AsyncGenerator[str, None]]:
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
        prompt = HERITAGE_PROMPT_TEMPLATE.format(name=name, country=country)

        if stream:
            return self.client.chat_stream(prompt, HERITAGE_SYSTEM_PROMPT)
        else:
            return await self.client.chat(prompt, HERITAGE_SYSTEM_PROMPT)


class FundLLMService:
    """基金 LLM 服务"""

    def __init__(self, client: Optional[BaseLLMClient] = None):
        self.client = client or BaseLLMClient()

    async def ask(
        self, code: str, name: str, stream: bool = True
    ) -> Union[str, AsyncGenerator[str, None]]:
        """
        询问关于基金的信息

        Args:
            code: 基金代码
            name: 基金名称
            stream: 是否使用流式返回

        Returns:
            如果 stream=False，返回完整文本
            如果 stream=True，返回 AsyncGenerator
        """
        prompt = FUND_PROMPT_TEMPLATE.format(code=code, name=name)

        if stream:
            return self.client.chat_stream(prompt, FUND_SYSTEM_PROMPT)
        else:
            return await self.client.chat(prompt, FUND_SYSTEM_PROMPT)


class MovieLLMService:
    """电影 LLM 服务"""

    def __init__(self, client: Optional[BaseLLMClient] = None):
        self.client = client or BaseLLMClient()

    async def ask(
        self, title: str, release_year: str = "", stream: bool = True
    ) -> Union[str, AsyncGenerator[str, None]]:
        """
        询问关于电影的信息

        Args:
            title: 电影标题
            release_year: 上映年份
            stream: 是否使用流式返回

        Returns:
            如果 stream=False，返回完整文本
            如果 stream=True，返回 AsyncGenerator
        """
        prompt = MOVIE_PROMPT_TEMPLATE.format(
            title=title, release_year=release_year or "未知"
        )

        if stream:
            return self.client.chat_stream(prompt, MOVIE_SYSTEM_PROMPT)
        else:
            return await self.client.chat(prompt, MOVIE_SYSTEM_PROMPT)
