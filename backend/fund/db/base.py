"""
持有基金数据访问层抽象基类
定义统一接口，所有数据库实现类需继承
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class FundHolding:
    """持有基金数据类"""
    id: Optional[int] = None          # 记录ID
    fund_code: str = ""               # 基金代码
    fund_name: str = ""               # 基金名称
    shares: float = 0.0               # 持有份额
    cost_price: float = 0.0           # 持仓成本价
    purchase_date: str = ""           # 购买日期
    created_at: Optional[str] = None  # 创建时间
    updated_at: Optional[str] = None  # 更新时间

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'fund_code': self.fund_code,
            'fund_name': self.fund_name,
            'shares': self.shares,
            'cost_price': self.cost_price,
            'purchase_date': self.purchase_date,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
        }


@dataclass
class HoldingSnapshot:
    """持仓快照数据类（用于折线图）"""
    date: str = ""                    # 日期
    total_value: float = 0.0          # 总市值
    total_cost: float = 0.0           # 总成本
    profit: float = 0.0               # 盈亏金额
    profit_rate: float = 0.0          # 盈亏比例

    def to_dict(self) -> Dict[str, Any]:
        return {
            'date': self.date,
            'total_value': self.total_value,
            'total_cost': self.total_cost,
            'profit': self.profit,
            'profit_rate': self.profit_rate,
        }


class BaseHoldingDB(ABC):
    """持有基金数据库操作基类"""

    @abstractmethod
    def get_all_holdings(self) -> List[FundHolding]:
        """
        获取所有持有基金记录

        Returns:
            FundHolding实例列表
        """
        pass

    @abstractmethod
    def add_holding(self, holding: FundHolding) -> int:
        """
        新增持有记录

        Args:
            holding: FundHolding实例

        Returns:
            新增记录的ID
        """
        pass

    @abstractmethod
    def update_holding(self, holding: FundHolding) -> bool:
        """
        更新持有记录

        Args:
            holding: FundHolding实例

        Returns:
            True表示更新成功
        """
        pass

    @abstractmethod
    def delete_holding(self, holding_id: int) -> bool:
        """
        删除持有记录

        Args:
            holding_id: 记录ID

        Returns:
            True表示删除成功
        """
        pass

    @abstractmethod
    def get_holding_by_code(self, fund_code: str) -> Optional[FundHolding]:
        """
        按基金代码查询持有记录

        Args:
            fund_code: 基金代码

        Returns:
            FundHolding实例或None
        """
        pass


class BaseSnapshotDB(ABC):
    """持仓快照数据库操作基类"""

    @abstractmethod
    def save_snapshot(self, snapshot: HoldingSnapshot) -> bool:
        """
        保存每日快照

        Args:
            snapshot: HoldingSnapshot实例

        Returns:
            True表示保存成功
        """
        pass

    @abstractmethod
    def get_snapshots(self, start_date: str = "", end_date: str = "") -> List[HoldingSnapshot]:
        """
        获取快照列表

        Args:
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            HoldingSnapshot实例列表
        """
        pass
