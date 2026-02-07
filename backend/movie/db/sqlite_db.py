"""
SQLite数据库实现
"""

import os
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .base import BaseMovieDB, MovieInfo

# 获取项目根目录（backend的父目录）
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent

# 从环境变量获取数据库路径
# 优先级：环境变量 > 绝对路径 > 相对于项目根目录
db_path_env = os.getenv("DB_PATH")
if db_path_env:
    DB_PATH = db_path_env
else:
    # 使用绝对路径以确保无论从何处运行都能找到数据库
    default_db = PROJECT_ROOT / "life_track.db"
    DB_PATH = str(default_db.resolve())  # resolve() 确保是绝对路径


class SQLiteMovieDB(BaseMovieDB):
    """电影SQLite数据库实现"""

    def __init__(self, db_path: str = ""):
        self.db_path = db_path or DB_PATH
        # 确保使用绝对路径
        if not os.path.isabs(self.db_path):
            self.db_path = str(PROJECT_ROOT / self.db_path)

    def _get_connection(self) -> sqlite3.Connection:
        """获取数据库连接"""
        # 确保使用绝对路径
        db_path_to_use = self.db_path
        if not os.path.isabs(db_path_to_use):
            db_path_to_use = str(Path(PROJECT_ROOT) / self.db_path)

        # 确保目录存在
        db_dir = os.path.dirname(db_path_to_use)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir, exist_ok=True)

        # 检查数据库文件是否存在和可访问
        if not os.path.exists(db_path_to_use):
            raise FileNotFoundError(
                f"Database file not found: {db_path_to_use}\n"
                f"Please ensure life_track.db exists in the project root directory."
            )

        if not os.access(db_path_to_use, os.R_OK):
            raise PermissionError(
                f"No read permission for database file: {db_path_to_use}"
            )

        try:
            conn = sqlite3.connect(
                db_path_to_use, timeout=30.0, check_same_thread=False
            )
            conn.row_factory = sqlite3.Row
            return conn
        except sqlite3.OperationalError as e:
            raise sqlite3.OperationalError(
                f"Failed to open database at {db_path_to_use}: {e}"
            ) from e

    def _dict_from_row(self, row: sqlite3.Row) -> Dict[str, Any]:
        """将 sqlite Row 转换为字典"""
        return dict(row) if row else None

    def _build_filter_conditions(
        self,
        year: str = "",
        month: str = "",
        rating_min: Optional[float] = None,
        rating_max: Optional[float] = None,
        decade: str = "",
        vote_count_min: Optional[int] = None,
        search: str = "",
    ) -> Tuple[List[str], List[Any], bool]:
        """构建过滤条件"""
        where_clauses = []
        params = []
        need_join = False

        if search:
            where_clauses.append("(m.title LIKE ? OR m.original_title LIKE ?)")
            params.extend([f"%{search}%", f"%{search}%"])
            need_join = True

        if year:
            where_clauses.append(
                "strftime('%Y', replace(r.watched_date, '/', '-')) = ?"
            )
            params.append(year)

        if month:
            where_clauses.append(
                "strftime('%m', replace(r.watched_date, '/', '-')) = ?"
            )
            params.append(month)

        if rating_min is not None:
            where_clauses.append("(m.vote_average IS NULL OR m.vote_average >= ?)")
            params.append(rating_min)
            need_join = True

        if rating_max is not None:
            where_clauses.append("(m.vote_average IS NULL OR m.vote_average <= ?)")
            params.append(rating_max)
            need_join = True

        if decade:
            decade_start = decade.replace("s", "")
            if decade_start.isdigit():
                year_start = int(decade_start)
                year_end = year_start + 9
                where_clauses.append(
                    "CAST(strftime('%Y', m.release_date) AS INTEGER) BETWEEN ? AND ?"
                )
                params.extend([year_start, year_end])
                need_join = True

        if vote_count_min is not None:
            where_clauses.append("(m.vote_count IS NULL OR m.vote_count >= ?)")
            params.append(vote_count_min)
            need_join = True

        return where_clauses, params, need_join

    def get_records(
        self,
        year: str = "",
        month: str = "",
        rating_min: Optional[float] = None,
        rating_max: Optional[float] = None,
        decade: str = "",
        vote_count_min: Optional[int] = None,
        search: str = "",
        sort_by: str = "watched_date",
        sort_order: str = "desc",
        page: int = 1,
        limit: int = 20,
        multiple_watch: bool = False,
    ) -> Tuple[List[Dict[str, Any]], int]:
        """获取观影记录列表"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            where_clauses, params, need_join = self._build_filter_conditions(
                year, month, rating_min, rating_max, decade, vote_count_min, search
            )

            # 添加多次观看过滤
            if multiple_watch:
                where_clauses.append(
                    "(SELECT COUNT(*) FROM movie_records WHERE tmdb_id = m.tmdb_id) > 1"
                )

            where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"

            # 计数查询
            count_sql = f"""
                SELECT COUNT(*) as total
                FROM movie_records r
                {"INNER JOIN movies_info m ON m.tmdb_id = r.tmdb_id" if need_join or decade or search or multiple_watch else ""}
                WHERE {where_sql}
            """
            cursor.execute(count_sql, params)
            total = cursor.fetchone()["total"]

            # 数据查询
            offset = (page - 1) * limit
            order_dir = "DESC" if sort_order == "desc" else "ASC"

            sql = f"""
                SELECT
                    m.tmdb_id,
                    m.title,
                    m.original_title,
                    m.overview,
                    m.release_date,
                    m.poster_path,
                    m.backdrop_path,
                    m.genres,
                    m.vote_average,
                    m.vote_count,
                    r.watched_date,
                    r.rating,
                    r.review,
                    ROW_NUMBER() OVER (PARTITION BY m.tmdb_id ORDER BY r.watched_date ASC) as watch_sequence,
                    (SELECT COUNT(*) FROM movie_records WHERE tmdb_id = m.tmdb_id) as watch_count
                FROM movies_info m
                INNER JOIN movie_records r ON m.tmdb_id = r.tmdb_id
                WHERE {where_sql}
                ORDER BY
                    CASE WHEN ? = 'watched_date' THEN 0 ELSE 1 END,
                    CASE WHEN ? = 'release_date' THEN 0 ELSE 1 END,
                    CASE WHEN ? = 'vote_average' THEN 0 ELSE 1 END,
                    CASE WHEN ? = 'vote_count' THEN 0 ELSE 1 END,
                    CASE
                        WHEN ? = 'watched_date' THEN r.watched_date
                        WHEN ? = 'release_date' THEN m.release_date
                        WHEN ? = 'vote_average' THEN m.vote_average
                        WHEN ? = 'vote_count' THEN m.vote_count
                        ELSE NULL
                    END {order_dir} NULLS LAST,
                    r.watched_date DESC
                LIMIT ? OFFSET ?
            """
            cursor.execute(sql, params + [sort_by] * 8 + [limit, offset])
            records = [self._dict_from_row(row) for row in cursor.fetchall()]

            return records, total

    def get_years(
        self,
        month: str = "",
        decade: str = "",
        rating_min: Optional[float] = None,
        rating_max: Optional[float] = None,
        vote_count_min: Optional[int] = None,
        search: str = "",
    ) -> List[str]:
        """获取观影年份列表"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            where_clauses, params, need_join = self._build_filter_conditions(
                "", month, rating_min, rating_max, decade, vote_count_min, search
            )
            where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"

            if need_join:
                sql = f"""
                    SELECT DISTINCT strftime('%Y', r.watched_date) as year
                    FROM movie_records r
                    INNER JOIN movies_info m ON m.tmdb_id = r.tmdb_id
                    WHERE {where_sql}
                    ORDER BY year DESC
                """
            else:
                sql = f"""
                    SELECT DISTINCT strftime('%Y', r.watched_date) as year
                    FROM movie_records r
                    WHERE {where_sql}
                    ORDER BY year DESC
                """

            cursor.execute(sql, params)
            return [row["year"] for row in cursor.fetchall() if row["year"]]

    def get_months(
        self,
        year: str = "",
        decade: str = "",
        rating_min: Optional[float] = None,
        rating_max: Optional[float] = None,
        vote_count_min: Optional[int] = None,
        search: str = "",
    ) -> List[str]:
        """获取观影月份列表"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            where_clauses, params, need_join = self._build_filter_conditions(
                year, "", rating_min, rating_max, decade, vote_count_min, search
            )
            where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"

            if need_join:
                sql = f"""
                    SELECT DISTINCT strftime('%m', r.watched_date) as month
                    FROM movie_records r
                    INNER JOIN movies_info m ON m.tmdb_id = r.tmdb_id
                    WHERE {where_sql}
                    ORDER BY month ASC
                """
            else:
                sql = f"""
                    SELECT DISTINCT strftime('%m', r.watched_date) as month
                    FROM movie_records r
                    WHERE {where_sql}
                    ORDER BY month ASC
                """

            cursor.execute(sql, params)
            return [row["month"] for row in cursor.fetchall() if row["month"]]

    def get_decades(
        self,
        year: str = "",
        month: str = "",
        rating_min: Optional[float] = None,
        rating_max: Optional[float] = None,
        vote_count_min: Optional[int] = None,
        search: str = "",
    ) -> List[str]:
        """获取出品年代列表"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            where_clauses, params, _ = self._build_filter_conditions(
                year, month, rating_min, rating_max, "", vote_count_min, search
            )
            where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"

            sql = f"""
                SELECT DISTINCT (CAST(strftime('%Y', m.release_date) AS INTEGER) / 10 * 10) as decade
                FROM movie_records r
                INNER JOIN movies_info m ON m.tmdb_id = r.tmdb_id
                WHERE {where_sql} AND m.release_date IS NOT NULL
                ORDER BY decade ASC
            """

            cursor.execute(sql, params)
            return [f"{row['decade']}s" for row in cursor.fetchall() if row["decade"]]

    def get_stats(self) -> Dict[str, Any]:
        """获取观影统计"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # 总数
            cursor.execute("SELECT COUNT(*) as total FROM movie_records")
            total = cursor.fetchone()["total"]

            # 按年统计
            cursor.execute(
                """
                SELECT strftime('%Y', watched_date) as year, COUNT(*) as count
                FROM movie_records
                GROUP BY year
                ORDER BY year DESC
            """
            )
            by_year = [
                {"year": row["year"], "count": row["count"]}
                for row in cursor.fetchall()
            ]

            return {
                "total": total,
                "by_year": by_year,
            }

    def get_movie_detail(self, tmdb_id: int) -> Optional[Dict[str, Any]]:
        """获取电影详情"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # 查询电影信息
            cursor.execute("SELECT * FROM movies_info WHERE tmdb_id = ?", (tmdb_id,))
            movie_row = cursor.fetchone()
            if not movie_row:
                return None

            movie = self._dict_from_row(movie_row)

            # 查询观影记录
            cursor.execute(
                """
                SELECT watched_date, rating, review
                FROM movie_records
                WHERE tmdb_id = ?
                ORDER BY watched_date DESC
            """,
                (tmdb_id,),
            )
            records = [self._dict_from_row(row) for row in cursor.fetchall()]

            return {
                "movie": movie,
                "records": records,
            }

    def add_movie_info(self, movie: MovieInfo) -> bool:
        """添加电影信息"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT OR REPLACE INTO movies_info (
                    tmdb_id, title, original_title, overview, release_date,
                    poster_path, backdrop_path, genres, vote_average, vote_count,
                    runtime
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    movie.tmdb_id,
                    movie.title,
                    movie.original_title,
                    movie.overview,
                    movie.release_date,
                    movie.poster_path,
                    movie.backdrop_path,
                    movie.genres,
                    movie.vote_average,
                    movie.vote_count,
                    movie.runtime,
                ),
            )
            conn.commit()
            return True

    def add_record(
        self,
        tmdb_id: int,
        watched_date: str,
        rating: Optional[float] = None,
        review: str = "",
    ) -> bool:
        """添加观影记录"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO movie_records (tmdb_id, watched_date, rating, review)
                VALUES (?, ?, ?, ?)
            """,
                (tmdb_id, watched_date, rating, review),
            )
            conn.commit()
            return True

    def movie_exists(self, tmdb_id: int) -> bool:
        """检查电影是否存在"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM movies_info WHERE tmdb_id = ?", (tmdb_id,))
            return cursor.fetchone() is not None

    def update_watched_date(self, tmdb_id: int, old_date: str, new_date: str) -> bool:
        """更新观影日期"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # 标准化日期格式（支持 / 和 - 分隔）
            old_date_normalized = old_date.replace("/", "-")
            cursor.execute(
                """
                UPDATE movie_records
                SET watched_date = ?
                WHERE tmdb_id = ? AND replace(watched_date, '/', '-') = ?
            """,
                (new_date, tmdb_id, old_date_normalized),
            )
            conn.commit()
            return cursor.rowcount > 0

    def delete_record(self, tmdb_id: int, watched_date: str) -> bool:
        """删除观影记录（不删除电影信息）"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # 标准化日期格式
            watched_date_normalized = watched_date.replace("/", "-")
            cursor.execute(
                """
                DELETE FROM movie_records
                WHERE tmdb_id = ? AND replace(watched_date, '/', '-') = ?
            """,
                (tmdb_id, watched_date_normalized),
            )
            conn.commit()
            return cursor.rowcount > 0
