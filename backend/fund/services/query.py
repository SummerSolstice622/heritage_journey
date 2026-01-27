"""
基金查询服务
"""
from typing import Any, Dict, List, Optional

from ..core.cache import FundCache
from ..core.models import Fund


class FundQueryService:
    """
    基金查询服务

    职责：
    - 筛选、搜索基金
    - 排序、分页
    """

    def __init__(self, cache: FundCache):
        self.cache = cache

    def filter_funds(
        self,
        funds: List[Fund],
        fund_types: Optional[List[str]] = None,
        categories: Optional[List[str]] = None,
        currencies: Optional[List[str]] = None,
        search: str = "",
    ) -> List[Fund]:
        """
        筛选基金

        Args:
            funds: 基金列表
            fund_types: 基金类型列表
            categories: 份额类别列表
            currencies: 份额货币列表
            search: 搜索关键词

        Returns:
            筛选后的基金列表
        """
        # 按基金类型筛选
        if fund_types:
            valid_codes = set()
            for ft in fund_types:
                valid_codes.update(self.cache.get_codes_by_type(ft))
            if valid_codes:
                funds = [f for f in funds if f.code in valid_codes]

        # 按份额类别筛选
        if categories:
            valid_codes = set()
            for cat in categories:
                valid_codes.update(self.cache.get_codes_by_category(cat))
            if valid_codes:
                funds = [f for f in funds if f.code in valid_codes]

        # 按货币筛选
        if currencies:
            valid_codes = set()
            for cur in currencies:
                valid_codes.update(self.cache.get_codes_by_currency(cur))
            if valid_codes:
                funds = [f for f in funds if f.code in valid_codes]

        # 关键词搜索
        if search:
            search_lower = search.lower()
            funds = [
                f for f in funds
                if search_lower in f.name.lower()
                or search in f.code
                or search_lower in f.pinyin_full.lower()
                or search_lower in f.pinyin_short.lower()
            ]

        return funds

    def sort_funds(
        self,
        funds: List[Fund],
        sort_by: str = "name",
        sort_order: str = "asc"
    ) -> List[Fund]:
        """
        排序基金

        Args:
            funds: 基金列表
            sort_by: 排序字段
            sort_order: 排序方向

        Returns:
            排序后的基金列表
        """
        reverse = sort_order.lower() == "desc"

        if sort_by == "name":
            return sorted(funds, key=lambda x: x.name, reverse=reverse)
        elif sort_by == "code":
            return sorted(funds, key=lambda x: x.code, reverse=reverse)
        elif sort_by == "fund_rate":
            return sorted(
                funds,
                key=lambda x: x.fund_rate if x.fund_rate is not None else 999,
                reverse=reverse
            )
        elif sort_by == "return_1d":
            return sorted(
                funds,
                key=lambda x: x.return_1d if x.return_1d is not None else -999,
                reverse=reverse
            )
        elif sort_by == "return_1y":
            return sorted(
                funds,
                key=lambda x: x.return_1y if x.return_1y is not None else -999,
                reverse=reverse
            )
        elif sort_by == "return_6m":
            return sorted(
                funds,
                key=lambda x: x.return_6m if x.return_6m is not None else -999,
                reverse=reverse
            )
        elif sort_by == "return_3m":
            return sorted(
                funds,
                key=lambda x: x.return_3m if x.return_3m is not None else -999,
                reverse=reverse
            )
        elif sort_by == "return_1m":
            return sorted(
                funds,
                key=lambda x: x.return_1m if x.return_1m is not None else -999,
                reverse=reverse
            )
        elif sort_by == "establish_date":
            return sorted(
                funds,
                key=lambda x: x.establish_date or "",
                reverse=reverse
            )
        else:
            return sorted(funds, key=lambda x: x.name, reverse=reverse)

    def paginate_funds(
        self,
        funds: List[Fund],
        page: int = 1,
        limit: int = 20
    ) -> tuple:
        """
        分页

        Args:
            funds: 基金列表
            page: 页码
            limit: 每页数量

        Returns:
            (分页后的基金列表, 分页信息)
        """
        total = len(funds)
        total_pages = (total + limit - 1) // limit
        start = (page - 1) * limit
        end = start + limit
        paginated = funds[start:end]

        pagination = {
            "page": page,
            "limit": limit,
            "total": total,
            "pages": total_pages
        }

        return paginated, pagination
