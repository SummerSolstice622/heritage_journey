"""
Supabase数据库实现
"""
import os
from typing import List, Optional

try:
    from supabase import Client, create_client
    HAS_SUPABASE = True
except ImportError:
    HAS_SUPABASE = False
    Client = None
    create_client = None

from .base import FundHolding, HoldingSnapshot, BaseHoldingDB, BaseSnapshotDB


class SupabaseHoldingDB(BaseHoldingDB):
    """持有基金Supabase数据库实现"""

    def __init__(self):
        if not HAS_SUPABASE:
            raise ImportError("supabase module not installed")
        self.client: Client = self._get_client()

    def _get_client(self) -> Client:
        """获取Supabase客户端"""
        url = os.getenv('SUPABASE_URL')
        key = os.getenv('SUPABASE_KEY')
        if not url or not key:
            raise ValueError("Environment variables SUPABASE_URL and SUPABASE_KEY are required")
        return create_client(url, key)

    def _row_to_holding(self, row: dict) -> FundHolding:
        """将字典转换为FundHolding实例"""
        return FundHolding(
            fund_code=row.get('fund_code', ''),
            fund_name=row.get('fund_name', ''),
            shares=row.get('shares', 0.0),
            cost_price=row.get('cost_price', 0.0),
            purchase_date=row.get('purchase_date', '') or '',
            created_at=row.get('created_at'),
            updated_at=row.get('updated_at'),
        )

    def get_all_holdings(self) -> List[FundHolding]:
        """获取所有持有基金记录"""
        results = []
        page_size = 1000
        offset = 0

        while True:
            result = self.client.table('fund_holdings').select('*').order(
                'fund_code'
            ).range(offset, offset + page_size - 1).execute()

            rows = result.data or []
            for row in rows:
                holding = self._row_to_holding(row)
                results.append(holding)

            if len(rows) < page_size:
                break
            offset += page_size

        return results

    def get_holding_by_code(self, fund_code: str) -> Optional[FundHolding]:
        """按基金代码查询持有记录"""
        result = self.client.table('fund_holdings').select('*').eq(
            'fund_code', fund_code
        ).execute()
        rows = result.data or []
        if rows:
            return self._row_to_holding(rows[0])
        return None

    def add_holding(self, holding: FundHolding) -> int:
        """新增持有记录"""
        data = holding.to_dict()
        self.client.table('fund_holdings').insert(data).execute()
        return 1

    def update_holding(self, holding: FundHolding) -> bool:
        """更新持有记录"""
        data = holding.to_dict()
        self.client.table('fund_holdings').update(data).eq(
            'fund_code', holding.fund_code
        ).execute()
        return True

    def delete_holding(self, fund_code: str) -> bool:
        """删除持有记录"""
        result = self.client.table('fund_holdings').delete().eq(
            'fund_code', fund_code
        ).execute()
        return result.data is not None and len(result.data) > 0


class SupabaseSnapshotDB(BaseSnapshotDB):
    """持仓快照Supabase数据库实现"""

    def __init__(self):
        if not HAS_SUPABASE:
            raise ImportError("supabase module not installed")
        self.client: Client = self._get_client()

    def _get_client(self) -> Client:
        """获取Supabase客户端"""
        url = os.getenv('SUPABASE_URL')
        key = os.getenv('SUPABASE_KEY')
        if not url or not key:
            raise ValueError("Environment variables SUPABASE_URL and SUPABASE_KEY are required")
        return create_client(url, key)

    def _row_to_snapshot(self, row: dict) -> HoldingSnapshot:
        """将字典转换为HoldingSnapshot实例"""
        return HoldingSnapshot(
            date=row.get('date', ''),
            total_value=row.get('total_value', 0.0),
            total_cost=row.get('total_cost', 0.0),
            profit=row.get('profit', 0.0),
            profit_rate=row.get('profit_rate', 0.0),
        )

    def save_snapshot(self, snapshot: HoldingSnapshot) -> bool:
        """保存每日快照"""
        data = snapshot.to_dict()
        self.client.table('fund_snapshots').upsert(
            data, on_conflict='date'
        ).execute()
        return True

    def get_snapshots(self, start_date: str = "", end_date: str = "") -> List[HoldingSnapshot]:
        """获取快照列表"""
        results = []
        query = self.client.table('fund_snapshots').select('*').order('date')

        if start_date:
            query = query.gte('date', start_date)
        if end_date:
            query = query.lte('date', end_date)

        result = query.execute()
        rows = result.data or []

        for row in rows:
            snapshot = self._row_to_snapshot(row)
            results.append(snapshot)

        return results
