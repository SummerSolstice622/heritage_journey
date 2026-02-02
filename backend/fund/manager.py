"""
基金业务管理器（门面类）
协调各服务层，对外提供统一接口
"""

from typing import Any, Dict, List, Optional

from .api.client import EastMoneyClient, get_client
from .core.cache import FundCache, FundDetailCache
from .services import (
    FilterOptionsService,
    FundDetailService,
    FundLoaderService,
    FundQueryService,
)


class FundManager:
    """
    基金业务管理器（门面模式）

    职责：
    - 协调 LoaderService、QueryService、DetailService、FilterOptionsService
    - 提供统一的 API 接口
    """

    def __init__(self):
        self.client: Optional[EastMoneyClient] = None

        # 缓存层
        self._cache = FundCache(ttl_hours=1)
        self._detail_cache = FundDetailCache(ttl_minutes=30)

        # 服务层（延迟初始化）
        self._loader: Optional[FundLoaderService] = None
        self._query: Optional[FundQueryService] = None
        self._detail: Optional[FundDetailService] = None
        self._filter_options: Optional[FilterOptionsService] = None

    async def initialize(self):
        """初始化管理器"""
        self.client = await get_client()

        # 初始化服务
        self._loader = FundLoaderService(self.client, self._cache)
        self._query = FundQueryService(self._cache)
        self._detail = FundDetailService(self.client, self._cache, self._detail_cache)
        self._filter_options = FilterOptionsService(self._cache)

    async def _ensure_initialized(self):
        """确保已初始化"""
        if not self._loader:
            await self.initialize()

    async def get_funds(
        self,
        is_qdii: Optional[bool] = None,
        index_names: Optional[List[str]] = None,
        fund_types: Optional[List[str]] = None,
        categories: Optional[List[str]] = None,
        currencies: Optional[List[str]] = None,
        is_feeder: Optional[bool] = None,
        search: str = "",
        page: int = 1,
        limit: int = 20,
        sort_by: str = "name",
        sort_order: str = "asc",
        fetch_details: bool = True,
    ) -> Dict[str, Any]:
        """获取基金列表"""
        await self._ensure_initialized()
        await self._loader.load_all_funds()

        # 按指数筛选
        funds = (
            self._loader.filter_by_index(index_names)
            if index_names
            else self._cache.get_all()
        )

        # QDII筛选
        if is_qdii is not None:
            funds = [f for f in funds if f.is_qdii == is_qdii]

        # 筛选
        funds = self._query.filter_funds(
            funds,
            fund_types=fund_types,
            categories=categories,
            currencies=currencies,
            search=search,
        )

        # 联接基金筛选
        if is_feeder is not None:
            funds = [f for f in funds if f.is_feeder == is_feeder]

        # 排序
        funds = self._query.sort_funds(funds, sort_by, sort_order)

        # 统计（分页前）
        stats = {
            "total": len(funds),
            "fund_types": self._get_type_stats(funds),
            "categories": self._get_category_stats(funds),
        }

        # 分页
        funds, pagination = self._query.paginate_funds(funds, page, limit)

        # 获取详情
        if fetch_details and funds:
            codes = [f.code for f in funds]
            details = await self._detail.fetch_fund_details(codes)
            funds = [details.get(f.code, f) for f in funds]

        return {
            "funds": [f.to_dict() for f in funds],
            "pagination": pagination,
            "stats": stats,
        }

    async def get_fund_nav(self, fund_code: str) -> Dict:
        """获取基金净值信息"""
        await self._ensure_initialized()
        return await self._detail.get_fund_nav(fund_code)

    async def get_filter_options(
        self, fund_type: str = "", is_qdii: Optional[bool] = None
    ) -> Dict[str, Any]:
        """获取筛选选项"""
        await self._ensure_initialized()
        await self._loader.load_all_funds()
        return self._filter_options.get_filter_options(fund_type, is_qdii)

    async def get_available_categories(
        self,
        index_names: Optional[List[str]] = None,
        fund_types: Optional[List[str]] = None,
        currency: Optional[str] = None,
    ) -> List[str]:
        """获取可用的份额类别"""
        await self._ensure_initialized()
        await self._loader.load_all_funds()
        return self._filter_options.get_available_categories(
            index_names, fund_types, currency
        )

    async def get_available_currencies(
        self,
        index_names: Optional[List[str]] = None,
        fund_types: Optional[List[str]] = None,
        category: Optional[str] = None,
    ) -> List[str]:
        """获取可用的货币类型"""
        await self._ensure_initialized()
        await self._loader.load_all_funds()
        return self._filter_options.get_available_currencies(
            index_names, fund_types, category
        )

    async def get_linked_filter_options(
        self,
        is_qdii: Optional[bool] = None,
        index_names: Optional[List[str]] = None,
        fund_types: Optional[List[str]] = None,
        category: Optional[str] = None,
        currency: Optional[str] = None,
    ) -> Dict[str, Any]:
        """获取联动筛选选项"""
        await self._ensure_initialized()
        await self._loader.load_all_funds()
        return self._filter_options.get_linked_filter_options(
            is_qdii=is_qdii,
            index_names=index_names,
            fund_types=fund_types,
            category=category,
            currency=currency,
        )

    def _get_type_stats(self, funds) -> Dict[str, int]:
        """统计基金类型分布"""
        stats = {}
        for f in funds:
            ft = f.fund_type or "其他"
            stats[ft] = stats.get(ft, 0) + 1
        return stats

    def _get_category_stats(self, funds) -> Dict[str, int]:
        """统计份额类别分布"""
        stats = {}
        for f in funds:
            cat = f.share_class or "其他"
            stats[cat] = stats.get(cat, 0) + 1
        return stats


# 单例
_manager: Optional[FundManager] = None


async def get_manager() -> FundManager:
    """获取管理器单例"""
    global _manager
    if _manager is None:
        _manager = FundManager()
        await _manager.initialize()
    return _manager
