"""
Fund 模块缓存层
封装基金数据的缓存逻辑，包括内存缓存和索引管理
"""
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set

from ..exceptions import FundCacheError, FundNotFoundError
from ..models import Fund


class FundCache:
    """
    基金缓存管理器
    
    职责：
    - 缓存 Fund 对象列表
    - 维护多维度索引（按指数、类型、货币等）
    - 提供快速查询接口
    - 管理缓存生命周期
    """

    def __init__(self, ttl_hours: int = 1):
        """
        初始化缓存
        
        Args:
            ttl_hours: 缓存过期时间（小时）
        """
        # 主缓存：Fund 对象列表
        self._funds: List[Fund] = []
        
        # 索引缓存：code -> Fund
        self._funds_by_code: Dict[str, Fund] = {}
        
        # 多维度索引
        self._funds_by_index: Dict[str, Set[str]] = {}   # index_code -> set of codes
        self._funds_by_type: Dict[str, Set[str]] = {}     # fund_type -> set of codes
        self._funds_by_currency: Dict[str, Set[str]] = {} # currency -> set of codes
        self._funds_by_category: Dict[str, Set[str]] = {} # category -> set of codes
        
        # 缓存元信息
        self._cache_time: Optional[datetime] = None
        self._cache_ttl = timedelta(hours=ttl_hours)

    def is_valid(self) -> bool:
        """检查缓存是否有效（未过期）"""
        if not self._cache_time:
            return False
        return (datetime.now() - self._cache_time) < self._cache_ttl

    def refresh(self, funds: List[Fund]) -> int:
        """
        刷新缓存（全量替换）
        
        Args:
            funds: Fund 对象列表
            
        Returns:
            缓存的基金数量
        """
        # 清空所有缓存
        self._funds = []
        self._funds_by_code = {}
        self._funds_by_index = {}
        self._funds_by_type = {}
        self._funds_by_currency = {}
        self._funds_by_category = {}
        
        # 重建缓存和索引
        for fund in funds:
            self._add_fund(fund)
        
        self._cache_time = datetime.now()
        return len(self._funds)

    def _add_fund(self, fund: Fund):
        """添加单个基金到缓存（内部方法）"""
        self._funds.append(fund)
        self._funds_by_code[fund.code] = fund
        
        # 建立索引（使用 index_name 而非 tracking_index）
        if fund.index_name:
            if fund.index_name not in self._funds_by_index:
                self._funds_by_index[fund.index_name] = set()
            self._funds_by_index[fund.index_name].add(fund.code)
        
        if fund.fund_type:
            if fund.fund_type not in self._funds_by_type:
                self._funds_by_type[fund.fund_type] = set()
            self._funds_by_type[fund.fund_type].add(fund.code)
        
        if fund.currency:
            if fund.currency not in self._funds_by_currency:
                self._funds_by_currency[fund.currency] = set()
            self._funds_by_currency[fund.currency].add(fund.code)
        
        if fund.share_class:
            if fund.share_class not in self._funds_by_category:
                self._funds_by_category[fund.share_class] = set()
            self._funds_by_category[fund.share_class].add(fund.code)

    def get_all(self) -> List[Fund]:
        """获取所有基金"""
        return self._funds.copy()

    def get_by_code(self, code: str) -> Optional[Fund]:
        """按代码获取基金"""
        return self._funds_by_code.get(code)

    def get_by_codes(self, codes: List[str]) -> List[Fund]:
        """按代码列表批量获取基金"""
        return [self._funds_by_code[code] for code in codes if code in self._funds_by_code]

    def get_codes_by_index(self, index_code: str) -> Set[str]:
        """获取指定指数的所有基金代码"""
        return self._funds_by_index.get(index_code, set())

    def get_codes_by_type(self, fund_type: str) -> Set[str]:
        """获取指定类型的所有基金代码"""
        return self._funds_by_type.get(fund_type, set())

    def get_codes_by_currency(self, currency: str) -> Set[str]:
        """获取指定货币的所有基金代码"""
        return self._funds_by_currency.get(currency, set())

    def get_codes_by_category(self, category: str) -> Set[str]:
        """获取指定类别的所有基金代码"""
        return self._funds_by_category.get(category, set())

    def get_all_index_codes(self) -> List[str]:
        """获取所有指数代码"""
        return list(self._funds_by_index.keys())

    def get_all_fund_types(self) -> List[str]:
        """获取所有基金类型"""
        return list(self._funds_by_type.keys())

    def get_all_currencies(self) -> List[str]:
        """获取所有货币类型"""
        return list(self._funds_by_currency.keys())

    def get_all_categories(self) -> List[str]:
        """获取所有份额类别"""
        return list(self._funds_by_category.keys())

    def update_fund(self, fund: Fund):
        """
        更新单个基金（用于更新详情）
        
        Args:
            fund: 更新后的 Fund 对象
        """
        if fund.code not in self._funds_by_code:
            raise FundNotFoundError(fund.code)
        
        # 更新主缓存中的对象
        old_fund = self._funds_by_code[fund.code]
        index = self._funds.index(old_fund)
        self._funds[index] = fund
        self._funds_by_code[fund.code] = fund

    def clear(self):
        """清空所有缓存"""
        self._funds = []
        self._funds_by_code = {}
        self._funds_by_index = {}
        self._funds_by_type = {}
        self._funds_by_currency = {}
        self._funds_by_category = {}
        self._cache_time = None

    def get_stats(self) -> Dict[str, int]:
        """获取缓存统计信息"""
        return {
            'total_funds': len(self._funds),
            'total_indices': len(self._funds_by_index),
            'total_types': len(self._funds_by_type),
            'total_currencies': len(self._funds_by_currency),
            'total_categories': len(self._funds_by_category),
        }


