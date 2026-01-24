"""
Subabase数据库实现
"""
import os
from typing import Any, Dict, List, Optional

from ..models import WorldHeritage
from .base import BaseHeritageDB, BaseVisitDB

# 尝试导入supabase
try:
    from supabase import Client, create_client
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False
    Client = None


class SubBaseHeritageDB(BaseHeritageDB):
    """世界遗产Subabase数据库实现"""

    def __init__(self):
        if not SUPABASE_AVAILABLE:
            raise ImportError("supabase package is required. Install with: pip install supabase")
        self.client: Client = self._get_client()
        self._visit_dates: Dict[int, str] = {}  # 缓存访问日期

    def _get_client(self) -> Client:
        """获取Supabase客户端"""
        url = os.getenv('SUPABASE_URL')
        key = os.getenv('SUPABASE_KEY')
        if not url or not key:
            raise ValueError("Environment variables SUPABASE_URL and SUPABASE_KEY are required")
        return create_client(url, key)

    def _row_to_heritage(self, row: Dict) -> WorldHeritage:
        """将字典转换为WorldHeritage实例"""
        return WorldHeritage(
            unique_number=row.get('unique_number', 0),
            name_en=row.get('name_en', ''),
            name_zh=row.get('name_zh', ''),
            short_description_en=row.get('short_description_en', ''),
            short_description_zh=row.get('short_description_zh', ''),
            country_en=row.get('country_en', ''),
            country_zh=row.get('country_zh', ''),
            category=row.get('category', ''),
            date_inscribed=row.get('date_inscribed', 0),
            longitude=row.get('longitude', 0.0),
            latitude=row.get('latitude', 0.0),
            area_hectares=row.get('area_hectares', 0.0),
            criteria_txt=row.get('criteria_txt', ''),
            danger=row.get('danger', 0),
            secondary_dates=row.get('secondary_dates', ''),
            date_end=row.get('date_end'),
            danger_list=row.get('danger_list', ''),
        )

    def _load_visit_dates(self) -> None:
        """加载访问日期到缓存"""
        if self._visit_dates:
            return
        result = self.client.table('heritage_visits').select('unique_number, visit_date').execute()
        for row in result.data or []:
            self._visit_dates[row['unique_number']] = row['visit_date']

    def get_all(self) -> List[WorldHeritage]:
        """查询全量遗产"""
        self._load_visit_dates()
        result = self.client.table('heritage_sites').select('*').order('unique_number').execute()
        results = []
        for row in result.data or []:
            heritage = self._row_to_heritage(row)
            heritage.visit_date = self._visit_dates.get(heritage.unique_number)
            results.append(heritage)
        return results

    def get_by_id(self, unique_number: int) -> Optional[WorldHeritage]:
        """按ID查询单条遗产"""
        self._load_visit_dates()
        result = self.client.table('heritage_sites').select('*').eq(
            'unique_number', unique_number
        ).execute()
        row = result.data[0] if result.data else None
        if not row:
            return None
        heritage = self._row_to_heritage(row)
        heritage.visit_date = self._visit_dates.get(unique_number)
        return heritage

    def insert(self, heritage: WorldHeritage) -> None:
        """单条新增遗产"""
        data = heritage.to_dict()
        self.client.table('heritage_sites').insert(data).execute()

    def bulk_insert(self, heritages: List[WorldHeritage]) -> None:
        """批量新增遗产"""
        data = [h.to_dict() for h in heritages]
        # Supabase限制每批1000条
        BATCH_SIZE = 1000
        for i in range(0, len(data), BATCH_SIZE):
            batch = data[i:i + BATCH_SIZE]
            self.client.table('heritage_sites').insert(batch).execute()

    def update(self, heritage: WorldHeritage) -> None:
        """单条更新遗产"""
        data = heritage.to_dict()
        self.client.table('heritage_sites').update(data).eq(
            'unique_number', heritage.unique_number
        ).execute()

    def delete(self, unique_number: int) -> bool:
        """按ID删除遗产"""
        result = self.client.table('heritage_sites').delete().eq(
            'unique_number', unique_number
        ).execute()
        return result.data is not None and len(result.data) > 0

    def get_all_with_visits(self) -> List[WorldHeritage]:
        """查询全量遗产（含访问日期）"""
        return self.get_all()


class SubBaseVisitDB(BaseVisitDB):
    """访问记录Subabase数据库实现"""

    def __init__(self):
        if not SUPABASE_AVAILABLE:
            raise ImportError("supabase package is required. Install with: pip install supabase")
        self.client: Client = self._get_client()

    def _get_client(self) -> Client:
        """获取Supabase客户端"""
        url = os.getenv('SUPABASE_URL')
        key = os.getenv('SUPABASE_KEY')
        if not url or not key:
            raise ValueError("Environment variables SUPABASE_URL and SUPABASE_KEY are required")
        return create_client(url, key)

    def add_visit(self, unique_number: int, visit_date: str) -> bool:
        """新增或更新访问记录"""
        self.client.table('heritage_visits').upsert({
            'unique_number': unique_number,
            'visit_date': visit_date
        }).execute()
        return True

    def get_all_visits(self) -> List[Dict[str, Any]]:
        """查询所有访问记录"""
        result = self.client.table('heritage_visits').select(
            'unique_number, visit_date'
        ).order('unique_number').execute()
        return result.data or []

    def delete_visit(self, unique_number: int) -> bool:
        """按遗产ID删除访问记录"""
        result = self.client.table('heritage_visits').delete().eq(
            'unique_number', unique_number
        ).execute()
        return result.data is not None and len(result.data) > 0

    def is_visited(self, unique_number: int) -> bool:
        """判断遗产是否已访问"""
        result = self.client.table('heritage_visits').select(
            'unique_number'
        ).eq('unique_number', unique_number).execute()
        return result.data is not None and len(result.data) > 0

    def get_visit_date(self, unique_number: int) -> Optional[str]:
        """获取访问日期"""
        result = self.client.table('heritage_visits').select(
            'visit_date'
        ).eq('unique_number', unique_number).execute()
        if result.data:
            return result.data[0]['visit_date']
        return None
