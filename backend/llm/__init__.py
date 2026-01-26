"""
LLM 模块
"""
from .client import (
    LLMClient, 
    get_llm_client, 
    ask_about_heritage,
    HERITAGE_SYSTEM_PROMPT,
    HERITAGE_PROMPT_TEMPLATE,
    FUND_SYSTEM_PROMPT,
    FUND_PROMPT_TEMPLATE,
)

__all__ = [
    'LLMClient', 
    'get_llm_client', 
    'ask_about_heritage',
    'HERITAGE_SYSTEM_PROMPT',
    'HERITAGE_PROMPT_TEMPLATE',
    'FUND_SYSTEM_PROMPT',
    'FUND_PROMPT_TEMPLATE',
]
