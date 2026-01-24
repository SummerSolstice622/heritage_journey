"""
SQLite数据库实现
"""
import sqlite3
from typing import Any, Dict, List, Optional

from ..models import WorldHeritage
from .base import BaseHeritageDB, BaseVisitDB


class SQLiteHeritageDB(BaseHeritageDB):
    """世界遗产SQLite数据库实现"""

    def __init__(self, db_path: str = '/Users/wangchao/Downloads/life_tracker/heritage.db'):
        self.db_path = db_path

    def _get_connection(self) -> sqlite3.Connection:
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _row_to_heritage(self, row: sqlite3.Row) -> WorldHeritage:
        """将数据库行转换为WorldHeritage实例"""
        return WorldHeritage(
            unique_number=row['unique_number'],
            name_en=row['name_en'] if 'name_en' in row.keys() else '',
            name_zh=row['name_zh'] if 'name_zh' in row.keys() else '',
            short_description_en=row['short_description_en'] if 'short_description_en' in row.keys() else '',
            short_description_zh=row['short_description_zh'] if 'short_description_zh' in row.keys() else '',
            country_en=row['country_en'] if 'country_en' in row.keys() else '',
            country_zh=row['country_zh'] if 'country_zh' in row.keys() else '',
            category=row['category'] if 'category' in row.keys() else '',
            date_inscribed=row['date_inscribed'] if 'date_inscribed' in row.keys() else 0,
            longitude=row['longitude'] if 'longitude' in row.keys() else 0.0,
            latitude=row['latitude'] if 'latitude' in row.keys() else 0.0,
            area_hectares=row['area_hectares'] if 'area_hectares' in row.keys() else 0.0,
            criteria_txt=row['criteria_txt'] if 'criteria_txt' in row.keys() else '',
            danger=row['danger'] if 'danger' in row.keys() else 0,
            secondary_dates=row['secondary_dates'] if 'secondary_dates' in row.keys() else '',
            date_end=row['date_end'] if 'date_end' in row.keys() else None,
            danger_list=row['danger_list'] if 'danger_list' in row.keys() else '',
        )

    def get_all(self) -> List[WorldHeritage]:
        """查询全量遗产"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM heritage_sites ORDER BY unique_number')
            return [self._row_to_heritage(row) for row in cursor.fetchall()]

    def get_by_id(self, unique_number: int) -> Optional[WorldHeritage]:
        """按ID查询单条遗产"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT * FROM heritage_sites WHERE unique_number = ?',
                (unique_number,)
            )
            row = cursor.fetchone()
            return self._row_to_heritage(row) if row else None

    def insert(self, heritage: WorldHeritage) -> None:
        """单条新增遗产"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO heritage_sites (
                    unique_number, name_en, name_zh, short_description_en,
                    short_description_zh, country_en, country_zh, category,
                    date_inscribed, longitude, latitude, area_hectares,
                    criteria_txt, danger, secondary_dates, date_end, danger_list
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                heritage.unique_number, heritage.name_en, heritage.name_zh,
                heritage.short_description_en, heritage.short_description_zh,
                heritage.country_en, heritage.country_zh, heritage.category,
                heritage.date_inscribed, heritage.longitude, heritage.latitude,
                heritage.area_hectares, heritage.criteria_txt, heritage.danger,
                heritage.secondary_dates, heritage.date_end, heritage.danger_list
            ))
            conn.commit()

    def bulk_insert(self, heritages: List[WorldHeritage]) -> None:
        """批量新增遗产"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            for heritage in heritages:
                cursor.execute('''
                    INSERT OR REPLACE INTO heritage_sites (
                        unique_number, name_en, name_zh, short_description_en,
                        short_description_zh, country_en, country_zh, category,
                        date_inscribed, longitude, latitude, area_hectares,
                        criteria_txt, danger, secondary_dates, date_end, danger_list
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    heritage.unique_number, heritage.name_en, heritage.name_zh,
                    heritage.short_description_en, heritage.short_description_zh,
                    heritage.country_en, heritage.country_zh, heritage.category,
                    heritage.date_inscribed, heritage.longitude, heritage.latitude,
                    heritage.area_hectares, heritage.criteria_txt, heritage.danger,
                    heritage.secondary_dates, heritage.date_end, heritage.danger_list
                ))
            conn.commit()

    def update(self, heritage: WorldHeritage) -> None:
        """单条更新遗产"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE heritage_sites SET
                    name_en = ?, name_zh = ?, short_description_en = ?,
                    short_description_zh = ?, country_en = ?, country_zh = ?,
                    category = ?, date_inscribed = ?, longitude = ?,
                    latitude = ?, area_hectares = ?, criteria_txt = ?,
                    danger = ?, secondary_dates = ?, date_end = ?, danger_list = ?
                WHERE unique_number = ?
            ''', (
                heritage.name_en, heritage.name_zh,
                heritage.short_description_en, heritage.short_description_zh,
                heritage.country_en, heritage.country_zh, heritage.category,
                heritage.date_inscribed, heritage.longitude, heritage.latitude,
                heritage.area_hectares, heritage.criteria_txt, heritage.danger,
                heritage.secondary_dates, heritage.date_end, heritage.danger_list,
                heritage.unique_number
            ))
            conn.commit()

    def delete(self, unique_number: int) -> bool:
        """按ID删除遗产"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'DELETE FROM heritage_sites WHERE unique_number = ?',
                (unique_number,)
            )
            conn.commit()
            return cursor.rowcount > 0

    def get_all_with_visits(self) -> List[WorldHeritage]:
        """查询全量遗产（含访问日期）"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT h.*, v.visit_date
                FROM heritage_sites h
                LEFT JOIN heritage_visits v ON h.unique_number = v.unique_number
                ORDER BY h.unique_number
            ''')
            results = []
            for row in cursor.fetchall():
                heritage = self._row_to_heritage(row)
                heritage.visit_date = row['visit_date']
                results.append(heritage)
            return results


class SQLiteVisitDB(BaseVisitDB):
    """访问记录SQLite数据库实现"""

    def __init__(self, db_path: str = '/Users/wangchao/Downloads/life_tracker/heritage.db'):
        self.db_path = db_path

    def _get_connection(self) -> sqlite3.Connection:
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def add_visit(self, unique_number: int, visit_date: str) -> bool:
        """新增或更新访问记录"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO heritage_visits (unique_number, visit_date)
                VALUES (?, ?)
            ''', (unique_number, visit_date))
            conn.commit()
            return True

    def get_all_visits(self) -> List[Dict[str, Any]]:
        """查询所有访问记录"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT unique_number, visit_date FROM heritage_visits ORDER BY unique_number'
            )
            return [
                {'unique_number': row['unique_number'], 'visit_date': row['visit_date']}
                for row in cursor.fetchall()
            ]

    def delete_visit(self, unique_number: int) -> bool:
        """按遗产ID删除访问记录"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'DELETE FROM heritage_visits WHERE unique_number = ?',
                (unique_number,)
            )
            conn.commit()
            return cursor.rowcount > 0

    def is_visited(self, unique_number: int) -> bool:
        """判断遗产是否已访问"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT 1 FROM heritage_visits WHERE unique_number = ?',
                (unique_number,)
            )
            return cursor.fetchone() is not None

    def get_visit_date(self, unique_number: int) -> Optional[str]:
        """获取访问日期"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT visit_date FROM heritage_visits WHERE unique_number = ?',
                (unique_number,)
            )
            row = cursor.fetchone()
            return row['visit_date'] if row else None
