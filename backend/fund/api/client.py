"""
东方财富 API 客户端
用于获取基金净值数据
返回原始数据，由 builder 进行处理
"""

import asyncio
import re
from typing import List, Optional, Tuple

import aiohttp


class EastMoneyClient:
    """东方财富 API 客户端"""

    BASE_URL = "http://fund.eastmoney.com"
    MAX_RETRIES = 3
    RETRY_DELAY = 1  # 秒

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
                },
                connector=aiohttp.TCPConnector(ssl=False),  # 禁用 SSL 验证
            )
        return self.session

    async def close(self):
        """关闭会话"""
        if self.session and not self.session.closed:
            await self.session.close()
            self.session = None

    async def _request_with_retry(self, url: str, timeout: int = 10) -> Optional[str]:
        """
        带重试的请求

        Args:
            url: 请求URL
            timeout: 超时时间（秒）

        Returns:
            str: 响应文本，失败返回 None
        """
        last_error = None

        for attempt in range(self.MAX_RETRIES):
            # 每次重试时重新创建会话，避免会话失效
            session = await self._create_session()
            try:
                async with session.get(
                    url, timeout=aiohttp.ClientTimeout(total=timeout)
                ) as response:
                    if response.status == 200:
                        text = await response.text(encoding="utf-8")
                        # 检查返回的是否是错误页面
                        if "<title>页面未找到</title>" in text[:500]:
                            # 尝试不使用前导零
                            code_match = re.search(r"pingzhongdata/(\d+)\.js", url)
                            if code_match:
                                # 尝试原始代码
                                if attempt == 0:
                                    # 第一次尝试用原始代码（不去除前导零）
                                    original_code = url.split("/")[-1].replace(
                                        ".js", ""
                                    )
                                    new_url = f"{self.BASE_URL}/pingzhongdata/{original_code}.js"
                                    return await self._request_with_retry_inner(
                                        new_url, timeout
                                    )
                        return text
                    elif response.status == 404:
                        # 页面未找到，尝试备用方式
                        if attempt == 0:
                            code_match = re.search(r"pingzhongdata/(\d+)\.js", url)
                            if code_match:
                                original_code = url.split("/")[-1].replace(".js", "")
                                new_url = (
                                    f"{self.BASE_URL}/pingzhongdata/{original_code}.js"
                                )
                                return await self._request_with_retry_inner(
                                    new_url, timeout
                                )
                        return None
                    else:
                        last_error = f"HTTP {response.status}"
            except asyncio.TimeoutError:
                last_error = "请求超时"
            except aiohttp.ClientError as e:
                last_error = str(e)
            except Exception as e:
                last_error = str(e)

            if attempt < self.MAX_RETRIES - 1:
                await asyncio.sleep(self.RETRY_DELAY * (attempt + 1))  # 指数退避

        print(f"请求失败 {self.MAX_RETRIES} 次: {url}, 错误: {last_error}")
        return None

    async def _request_with_retry_inner(
        self, url: str, timeout: int = 10
    ) -> Optional[str]:
        """内部请求方法，用于备用 URL"""
        session = await self._create_session()
        try:
            async with session.get(
                url, timeout=aiohttp.ClientTimeout(total=timeout)
            ) as response:
                if response.status == 200:
                    return await response.text(encoding="utf-8")
                return None
        except Exception as e:
            print(f"备用请求失败: {url}, 错误: {e}")
            return None

    async def _create_session(self) -> aiohttp.ClientSession:
        """创建新的 HTTP 会话"""
        return aiohttp.ClientSession(
            headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
                "Accept": "*/*",
                "Referer": "http://fund.eastmoney.com/",
            },
            connector=aiohttp.TCPConnector(ssl=False),
        )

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
            async with session.get(
                url, timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                if response.status == 200:
                    text = await response.text()
                    text = text.replace("var r = ", "")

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
        # 保持原始代码格式，不要去除前导零
        # QDII 基金如 019441 需要保留前导零
        url = f"{self.BASE_URL}/pingzhongdata/{fund_code}.js"

        return await self._request_with_retry(url)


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
