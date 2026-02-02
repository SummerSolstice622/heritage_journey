"""
LLM 模块
"""

from .base_client import BaseLLMClient
from .prompts import (
    FUND_PROMPT_TEMPLATE,
    FUND_SYSTEM_PROMPT,
    HERITAGE_PROMPT_TEMPLATE,
    HERITAGE_SYSTEM_PROMPT,
    MOVIE_PROMPT_TEMPLATE,
    MOVIE_SYSTEM_PROMPT,
)
from .services import FundLLMService, HeritageLLMService, MovieLLMService

# 单例客户端
_client = None


def get_llm_client() -> BaseLLMClient:
    """获取 LLM 客户端单例"""
    global _client
    if _client is None:
        _client = BaseLLMClient()
    return _client


# 便捷函数
async def ask_about_heritage(name: str, country: str, stream: bool = True):
    """询问关于世界遗产的信息"""
    service = HeritageLLMService(get_llm_client())
    return await service.ask(name, country, stream)


async def ask_about_fund(code: str, name: str, stream: bool = True):
    """询问关于基金的信息"""
    service = FundLLMService(get_llm_client())
    return await service.ask(code, name, stream)


async def ask_about_movie(title: str, release_year: str = "", stream: bool = True):
    """询问关于电影的信息"""
    service = MovieLLMService(get_llm_client())
    return await service.ask(title, release_year, stream)


# 兼容旧接口
LLMClient = BaseLLMClient


__all__ = [
    "BaseLLMClient",
    "LLMClient",
    "HeritageLLMService",
    "FundLLMService",
    "MovieLLMService",
    "get_llm_client",
    "ask_about_heritage",
    "ask_about_fund",
    "ask_about_movie",
    "HERITAGE_SYSTEM_PROMPT",
    "HERITAGE_PROMPT_TEMPLATE",
    "FUND_SYSTEM_PROMPT",
    "FUND_PROMPT_TEMPLATE",
    "MOVIE_SYSTEM_PROMPT",
    "MOVIE_PROMPT_TEMPLATE",
]