class FundDetailCache:
    """
    基金详情缓存管理器
    
    用于缓存已获取详细信息的基金对象，支持 TTL 过期
    """

    def __init__(self, ttl_minutes: int = 30):
        """
        初始化详情缓存
        
        Args:
            ttl_minutes: 缓存过期时间（分钟）
        """
        # 详情缓存：code -> (Fund, cache_time)
        self._details: Dict[str, tuple] = {}
        self._ttl = timedelta(minutes=ttl_minutes)

    def _is_expired(self, cache_time: datetime) -> bool:
        """检查缓存是否过期"""
        return (datetime.now() - cache_time) >= self._ttl

    def get(self, code: str) -> Optional[Fund]:
        """获取缓存的详情（自动过期）"""
        if code not in self._details:
            return None
        fund, cache_time = self._details[code]
        if self._is_expired(cache_time):
            del self._details[code]
            return None
        return fund

    def set(self, code: str, fund: Fund):
        """设置详情缓存"""
        self._details[code] = (fund, datetime.now())

    def has(self, code: str) -> bool:
        """检查是否已缓存详情（自动过期）"""
        if code not in self._details:
            return False
        _, cache_time = self._details[code]
        if self._is_expired(cache_time):
            del self._details[code]
            return False
        return True

    def get_batch(self, codes: List[str]) -> Dict[str, Fund]:
        """批量获取缓存的详情（自动过期）"""
        result = {}
        for code in codes:
            fund = self.get(code)  # 使用 get 自动处理过期
            if fund:
                result[code] = fund
        return result

    def set_batch(self, details: Dict[str, Fund]):
        """批量设置详情缓存"""
        now = datetime.now()
        for code, fund in details.items():
            self._details[code] = (fund, now)

    def clear(self):
        """清空详情缓存"""
        self._details = {}

    def size(self) -> int:
        """获取缓存大小"""
        return len(self._details)
    
    def cleanup_expired(self) -> int:
        """清理过期缓存，返回清理数量"""
        expired = [code for code, (_, cache_time) in self._details.items() if self._is_expired(cache_time)]
        for code in expired:
            del self._details[code]
        return len(expired)
