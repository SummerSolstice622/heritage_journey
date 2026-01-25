"""
基金业务逻辑层
封装基金相关的业务逻辑
使用东方财富真实API数据
"""
import asyncio
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Set

from .builder import FundBasicBuilder, FundDetailBuilder, NetWorthBuilder
from .east_money import EastMoneyClient, get_client
from .models import (CURRENCY_OPTIONS, FUND_CATEGORY_OPTIONS,
                     FUND_TYPE_OPTIONS, INDEX_OPTIONS, Fund, NetWorth)


class FundManager:
    """基金业务管理器"""

    def __init__(self):
        self.client: Optional[EastMoneyClient] = None

        # 缓存：Fund 对象列表
        self._funds_cache: List[Fund] = []

        # 缓存：按指数和类型索引
        self._funds_by_index: Dict[str, Set[str]] = {}  # index_code -> set of codes
        self._funds_by_type: Dict[str, Set[str]] = {}   # fund_type -> set of codes

        # 缓存时间
        self._cache_time: Optional[datetime] = None
        self._cache_ttl = timedelta(hours=1)  # 缓存1小时

        # 详情缓存：code -> Fund (已获取详情的)
        self._details_cache: Dict[str, Fund] = {}

    async def initialize(self):
        """初始化管理器"""
        self.client = await get_client()

    def _is_cache_valid(self) -> bool:
        """检查缓存是否有效"""
        if not self._cache_time:
            return False
        return (datetime.now() - self._cache_time) < self._cache_ttl

    async def _load_all_funds(self):
        """加载所有基金，使用 builder 构建"""
        if self._is_cache_valid():
            return

        # 获取原始数据
        raw_funds = await self.client.get_all_funds()

        # 清空缓存
        self._funds_cache = []
        self._funds_by_index = {}
        self._funds_by_type = {}
        self._funds_by_currency: Dict[str, Set[str]] = {}

        # 使用 builder 构建 Fund 对象
        for raw in raw_funds:
            builder = FundBasicBuilder(raw)
            fund = builder.build()

            # 只保留 QDII 指数基金或跟踪国际指数的基金
            # 包含: 1) QDII基金 2) 跟踪非中国指数的基金(如NASDAQ100, SP500, HSI等)
            is_international_index = fund.tracking_index and fund.tracking_index != "Other"
            if (not fund.is_qdii and not is_international_index) or fund.product_type != "指数型":
                continue

            self._funds_cache.append(fund)

            # 建立索引
            if fund.tracking_index:
                if fund.tracking_index not in self._funds_by_index:
                    self._funds_by_index[fund.tracking_index] = set()
                self._funds_by_index[fund.tracking_index].add(fund.code)

            if fund.fund_type:
                if fund.fund_type not in self._funds_by_type:
                    self._funds_by_type[fund.fund_type] = set()
                self._funds_by_type[fund.fund_type].add(fund.code)

            # 按货币建立索引
            if fund.currency:
                if fund.currency not in self._funds_by_currency:
                    self._funds_by_currency[fund.currency] = set()
                self._funds_by_currency[fund.currency].add(fund.code)

        self._cache_time = datetime.now()
        print(f"加载了 {len(self._funds_cache)} 只 QDII 指数基金")

    async def _fetch_fund_details(self, codes: List[str]) -> Dict[str, Fund]:
        """
        并发获取基金详情

        Args:
            codes: 基金代码列表

        Returns:
            Dict: code -> Fund (已填充详情)
        """
        # 过滤出需要获取详情的基金
        uncached = [c for c in codes if c not in self._details_cache]

        if not uncached:
            return {c: self._details_cache[c] for c in codes if c in self._details_cache}

        # 并发获取
        async def fetch_one(code: str) -> Optional[Fund]:
            text = await self.client.get_fund_detail_raw(code)
            if not text:
                return None

            # 查找已有的 Fund 对象
            fund = next((f for f in self._funds_cache if f.code == code), None)
            if not fund:
                return None

            # 使用 builder 填充详情
            builder = FundDetailBuilder(fund)
            fund = builder.parse(text)

            # 更新缓存
            self._details_cache[code] = fund
            return fund

        results = await asyncio.gather(*[fetch_one(c) for c in uncached])

        # 构建返回字典
        result = {}
        for code, fund in zip(uncached, results):
            if fund:
                result[code] = fund

        return result

    async def get_funds(
        self,
        index_codes: Optional[List[str]] = None,  # 指数代码列表
        fund_types: Optional[List[str]] = None,    # 基金类型列表 (场内/场外/LOF)
        categories: Optional[List[str]] = None,    # 份额类别列表 (A/C/E/I)
        currencies: Optional[List[str]] = None,    # 份额货币列表 (人民币/美元)
        search: str = "",
        page: int = 1,
        limit: int = 20,
        sort_by: str = "name",
        sort_order: str = "asc",
        fetch_details: bool = True,  # 是否获取详情（优化性能）
    ) -> Dict[str, Any]:
        """
        获取基金列表

        Args:
            index_codes: 指数代码列表 (如 ["NASDAQ100", "SP500"])
            fund_types: 基金类型列表 (如 ["场内", "场外", "LOF"])
            categories: 份额类别列表 (如 ["A", "C", "E"])
            currencies: 份额货币列表 (如 ["人民币", "美元"])
            search: 搜索关键词
            page: 页码
            limit: 每页数量
            sort_by: 排序字段
            sort_order: 排序方向 asc/desc
            fetch_details: 是否获取基金详情（收益率等）

        Returns:
            包含基金列表和分页信息的字典
        """
        # 确保已加载基金列表
        await self._load_all_funds()

        # 筛选基金
        funds = self._funds_cache.copy()

        # 按指数筛选
        if index_codes:
            valid_codes = set()
            for ic in index_codes:
                if ic in self._funds_by_index:
                    valid_codes.update(self._funds_by_index[ic])
            if valid_codes:
                funds = [f for f in funds if f.code in valid_codes]

        # 按基金类型筛选
        if fund_types:
            valid_codes = set()
            for ft in fund_types:
                if ft in self._funds_by_type:
                    valid_codes.update(self._funds_by_type[ft])
            if valid_codes:
                funds = [f for f in funds if f.code in valid_codes]

        # 按份额类别筛选
        if categories:
            funds = [f for f in funds if f.share_class in categories]

        # 按货币筛选
        if currencies:
            funds = [f for f in funds if f.currency in currencies]

        # 按搜索词筛选
        if search:
            search_lower = search.lower()
            funds = [
                f
                for f in funds
                if search_lower in f.name.lower() or search_lower in f.code.lower()
            ]

        # 统计
        total = len(funds)
        stats = {
            "total": total,
            "by_type": self._count_by_type(funds),
            "by_category": self._count_by_category(funds),
        }

        # 排序 - 先按基础字段排序
        reverse = sort_order.lower() == "desc"
        if sort_by in ["name", "code", "last_nav"]:
            funds = sorted(funds, key=lambda x: getattr(x, sort_by) or "", reverse=reverse)

        # 分页
        start = (page - 1) * limit
        end = start + limit
        paginated_funds = funds[start:end]

        # 获取详情（只有选中了筛选条件才获取详情）
        if fetch_details and paginated_funds:
            codes = [f.code for f in paginated_funds]
            await self._fetch_fund_details(codes)

        # 获取详情后再按收益率排序
        if sort_by in ["return_1y", "return_6m", "return_3m", "return_1m"]:
            attr_map = {
                "return_1y": "return_1y",
                "return_6m": "return_6m",
                "return_3m": "return_3m",
                "return_1m": "return_1m"
            }
            attr = attr_map.get(sort_by, sort_by)
            paginated_funds = sorted(paginated_funds, key=lambda x: getattr(x, attr) or 0, reverse=reverse)

        # 构建响应
        result_funds = []
        for f in paginated_funds:
            result_funds.append(f.to_dict())

        # 计算总页数
        pages = (total + limit - 1) // limit if total > 0 else 1

        return {
            "funds": result_funds,
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total,
                "pages": pages,
            },
            "stats": stats,
        }

    def _count_by_type(self, funds: List[Fund]) -> Dict[str, int]:
        """按基金类型统计"""
        result = {}
        for f in funds:
            result[f.fund_type] = result.get(f.fund_type, 0) + 1
        return result

    def _count_by_category(self, funds: List[Fund]) -> Dict[str, int]:
        """按份额类别统计"""
        result = {}
        for f in funds:
            result[f.share_class] = result.get(f.share_class, 0) + 1
        return result

    async def get_filter_options(self) -> Dict[str, Any]:
        """获取筛选选项"""
        return {
            "indices": INDEX_OPTIONS,
            "fund_types": FUND_TYPE_OPTIONS,
            "categories": FUND_CATEGORY_OPTIONS,
            "currencies": CURRENCY_OPTIONS,
        }

    async def get_fund_nav(self, fund_code: str) -> Dict[str, Any]:
        """获取单只基金净值"""
        # 确保已加载
        await self._load_all_funds()

        # 获取详情
        details = await self._fetch_fund_details([fund_code])

        if fund_code not in details:
            return {"success": False, "error": "基金不存在"}

        fund = details[fund_code]
        return {
            "success": True,
            "code": fund_code,
            "name": fund.name,
            "returns": {
                "1m": fund.return_1m,
                "3m": fund.return_3m,
                "6m": fund.return_6m,
                "1y": fund.return_1y,
            },
            "last_nav": fund.last_nav,
            "last_nav_date": fund.last_nav_date,
        }


# 单例管理器
_manager: Optional[FundManager] = None


async def get_manager() -> FundManager:
    """获取基金管理器单例"""
    global _manager
    if _manager is None:
        _manager = FundManager()
        await _manager.initialize()
    return _manager


async def close_manager():
    """关闭管理器"""
    global _manager
    if _manager and _manager.client:
        await _manager.client.close()
        _manager = None
