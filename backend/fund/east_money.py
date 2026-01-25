"""
东方财富 API 客户端
用于获取基金净值数据
返回原始数据，由 builder 进行处理
"""
import asyncio
import json
import re
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

import aiohttp


class EastMoneyClient:
    """东方财富 API 客户端"""

    BASE_URL = "http://fund.eastmoney.com"

    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None

    async def get_session(self) -> aiohttp.ClientSession:
        """获取或创建 HTTP 会话"""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession(
                headers={
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
                    "Accept": "*/*",
                    "Referer": "http://fund.eastmoney.com/",
                }
            )
        return self.session

    async def close(self):
        """关闭会话"""
        if self.session and not self.session.closed:
            await self.session.close()
            self.session = None

    async def get_all_funds(self) -> List[Tuple[str, str, str, str, str]]:
        """
        获取所有基金列表
        从 http://fund.eastmoney.com/js/fundcode_search.js 获取

        Returns:
            List[Tuple]: 基金列表 [(code, name, pinyin_full, pinyin_short, type_)]
        """
        session = await self.get_session()
        url = f"{self.BASE_URL}/js/fundcode_search.js"

        try:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=30)) as response:
                if response.status == 200:
                    text = await response.text()
                    text = text.replace('var r = ', '')

                    # 提取基金信息，返回原始元组数据
                    pattern = r'"(\d{6})","([^"]+)","([^"]+)","([^"]+)","([^"]+)"'
                    matches = re.findall(pattern, text)

                    # 返回元组列表，每个元素包含5个字段
                    return matches
                else:
                    return []
        except Exception as e:
            print(f"获取基金列表失败: {e}")
            return []

    async def get_fund_detail_raw(self, fund_code: str) -> Optional[str]:
        """
        获取基金详情原始响应文本

        Args:
            fund_code: 基金代码

        Returns:
            str: 原始响应文本，失败返回 None
        """
        session = await self.get_session()
        url = f"{self.BASE_URL}/pingzhongdata/{fund_code}.js"

        try:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                if response.status == 200:
                    text = await response.text(encoding='utf-8')
                    return text
                else:
                    return None
        except Exception as e:
            print(f"获取基金详情失败 {fund_code}: {e}")
            return None


# 单例客户端
_client: Optional[EastMoneyClient] = None


async def get_client() -> EastMoneyClient:
    """获取东方财富客户端单例"""
    global _client
    if _client is None:
        _client = EastMoneyClient()
    return _client


async def close_client():
    """关闭客户端"""
    global _client
    if _client:
        await _client.close()
        _client = None
