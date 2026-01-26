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

# 基金提示词模板
FUND_SYSTEM_PROMPT = """你是一位专业的基金分析师和投资顾问，拥有丰富的基金产品研究经验。
请用通俗易懂的语言介绍基金产品，帮助普通投资者了解基金的基本情况。

回答要求：
1. 信息准确、客观中立
2. 语言简洁明了，避免过多专业术语
3. 适当提示投资风险
4. 不做投资建议，仅提供信息参考

请用中文回答。"""

FUND_PROMPT_TEMPLATE = """请介绍这只基金：

基金代码：{code}
基金名称：{name}

请从以下几个方面进行介绍：

1. **基金概述**
   - 基金类型（指数型/股票型/混合型/债券型等）
   - 成立时间和基金公司
   - 基金规模

2. **跟踪指数**（如果是指数基金）
   - 跟踪的指数名称和简介
   - 指数的编制方法和特点
   - 指数的主要成分股

3. **投资策略**
   - 投资目标
   - 投资范围和资产配置
   - 业绩比较基准

4. **费率结构**
   - 管理费率
   - 托管费率
   - 申购/赎回费率

5. **历史业绩**
   - 近期收益率表现
   - 与同类基金对比

6. **风险提示**
   - 该基金的主要风险因素
   - 适合的投资者类型

请基于公开信息进行介绍，保持客观中立。"""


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
