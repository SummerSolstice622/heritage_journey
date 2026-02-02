"""
筛选选项服务
提供动态筛选选项和联动逻辑
"""

from typing import Any, Dict, List, Optional

from ..core.cache import FundCache
from ..core.models import (
    CURRENCY_OPTIONS,
    FUND_CATEGORY_OPTIONS,
    FUND_TYPE_OPTIONS,
    INDEX_OPTIONS,
)


class FilterOptionsService:
    """
    筛选选项服务

    职责：
    - 根据条件动态返回筛选选项
    - 实现筛选条件联动
    """

    def __init__(self, cache: FundCache):
        self._cache = cache

    def get_filter_options(
        self, fund_type: str = "", is_qdii: Optional[bool] = None
    ) -> Dict[str, Any]:
        """
        获取筛选选项

        Args:
            fund_type: 基金类型，用于过滤可用指数
            is_qdii: 是否QDII，用于过滤可用指数
        """
        all_funds = self._cache.get_all()

        # 根据基金类型过滤
        if fund_type:
            types = [t.strip() for t in fund_type.split(",")]
            all_funds = [f for f in all_funds if f.fund_type in types]

        # 根据QDII类型过滤
        if is_qdii is not None:
            all_funds = [f for f in all_funds if f.is_qdii == is_qdii]

        # 获取实际存在的指数名称
        existing_indices = set()
        for f in all_funds:
            if f.index_name:
                existing_indices.add(f.index_name)

        # 只返回实际存在的指数
        filtered_indices = [
            idx for idx in INDEX_OPTIONS if idx["name"] in existing_indices
        ]

        # 基金类型选项
        fund_types = FUND_TYPE_OPTIONS

        # 根据基金类型过滤下拉选项
        if fund_type == "场内":
            fund_types = [{"code": "场内", "name": "场内"}]
        elif fund_type in ["场外", "LOF", "LOF,场外", "场外,LOF"]:
            fund_types = [
                {"code": "场外", "name": "场外"},
                {"code": "LOF", "name": "LOF"},
            ]

        return {
            "indices": filtered_indices,
            "fund_types": fund_types,
            "categories": FUND_CATEGORY_OPTIONS,
            "currencies": CURRENCY_OPTIONS,
        }

    def get_available_categories(
        self,
        index_names: Optional[List[str]] = None,
        fund_types: Optional[List[str]] = None,
        currency: Optional[str] = None,
    ) -> List[str]:
        """
        获取可用的份额类别
        根据当前筛选条件返回实际存在的份额类别
        """
        funds = self._cache.get_all()

        # 按指数筛选
        if index_names:
            has_other = "其他" in index_names
            matched = [f for f in funds if f.index_name in index_names]
            if has_other:
                unmatched = [f for f in funds if not f.index_name]
                matched.extend(unmatched)
            funds = matched

        # 按类型筛选
        if fund_types:
            funds = [f for f in funds if f.fund_type in fund_types]

        # 按货币筛选
        if currency:
            funds = [f for f in funds if f.currency == currency]

        # 获取可用类别
        categories = set()
        for f in funds:
            if f.share_class:
                categories.add(f.share_class)

        # 确保"其他"始终可选
        categories.add("其他")

        return list(categories)

    def get_available_currencies(
        self,
        index_names: Optional[List[str]] = None,
        fund_types: Optional[List[str]] = None,
        category: Optional[str] = None,
    ) -> List[str]:
        """
        获取可用的货币类型
        """
        funds = self._cache.get_all()

        if index_names:
            has_other = "其他" in index_names
            matched = [f for f in funds if f.index_name in index_names]
            if has_other:
                unmatched = [f for f in funds if not f.index_name]
                matched.extend(unmatched)
            funds = matched

        if fund_types:
            funds = [f for f in funds if f.fund_type in fund_types]

        if category:
            funds = [f for f in funds if f.share_class == category]

        currencies = set()
        for f in funds:
            if f.currency:
                currencies.add(f.currency)

        return list(currencies)

    def get_linked_filter_options(
        self,
        is_qdii: Optional[bool] = None,
        index_names: Optional[List[str]] = None,
        fund_types: Optional[List[str]] = None,
        category: Optional[str] = None,
        currency: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        获取联动筛选选项
        根据当前筛选条件返回所有符合条件的选项
        类似世界遗产的实现方式
        """
        all_funds = self._cache.get_all()

        # 1. 计算可用指数（根据 is_qdii, fund_types, category, currency 过滤）
        funds_for_indices = all_funds
        if is_qdii is not None:
            funds_for_indices = [f for f in funds_for_indices if f.is_qdii == is_qdii]
        if fund_types:
            funds_for_indices = [
                f for f in funds_for_indices if f.fund_type in fund_types
            ]
        if category:
            funds_for_indices = [
                f for f in funds_for_indices if f.share_class == category
            ]
        if currency:
            funds_for_indices = [f for f in funds_for_indices if f.currency == currency]

        available_indices = set(f.index_name for f in funds_for_indices if f.index_name)
        filtered_indices = [
            idx for idx in INDEX_OPTIONS if idx["name"] in available_indices
        ]

        # 2. 计算可用基金类型（根据 is_qdii, index_names, category, currency 过滤）
        funds_for_types = all_funds
        if is_qdii is not None:
            funds_for_types = [f for f in funds_for_types if f.is_qdii == is_qdii]
        if index_names:
            has_other = "其他" in index_names
            matched = [f for f in funds_for_types if f.index_name in index_names]
            if has_other:
                matched.extend([f for f in funds_for_types if not f.index_name])
            funds_for_types = matched
        if category:
            funds_for_types = [f for f in funds_for_types if f.share_class == category]
        if currency:
            funds_for_types = [f for f in funds_for_types if f.currency == currency]

        available_types = set(f.fund_type for f in funds_for_types if f.fund_type)
        filtered_types = [t for t in FUND_TYPE_OPTIONS if t["code"] in available_types]

        # 3. 计算可用份额类别（根据 is_qdii, index_names, fund_types, currency 过滤）
        funds_for_categories = all_funds
        if is_qdii is not None:
            funds_for_categories = [
                f for f in funds_for_categories if f.is_qdii == is_qdii
            ]
        if index_names:
            has_other = "其他" in index_names
            matched = [f for f in funds_for_categories if f.index_name in index_names]
            if has_other:
                matched.extend([f for f in funds_for_categories if not f.index_name])
            funds_for_categories = matched
        if fund_types:
            funds_for_categories = [
                f for f in funds_for_categories if f.fund_type in fund_types
            ]
        if currency:
            funds_for_categories = [
                f for f in funds_for_categories if f.currency == currency
            ]

        available_categories = set(
            f.share_class for f in funds_for_categories if f.share_class
        )
        filtered_categories = [
            c for c in FUND_CATEGORY_OPTIONS if c["code"] in available_categories
        ]

        # 4. 计算可用货币（根据 is_qdii, index_names, fund_types, category 过滤）
        funds_for_currencies = all_funds
        if is_qdii is not None:
            funds_for_currencies = [
                f for f in funds_for_currencies if f.is_qdii == is_qdii
            ]
        if index_names:
            has_other = "其他" in index_names
            matched = [f for f in funds_for_currencies if f.index_name in index_names]
            if has_other:
                matched.extend([f for f in funds_for_currencies if not f.index_name])
            funds_for_currencies = matched
        if fund_types:
            funds_for_currencies = [
                f for f in funds_for_currencies if f.fund_type in fund_types
            ]
        if category:
            funds_for_currencies = [
                f for f in funds_for_currencies if f.share_class == category
            ]

        available_currencies = set(
            f.currency for f in funds_for_currencies if f.currency
        )
        filtered_currencies = [
            c for c in CURRENCY_OPTIONS if c["code"] in available_currencies
        ]

        return {
            "indices": filtered_indices,
            "fund_types": filtered_types,
            "categories": filtered_categories,
            "currencies": filtered_currencies,
        }
