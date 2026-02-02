"""
Supabase数据库实现
"""

import os
from typing import Any, Dict, List

try:
    from supabase import Client, create_client

    HAS_SUPABASE = True
except ImportError:
    HAS_SUPABASE = False
    Client = None
    create_client = None

from ..models import WorldHeritage
from .base import BaseHeritageDB, BaseVisitDB


class SupabaseHeritageDB(BaseHeritageDB):
    """世界遗产Supabase数据库实现"""

    def __init__(self):
        if not HAS_SUPABASE:
            raise ImportError(
                "supabase module not installed. Please install it with: pip install supabase"
            )
        self.client: Client = self._get_client()

    def _get_client(self) -> Client:
        """获取Supabase客户端"""
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")
        if not url or not key:
            raise ValueError(
                "Environment variables SUPABASE_URL and SUPABASE_KEY are required"
            )
        return create_client(url, key)

    def _row_to_heritage(self, row: Dict) -> WorldHeritage:
        """将字典转换为WorldHeritage实例"""
        return WorldHeritage(
            unique_number=row.get("unique_number", 0),
            name_en=row.get("name_en", ""),
            name_zh=row.get("name_zh", ""),
            short_description_en=row.get("short_description_en", ""),
            short_description_zh=row.get("short_description_zh", ""),
            country_en=row.get("country_en", ""),
            country_zh=row.get("country_zh", ""),
            category=row.get("category", ""),
            date_inscribed=row.get("date_inscribed", 0),
            longitude=row.get("longitude", 0.0),
            latitude=row.get("latitude", 0.0),
            area_hectares=row.get("area_hectares", 0.0),
            criteria_txt=row.get("criteria_txt", ""),
            danger=row.get("danger", 0),
            transboundary=row.get("transboundary", 0),
            secondary_dates=row.get("secondary_dates", ""),
            date_end=row.get("date_end"),
            danger_list=row.get("danger_list", ""),
        )

    def get_all(self) -> List[WorldHeritage]:
        """查询全量遗产（处理 Supabase 默认 1000 条限制）"""
        results = []
        page_size = 1000
        offset = 0

        while True:
            result = (
                self.client.table("heritage_sites")
                .select("*")
                .order("unique_number")
                .range(offset, offset + page_size - 1)
                .execute()
            )

            rows = result.data or []
            for row in rows:
                heritage = self._row_to_heritage(row)
                results.append(heritage)

            # 如果返回的数据少于 page_size，说明已经是最后一页
            if len(rows) < page_size:
                break
            offset += page_size

        return results

    def bulk_insert(self, heritages: List[WorldHeritage]) -> None:
        """批量新增或更新遗产（upsert）"""
        data = [h.to_dict() for h in heritages]
        # Supabase限制每批1000条
        BATCH_SIZE = 1000
        for i in range(0, len(data), BATCH_SIZE):
            batch = data[i : i + BATCH_SIZE]
            # 使用 upsert，如果 unique_number 已存在则更新
            self.client.table("heritage_sites").upsert(
                batch, on_conflict="unique_number"
            ).execute()

    def update(self, heritage: WorldHeritage) -> None:
        """单条更新遗产"""
        data = heritage.to_dict()
        self.client.table("heritage_sites").update(data).eq(
            "unique_number", heritage.unique_number
        ).execute()

    def delete(self, unique_number: int) -> bool:
        """按ID删除遗产"""
        result = (
            self.client.table("heritage_sites")
            .delete()
            .eq("unique_number", unique_number)
            .execute()
        )
        return result.data is not None and len(result.data) > 0


class SupabaseVisitDB(BaseVisitDB):
    """访问记录Supabase数据库实现"""

    def __init__(self):
        if not HAS_SUPABASE:
            raise ImportError("supabase module not installed")
        self.client: Client = self._get_client()

    def _get_client(self) -> Client:
        """获取Supabase客户端"""
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")
        if not url or not key:
            raise ValueError(
                "Environment variables SUPABASE_URL and SUPABASE_KEY are required"
            )
        return create_client(url, key)

    def add_visit(self, unique_number: int, visit_date: str) -> bool:
        """新增或更新访问记录"""
        self.client.table("heritage_visits").upsert(
            {"unique_number": unique_number, "visit_date": visit_date},
            on_conflict="unique_number",
        ).execute()
        return True

    def get_all_visits(self) -> List[Dict[str, Any]]:
        """查询所有访问记录"""
        result = (
            self.client.table("heritage_visits")
            .select("unique_number, visit_date")
            .order("unique_number")
            .execute()
        )
        return result.data or []

    def delete_visit(self, unique_number: int) -> bool:
        """按遗产ID删除访问记录"""
        result = (
            self.client.table("heritage_visits")
            .delete()
            .eq("unique_number", unique_number)
            .execute()
        )
        return result.data is not None and len(result.data) > 0
