"""
基金详情服务
"""
import asyncio
from typing import Dict, List, Optional

from ..core.builder import FundDetailBuilder
from ..core.cache import FundCache, FundDetailCache
from ..api.client import EastMoneyClient
from ..core.exceptions import FundNotFoundError
from ..core.models import Fund


class FundDetailService:
    """
    基金详情服务

    职责：
    - 获取基金详情（收益率、净值等）
    - 管理详情缓存
    """

    def __init__(
        self,
        client: EastMoneyClient,
        cache: FundCache,
        detail_cache: FundDetailCache
    ):
        self.client = client
        self.cache = cache
        self.detail_cache = detail_cache

    async def fetch_fund_details(self, codes: List[str]) -> Dict[str, Fund]:
        """
        并发获取基金详情

        Args:
            codes: 基金代码列表

        Returns:
            Dict: code -> Fund (已填充详情)
        """
        # 过滤出需要获取详情的基金
        uncached = [c for c in codes if not self.detail_cache.has(c)]

        if not uncached:
            return self.detail_cache.get_batch(codes)

        # 并发获取
        async def fetch_one(code: str) -> Optional[Fund]:
            try:
                text = await self.client.get_fund_detail_raw(code)
                if not text:
                    return None

                # 从缓存获取已有的 Fund 对象
                fund = self.cache.get_by_code(code)
                if not fund:
                    raise FundNotFoundError(code)

                # 使用 builder 填充详情
                builder = FundDetailBuilder(fund)
                fund = builder.parse(text)

                # 更新详情缓存
                self.detail_cache.set(code, fund)
                
                # 同步更新主缓存
                self.cache.update_fund(fund)
                
                return fund
            except Exception as e:
                print(f"获取基金 {code} 详情失败: {str(e)}")
                return None

        results = await asyncio.gather(*[fetch_one(c) for c in uncached])

        # 构建返回字典
        result = {}
        for code, fund in zip(uncached, results):
            if fund:
                result[code] = fund

        # 合并已缓存的结果
        result.update(self.detail_cache.get_batch([c for c in codes if c not in result]))
        
        return result

    async def get_fund_nav(self, fund_code: str) -> Dict:
        """
        获取基金净值信息

        Args:
            fund_code: 基金代码

        Returns:
            净值和收益率信息
        """
        # 先尝试从详情缓存获取
        if self.detail_cache.has(fund_code):
            fund = self.detail_cache.get(fund_code)
            if fund:
                return self._format_nav_response(fund)

        # 需要获取详情
        text = await self.client.get_fund_detail_raw(fund_code)
        if not text:
            raise FundNotFoundError(fund_code)

        # 尝试从主缓存获取基本信息
        fund = self.cache.get_by_code(fund_code)
        if not fund:
            # 创建新的 Fund 对象
            fund = Fund(code=fund_code)

        # 使用 builder 填充详情
        builder = FundDetailBuilder(fund)
        fund = builder.parse(text)

        # 更新缓存
        self.detail_cache.set(fund_code, fund)

        return self._format_nav_response(fund)

    def _format_nav_response(self, fund: Fund) -> Dict:
        """格式化净值响应"""
        return {
            "name": fund.name,
            "returns": {
                "1d": fund.return_1d,
                "1m": fund.return_1m,
                "3m": fund.return_3m,
                "6m": fund.return_6m,
                "1y": fund.return_1y,
            },
            "last_nav": fund.last_nav,
            "last_nav_date": fund.last_nav_date,
        }
