"""
基金加载服务
"""
from typing import List

from ..core.builder import FundBasicBuilder
from ..core.cache import FundCache
from ..api.client import EastMoneyClient
from ..core.exceptions import FundAPIError
from ..core.models import Fund


class FundLoaderService:
    """
    基金加载服务

    职责：
    - 从 API 加载全部基金
    - 构建 Fund 对象
    - 刷新缓存
    """

    def __init__(self, client: EastMoneyClient, cache: FundCache):
        self.client = client
        self.cache = cache

    async def load_all_funds(self) -> int:
        """
        加载所有基金

        Returns:
            加载的基金数量
        """
        if self.cache.is_valid():
            return len(self.cache.get_all())

        try:
            raw_funds = await self.client.get_all_funds()
        except Exception as e:
            raise FundAPIError(f"获取基金列表失败: {str(e)}")

        # 使用 builder 构建 Fund 对象
        funds = []
        for raw in raw_funds:
            builder = FundBasicBuilder(raw)
            fund = builder.build()

            # 只保留指数型基金
            # QDII允许没有index_name，非QDII的指数基金没有index_name会归入"其他"
            if fund.product_type != "指数型":
                continue

            funds.append(fund)

        # 刷新缓存
        count = self.cache.refresh(funds)
        print(f"加载了 {count} 只指数基金")
        return count

    def filter_by_index(self, index_names: List[str]) -> List[Fund]:
        """
        按指数名称筛选

        Args:
            index_names: 指数名称列表

        Returns:
            筛选后的基金列表
        """
        funds = self.cache.get_all()
        if not index_names:
            return funds

        # 检查是否包含"其他"选项
        has_other = '其他' in index_names

        # 筛选匹配的指数基金
        matched = [f for f in funds if f.index_name in index_names]

        # 如果选择了"其他"，也包含未匹配任何指数的基金
        if has_other:
            unmatched = [f for f in funds if not f.index_name]
            # 合并结果
            matched.extend(unmatched)

        return matched
