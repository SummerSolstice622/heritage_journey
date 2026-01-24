"""
数据库操作类 - 封装所有数据库访问
"""
import sqlite3
from typing import List, Dict, Optional, Any, Tuple
from contextlib import contextmanager


class DBHandler:
    """数据库操作封装类"""

    def __init__(self, database: str = '/Users/wangchao/Downloads/life_tracker/heritage.db'):
        self.database = database

    @contextmanager
    def get_connection(self):
        """获取数据库连接"""
        conn = sqlite3.connect(self.database)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    # ==================== Sites 操作 ====================

    def get_heritage_sites(
        self,
        country: str = '',
        category: str = '',
        date_inscribed: str = '',
        search: str = '',
        visited_only: bool = False,
        visit_year: str = '',
        transboundary: bool = None,
        danger: bool = None,
        page: int = 1,
        limit: int = 20
    ) -> Tuple[List[Dict], int, Dict[str, int]]:
        """
        获取遗产列表

        Args:
            transboundary: 是否只显示跨国遗产 (True=是跨国, False=不是跨国, None=不限制)
            danger: 是否只显示濒危遗产 (True=是濒危, False=不是濒危, None=不限制)

        Returns:
            heritage_sites: 遗产列表
            total: 总数
            by_category: 按类别统计
        """
        query = '''
            SELECT s.*, v.visit_date
            FROM heritage_sites s
            LEFT JOIN heritage_visits v ON s.unique_number = v.unique_number
            WHERE 1=1
        '''
        params = []

        if country:
            query += ' AND s.country_zh LIKE ?'
            params.append(f'%{country}%')

        if category:
            query += ' AND s.category = ?'
            params.append(category)

        if date_inscribed:
            query += ' AND s.date_inscribed = ?'
            params.append(int(date_inscribed))

        if search:
            query += ' AND (s.name_en LIKE ? OR s.name_zh LIKE ? OR s.short_description_en LIKE ?)'
            search_term = f'%{search}%'
            params.extend([search_term, search_term, search_term])

        if visited_only:
            query += ' AND v.visit_date IS NOT NULL'

        if visit_year:
            query += ' AND strftime("%Y", v.visit_date) = ?'
            params.append(visit_year)

        # 跨国遗产筛选 (通过检查 country_zh 是否包含逗号)
        if transboundary is True or transboundary == 'true':
            query += ' AND (s.country_zh LIKE "%,%" OR (s.country_en LIKE "%,%" AND (s.country_zh IS NULL OR s.country_zh = "")))'
        elif transboundary is False or transboundary == 'false':
            query += ' AND s.country_zh NOT LIKE "%,%" AND (s.country_en NOT LIKE "%,%" OR s.country_zh IS NOT NULL)'

        # 濒危遗产筛选 (danger=1 表示濒危, 0 表示非濒危)
        if danger is True or danger == 'true':
            query += ' AND s.danger = 1'
        elif danger is False or danger == 'false':
            query += ' AND s.danger = 0'

        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 获取总数
            count_query = 'SELECT COUNT(*) as total FROM (' + query + ')'
            cursor.execute(count_query, params)
            total = cursor.fetchone()['total']

            # 获取按类别统计
            category_query = 'SELECT category, COUNT(*) as cnt FROM (' + query + ') GROUP BY category'
            cursor.execute(category_query, params)
            by_category = {row['category']: row['cnt'] for row in cursor.fetchall()}

            # 分页
            offset = (page - 1) * limit
            query += ' ORDER BY s.unique_number LIMIT ? OFFSET ?'
            params.extend([limit, offset])

            cursor.execute(query, params)
            heritage_sites = [dict(row) for row in cursor.fetchall()]

            return heritage_sites, total, by_category

    def get_site_by_id(self, unique_number: int) -> Optional[Dict[str, Any]]:
        """根据ID获取遗产详情"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT s.*, v.visit_date
                FROM heritage_sites s
                LEFT JOIN heritage_visits v ON s.unique_number = v.unique_number
                WHERE s.unique_number = ?
            ''', (unique_number,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_all_countries(
        self,
        visited_only: bool = False,
        visit_year: str = '',
        date_inscribed: str = '',
        transboundary: bool = None,
        danger: bool = None
    ) -> List[Dict[str, str]]:
        """获取所有国家列表"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 构建基础查询
            query = '''
                SELECT DISTINCT s.country_zh
                FROM heritage_sites s
                LEFT JOIN heritage_visits v ON s.unique_number = v.unique_number
            '''
            params = []
            where_clauses = []

            # 优先使用 visit_year 过滤（最具体）
            if visit_year:
                where_clauses.append("strftime('%Y', v.visit_date) = ?")
                params.append(visit_year)
            elif visited_only:
                where_clauses.append('v.visit_date IS NOT NULL')

            # 添加 date_inscribed 过滤
            if date_inscribed:
                where_clauses.append('s.date_inscribed = ?')
                params.append(int(date_inscribed))

            # 添加 transboundary 过滤
            if transboundary is True or transboundary == 'true':
                where_clauses.append('(s.country_zh LIKE "%,%" OR (s.country_en LIKE "%,%" AND (s.country_zh IS NULL OR s.country_zh = "")))')
            elif transboundary is False or transboundary == 'false':
                where_clauses.append('s.country_zh NOT LIKE "%,%" AND (s.country_en NOT LIKE "%,%" OR s.country_zh IS NOT NULL)')

            # 添加 danger 过滤 (danger=1 表示濒危, 0 表示非濒危)
            if danger is True or danger == 'true':
                where_clauses.append('s.danger = 1')
            elif danger is False or danger == 'false':
                where_clauses.append('s.danger = 0')

            # 组合 WHERE 子句
            if where_clauses:
                query += ' WHERE ' + ' AND '.join(where_clauses)

            cursor.execute(query, params)

            rows = cursor.fetchall()

            # 拆分多国家，每行一个
            country_set = set()
            for row in rows:
                for c in row['country_zh'].split(','):
                    c = c.strip()
                    if c:
                        country_set.add(c)

            return [{'country_zh': c} for c in sorted(country_set)]

    def get_categories(
        self,
        country: str = '',
        visited_only: bool = False,
        visit_year: str = '',
        date_inscribed: str = '',
        transboundary: bool = None,
        danger: bool = None
    ) -> List[str]:
        """获取所有遗产类别"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            query = 'SELECT DISTINCT s.category FROM heritage_sites s'
            params = []
            joins = []
            where_clauses = []

            # 处理 visit_year 和 visited_only
            if visit_year:
                joins.append('INNER JOIN heritage_visits v ON s.unique_number = v.unique_number')
                where_clauses.append("strftime('%Y', v.visit_date) = ?")
                params.append(visit_year)
            elif visited_only:
                joins.append('INNER JOIN heritage_visits v ON s.unique_number = v.unique_number')
                where_clauses.append('v.visit_date IS NOT NULL')

            # 处理 date_inscribed
            if date_inscribed:
                where_clauses.append('s.date_inscribed = ?')
                params.append(int(date_inscribed))

            # 处理 country
            if country:
                where_clauses.append('s.country_zh LIKE ?')
                params.append(f'%{country}%')

            # 处理 transboundary
            if transboundary is True or transboundary == 'true':
                where_clauses.append('(s.country_zh LIKE "%,%" OR (s.country_en LIKE "%,%" AND (s.country_zh IS NULL OR s.country_zh = "")))')
            elif transboundary is False or transboundary == 'false':
                where_clauses.append('s.country_zh NOT LIKE "%,%" AND (s.country_en NOT LIKE "%,%" OR s.country_zh IS NOT NULL)')

            # 处理 danger (danger=1 表示濒危, 0 表示非濒危)
            if danger is True or danger == 'true':
                where_clauses.append('s.danger = 1')
            elif danger is False or danger == 'false':
                where_clauses.append('s.danger = 0')

            # 组合 JOIN 和 WHERE
            if joins:
                query += ' ' + ' '.join(joins)
            if where_clauses:
                query += ' WHERE ' + ' AND '.join(where_clauses)

            query += ' ORDER BY s.category'

            cursor.execute(query, params)
            return [row['category'] for row in cursor.fetchall()]

    def get_years(
        self,
        country: str = '',
        category: str = '',
        visited_only: bool = False,
        visit_year: str = '',
        transboundary: bool = None,
        danger: bool = None
    ) -> List[int]:
        """获取所有列入年份"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            query = 'SELECT DISTINCT s.date_inscribed FROM heritage_sites s'
            params = []
            joins = []
            where_clauses = []

            if visit_year:
                joins.append('INNER JOIN heritage_visits v ON s.unique_number = v.unique_number')
                where_clauses.append("strftime('%Y', v.visit_date) = ?")
                params.append(visit_year)
            elif visited_only:
                joins.append('INNER JOIN heritage_visits v ON s.unique_number = v.unique_number')
                where_clauses.append('v.visit_date IS NOT NULL')

            # 处理 transboundary
            if transboundary is True or transboundary == 'true':
                where_clauses.append('(s.country_zh LIKE "%,%" OR (s.country_en LIKE "%,%" AND (s.country_zh IS NULL OR s.country_zh = "")))')
            elif transboundary is False or transboundary == 'false':
                where_clauses.append('s.country_zh NOT LIKE "%,%" AND (s.country_en NOT LIKE "%,%" OR s.country_zh IS NOT NULL)')

            # 处理 danger (danger=1 表示濒危, 0 表示非濒危)
            if danger is True or danger == 'true':
                where_clauses.append('s.danger = 1')
            elif danger is False or danger == 'false':
                where_clauses.append('s.danger = 0')

            if country:
                where_clauses.append('s.country_zh LIKE ?')
                params.append(f'%{country}%')

            if category:
                where_clauses.append('s.category = ?')
                params.append(category)

            # 组合查询
            if joins:
                query += ' ' + ' '.join(joins)
            if where_clauses:
                query += ' WHERE ' + ' AND '.join(where_clauses)

            query += ' ORDER BY s.date_inscribed DESC'

            cursor.execute(query, params)
            return [row['date_inscribed'] for row in cursor.fetchall()]

    def get_visit_years(
        self,
        country: str = '',
        category: str = '',
        date_inscribed: str = '',
        visited_only: bool = False,
        transboundary: bool = None,
        danger: bool = None
    ) -> List[int]:
        """获取所有有到访记录的年份"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            query = '''
                SELECT DISTINCT CAST(strftime('%Y', v.visit_date) AS INTEGER) as visit_year
                FROM heritage_visits v
                INNER JOIN heritage_sites s ON v.unique_number = s.unique_number
            '''
            params = []
            where_clauses = ['v.visit_date IS NOT NULL']

            # 添加其他过滤条件
            if country:
                where_clauses.append('s.country_zh LIKE ?')
                params.append(f'%{country}%')

            if category:
                where_clauses.append('s.category = ?')
                params.append(category)

            if date_inscribed:
                where_clauses.append('s.date_inscribed = ?')
                params.append(int(date_inscribed))

            # 处理 transboundary
            if transboundary is True or transboundary == 'true':
                where_clauses.append('(s.country_zh LIKE "%,%" OR (s.country_en LIKE "%,%" AND (s.country_zh IS NULL OR s.country_zh = "")))')
            elif transboundary is False or transboundary == 'false':
                where_clauses.append('s.country_zh NOT LIKE "%,%" AND (s.country_en NOT LIKE "%,%" OR s.country_zh IS NOT NULL)')

            # 处理 danger (danger=1 表示濒危, 0 表示非濒危)
            if danger is True or danger == 'true':
                where_clauses.append('s.danger = 1')
            elif danger is False or danger == 'false':
                where_clauses.append('s.danger = 0')

            # 组合 WHERE 子句
            if where_clauses:
                query += ' WHERE ' + ' AND '.join(where_clauses)

            query += ' ORDER BY visit_year DESC'

            cursor.execute(query, params)
            return [row['visit_year'] for row in cursor.fetchall()]

    # ==================== Visits 操作 ====================

    def get_visited_heritage_sites(self, page: int = 1, limit: int = 20) -> Tuple[List[Dict], int]:
        """获取已到访的遗产列表"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute('SELECT COUNT(*) as total FROM heritage_visits')
            total = cursor.fetchone()['total']

            offset = (page - 1) * limit
            cursor.execute('''
                SELECT s.*, v.visit_date
                FROM heritage_sites s
                INNER JOIN heritage_visits v ON s.unique_number = v.unique_number
                ORDER BY s.unique_number
                LIMIT ? OFFSET ?
            ''', (limit, offset))
            heritage_sites = [dict(row) for row in cursor.fetchall()]

            return heritage_sites, total

    def add_visit(self, unique_number: int, visit_date: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """添加或更新访问记录"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 检查站点是否存在
            cursor.execute('SELECT * FROM heritage_sites WHERE unique_number = ?', (unique_number,))
            if not cursor.fetchone():
                return None

            # 检查是否已有访问记录
            cursor.execute('SELECT * FROM heritage_visits WHERE unique_number = ?', (unique_number,))
            existing = cursor.fetchone()

            if existing:
                cursor.execute('UPDATE heritage_visits SET visit_date = ? WHERE unique_number = ?',
                               (visit_date, unique_number))
            else:
                cursor.execute('INSERT INTO heritage_visits (unique_number, visit_date) VALUES (?, ?)',
                               (unique_number, visit_date))

            conn.commit()

            # 返回更新后的记录
            cursor.execute('''
                SELECT s.*, v.visit_date
                FROM heritage_sites s
                LEFT JOIN heritage_visits v ON s.unique_number = v.unique_number
                WHERE s.unique_number = ?
            ''', (unique_number,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def remove_visit(self, unique_number: int) -> bool:
        """删除访问记录"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM heritage_visits WHERE unique_number = ?', (unique_number,))
            conn.commit()
            return cursor.rowcount > 0

    # ==================== 统计操作 ====================

    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 总遗产数
            cursor.execute('SELECT COUNT(*) as total FROM heritage_sites')
            total = cursor.fetchone()['total']

            # 已到访数
            cursor.execute('SELECT COUNT(*) as visited FROM heritage_visits')
            visited = cursor.fetchone()['visited']

            # 国家数
            cursor.execute('SELECT country_zh FROM heritage_sites')
            countries_set = set()
            for row in cursor.fetchall():
                for c in row['country_zh'].split(','):
                    c = c.strip()
                    if c:
                        countries_set.add(c)
            countries = len(countries_set)

            # 按类别统计
            cursor.execute('SELECT category, COUNT(*) as cnt FROM heritage_sites GROUP BY category')
            by_category = {row['category']: row['cnt'] for row in cursor.fetchall()}

            return {
                'total_heritage_sites': total,
                'visited_heritage_sites': visited,
                'total_countries': countries,
                'by_category': by_category
            }
