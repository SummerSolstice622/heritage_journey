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
        session = await self.get_session()
        last_error = None

        for attempt in range(self.MAX_RETRIES):
            try:
                async with session.get(
                    url, timeout=aiohttp.ClientTimeout(total=timeout)
                ) as response:
                    if response.status == 200:
                        return await response.text(encoding="utf-8")
                    else:
                        return None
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
        # 去除前导零，统一使用6位基金代码
        fund_code = fund_code.lstrip("0") or "0"
        url = f"{self.BASE_URL}/pingzhongdata/{fund_code}.js"

        return await self._request_with_retry(url)

    async def get_fund_dividends(self, fund_code: str) -> List[Tuple[str, float]]:
        """
        获取基金分红历史数据

        Args:
            fund_code: 基金代码

        Returns:
            List[Tuple]: 分红列表 [(除息日, 每份分红金额), ...]
        """
        url = f"http://fundf10.eastmoney.com/fhsp_{fund_code}.html"
        text = await self._request_with_retry(url, timeout=10)

        if not text:
            return []

        # 解析分红表格
        # 格式: <td>2020年</td><td>2020-01-10</td><td>2020-01-09</td><td>每份派现金0.4000元</td>
        # 第三个 td 是除息日，第四个 td 是分红金额
        pattern = r"<tr><td>\d{4}年</td><td>[^<]+</td><td>(\d{4}-\d{2}-\d{2})</td><td>每份派现金([\d.]+)元</td>"
        matches = re.findall(pattern, text)

        dividends = []
        for date_str, amount_str in matches:
            try:
                dividends.append((date_str, float(amount_str)))
            except ValueError:
                continue

        # 按日期排序
        dividends.sort(key=lambda x: x[0])
        return dividends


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
