"""
世界遗产数据导入处理器
"""
import sqlite3
import openpyxl
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
from backend.db_handler import DBHandler


@dataclass
class ImportResult:
    """导入结果"""
    is_valid: bool
    missing_columns: List[str]
    total_rows: int
    to_add: List[Dict]
    to_update: List[Dict]
    to_delete: List[Dict]


class ImportHandler:
    """处理世界遗产数据导入"""

    # Excel 必须包含的列
    REQUIRED_COLUMNS = [
        'unique_number', 'name_en', 'short_description_en',
        'states_name_en', 'category_short', 'date_inscribed',
        'longitude', 'latitude', 'criteria_txt'
    ]

    # 与数据库字段的映射
    COLUMN_MAP = {
        'unique_number': 'unique_number',
        'name_en': 'name_en',
        'name_zh': 'name_zh',
        'short_description_en': 'short_description_en',
        'short_description_zh': 'short_description_zh',
        'states_name_en': 'country_en',
        'states_name_zh': 'country_zh',
        'category_short': 'category',
        'date_inscribed': 'date_inscribed',
        'longitude': 'longitude',
        'latitude': 'latitude',
        'area_hectares': 'area_hectares',
        'criteria_txt': 'criteria_txt',
        'danger': 'danger',
        'secondary_dates': 'secondary_dates',
        'date_end': 'date_end',
        'danger_list': 'danger_list',
    }

    # 比较时忽略的字段
    IGNORE_FIELDS = ['id', 'created_at']

    def __init__(self, db_path: str = '/Users/wangchao/Downloads/life_tracker/heritage.db'):
        self.db_path = db_path
        self.db = DBHandler(db_path)

    def validate_and_analyze(self, excel_path: str) -> ImportResult:
        """
        验证 Excel 并分析差异

        Returns:
            ImportResult: 包含验证结果和差异分析
        """
        # 读取 Excel
        wb = openpyxl.load_workbook(excel_path)
        ws = wb.active

        # 获取表头
        headers = {}
        for col_idx, cell in enumerate(ws[1], 1):
            if cell.value:
                headers[cell.value] = col_idx

        # 检查必需列
        missing = [col for col in self.REQUIRED_COLUMNS if col not in headers]
        if missing:
            return ImportResult(
                is_valid=False,
                missing_columns=missing,
                total_rows=0,
                to_add=[],
                to_update=[],
                to_delete=[]
            )

        # 读取 Excel 数据
        excel_data = {}
        for row_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
            if row_idx == 1:
                continue
            unique_number = row[headers['unique_number'] - 1]
            if unique_number:
                excel_data[unique_number] = self._row_to_site(row, headers)

        # 获取数据库数据
        db_data = self._get_db_data()

        # 分析差异
        to_add = []      # Excel 有，数据库没有
        to_update = []   # 两者都有，字段有变化
        to_delete = []   # 数据库有，Excel 没有

        excel_numbers = set(excel_data.keys())
        db_numbers = set(db_data.keys())

        # 新增
        for num in excel_numbers - db_numbers:
            to_add.append(excel_data[num])

        # 删除
        for num in db_numbers - excel_numbers:
            to_delete.append(db_data[num])

        # 更新
        for num in excel_numbers & db_numbers:
            changes = self._compare_records(db_data[num], excel_data[num])
            if changes:
                to_update.append({
                    'unique_number': num,
                    'name_zh': db_data[num].get('name_zh'),
                    'name_en': db_data[num].get('name_en'),
                    'changed_fields': list(changes.keys()),
                    'old_values': {k: db_data[num].get(k) for k in changes},
                    'new_values': {k: excel_data[num].get(k) for k in changes}
                })

        return ImportResult(
            is_valid=True,
            missing_columns=[],
            total_rows=len(excel_data),
            to_add=to_add,
            to_update=to_update,
            to_delete=to_delete
        )

    def execute_import(
        self,
        add_numbers: List[int],
        update_numbers: List[int],
        delete_numbers: List[int],
        excel_path: str
    ) -> Dict[str, int]:
        """
        执行实际导入

        Returns:
            Dict[str, int]: 统计结果 {'added': x, 'updated': y, 'deleted': z}
        """
        # 读取 Excel
        wb = openpyxl.load_workbook(excel_path)
        ws = wb.active
        headers = {}
        for col_idx, cell in enumerate(ws[1], 1):
            if cell.value:
                headers[cell.value] = col_idx

        excel_data = {}
        for row_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
            if row_idx == 1:
                continue
            unique_number = row[headers['unique_number'] - 1]
            if unique_number:
                excel_data[unique_number] = self._row_to_site(row, headers)

        stats = {'added': 0, 'updated': 0, 'deleted': 0}

        with self.db.get_connection() as conn:
            cursor = conn.cursor()

            # 新增
            for num in add_numbers:
                if num in excel_data:
                    self._insert_site(cursor, excel_data[num])
                    stats['added'] += 1

            # 更新
            for num in update_numbers:
                if num in excel_data:
                    self._update_site(cursor, num, excel_data[num])
                    stats['updated'] += 1

            # 删除（先删除 heritage_visits，再删除 heritage_sites）
            for num in delete_numbers:
                cursor.execute('DELETE FROM heritage_visits WHERE unique_number = ?', (num,))
                cursor.execute('DELETE FROM heritage_sites WHERE unique_number = ?', (num,))
                if cursor.rowcount > 0:
                    stats['deleted'] += 1

            conn.commit()

        return stats

    def _row_to_site(self, row: Tuple, headers: Dict) -> Dict:
        """将 Excel 行转换为站点数据"""
        site = {}
        for excel_col, db_field in self.COLUMN_MAP.items():
            if excel_col in headers:
                value = row[headers[excel_col] - 1]
                # 转换 danger 为整数
                if db_field == 'danger':
                    value = int(value) if value else 0
                # 转换 date_end 为整数
                elif db_field == 'date_end':
                    value = int(value) if value else None
                site[db_field] = value
        return site

    def _get_db_data(self) -> Dict[int, Dict]:
        """获取数据库中所有站点"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM heritage_sites')
            return {row['unique_number']: dict(row) for row in cursor.fetchall()}

    def _compare_records(self, db_record: Dict, excel_record: Dict) -> Dict:
        """比较两条记录，返回有变化的字段"""
        changes = {}
        for key in excel_record:
            if key in self.IGNORE_FIELDS:
                continue
            db_val = db_record.get(key)
            excel_val = excel_record.get(key)
            if db_val != excel_val:
                changes[key] = excel_val
        return changes

    def _insert_site(self, cursor, site: Dict):
        """插入新站点"""
        cols = ', '.join(site.keys())
        placeholders = ', '.join(['?'] * len(site))
        cursor.execute(
            f'INSERT INTO heritage_sites ({cols}) VALUES ({placeholders})',
            list(site.values())
        )

    def _update_site(self, cursor, unique_number: int, site: Dict):
        """更新站点"""
        updates = ', '.join([f'{k} = ?' for k in site.keys()])
        cursor.execute(
            f'UPDATE heritage_sites SET {updates} WHERE unique_number = ?',
            list(site.values()) + [unique_number]
        )
