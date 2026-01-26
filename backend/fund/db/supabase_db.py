"""
持有基金 Supabase 数据库实现
"""
import os
from typing import Any, Dict, List, Optional
from datetime import datetime

from .base import BaseHoldingDB, BaseSnapshotDB, FundHolding, HoldingSnapshot

try:
    from supabase import create_client, Client
except ImportError:
    create_client = None
    Client = None

# Supabase 配置
SUPABASE_URL = os.getenv('SUPABASE_URL', '')
SUPABASE_KEY = os.getenv('SUPABASE_KEY', '')


class SupabaseHoldingDB(BaseHoldingDB):
    """持有基金 Supabase 数据库实现"""

    def __init__(self):
        if not create_client:
            raise ImportError("supabase-py is required for Supabase support")
        if not SUPABASE_URL or not SUPABASE_KEY:
            raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set")
        
        self.client: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        self.table = 'fund_holdings'

    def _row_to_holding(self, data: Dict[str, Any]) -> FundHolding:
        """将数据库行转换为 FundHolding 实例"""
        return FundHolding(
            id=data.get('id'),
            fund_code=data.get('fund_code', ''),
            fund_name=data.get('fund_name', ''),
            shares=data.get('shares', 0.0),
            cost_price=data.get('cost_price', 0.0),
            purchase_date=data.get('purchase_date', ''),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at'),
        )

    def get_all_holdings(self) -> List[FundHolding]:
        """获取所有持有基金记录"""
        response = self.client.table(self.table).select('*').order('created_at', desc=True).execute()
        return [self._row_to_holding(row) for row in response.data]

    def add_holding(self, holding: FundHolding) -> int:
        """新增持有记录"""
        now = datetime.now().isoformat()
        data = {
            'fund_code': holding.fund_code,
            'fund_name': holding.fund_name,
            'shares': holding.shares,
            'cost_price': holding.cost_price,
            'purchase_date': holding.purchase_date,
            'created_at': now,
            'updated_at': now
        }
        response = self.client.table(self.table).insert(data).execute()
        return response.data[0]['id'] if response.data else 0

    def update_holding(self, holding: FundHolding) -> bool:
        """更新持有记录"""
        now = datetime.now().isoformat()
        data = {
            'fund_name': holding.fund_name,
            'shares': holding.shares,
            'cost_price': holding.cost_price,
            'purchase_date': holding.purchase_date,
            'updated_at': now
        }
        response = self.client.table(self.table).update(data).eq('id', holding.id).execute()
        return len(response.data) > 0

    def delete_holding(self, holding_id: int) -> bool:
        """删除持有记录"""
        response = self.client.table(self.table).delete().eq('id', holding_id).execute()
        return len(response.data) > 0

    def get_holding_by_code(self, fund_code: str) -> Optional[FundHolding]:
        """按基金代码查询持有记录"""
        response = self.client.table(self.table).select('*').eq('fund_code', fund_code).execute()
        return self._row_to_holding(response.data[0]) if response.data else None


class SupabaseSnapshotDB(BaseSnapshotDB):
    """持仓快照 Supabase 数据库实现"""

    def __init__(self):
        if not create_client:
            raise ImportError("supabase-py is required for Supabase support")
        if not SUPABASE_URL or not SUPABASE_KEY:
            raise ValueError("SUPABASE_URL and SUPABASE_KEY must be set")
        
        self.client: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
        self.table = 'holding_snapshots'

    def _row_to_snapshot(self, data: Dict[str, Any]) -> HoldingSnapshot:
        """将数据库行转换为 HoldingSnapshot 实例"""
        return HoldingSnapshot(
            date=data.get('date', ''),
            total_value=data.get('total_value', 0.0),
            total_cost=data.get('total_cost', 0.0),
            profit=data.get('profit', 0.0),
            profit_rate=data.get('profit_rate', 0.0),
        )

    def save_snapshot(self, snapshot: HoldingSnapshot) -> bool:
        """保存每日快照"""
        data = {
            'date': snapshot.date,
            'total_value': snapshot.total_value,
            'total_cost': snapshot.total_cost,
            'profit': snapshot.profit,
            'profit_rate': snapshot.profit_rate
        }
        # Upsert: 如果日期已存在则更新
        response = self.client.table(self.table).upsert(data, on_conflict='date').execute()
        return len(response.data) > 0

    def get_snapshots(self, start_date: str = "", end_date: str = "") -> List[HoldingSnapshot]:
        """获取快照列表"""
        query = self.client.table(self.table).select('*')
        
        if start_date:
            query = query.gte('date', start_date)
        if end_date:
            query = query.lte('date', end_date)
        
        response = query.order('date').execute()
        return [self._row_to_snapshot(row) for row in response.data]
