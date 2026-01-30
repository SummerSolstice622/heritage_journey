"""
电影相关 API 路由
所有路由以 /movie 为前缀
"""
import os
import sqlite3
from typing import Optional

from fastapi import APIRouter, HTTPException, Query

# 数据库路径
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "life_track.db")

router = APIRouter(prefix="/movie", tags=["电影管理"])


def get_db():
    """获取数据库连接"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def dict_from_row(row):
    """将 sqlite Row 转换为字典"""
    return dict(row) if row else None


@router.get("/records")
def get_movie_records(
    year: str = Query("", description="观看年份"),
    month: str = Query("", description="观看月份"),
    rating_min: float = Query(None, ge=0, le=10, description="最低评分"),
    rating_max: float = Query(None, ge=0, le=10, description="最高评分"),
    decade: str = Query("", description="出品年代 (如 1990s, 2010s)"),
    vote_count_min: int = Query(None, ge=0, description="最少评分人数"),
    search: str = Query("", description="搜索电影名称"),
    sort_by: str = Query("watched_date", description="排序字段", regex="^(watched_date|vote_average|vote_count|release_date)$"),
    sort_order: str = Query("desc", description="排序方向", regex="^(asc|desc)$"),
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(20, ge=1, le=100, description="每页数量"),
):
    """获取观影记录列表"""
    conn = get_db()
    cursor = conn.cursor()

    # 构建查询条件
    where_clauses = []
    params = []

    if search:
        where_clauses.append("(m.title LIKE ? OR m.original_title LIKE ?)")
        params.append(f"%{search}%")
        params.append(f"%{search}%")

    if year:
        where_clauses.append("strftime('%Y', replace(r.watched_date, '/', '-')) = ?")
        params.append(year)

    if month:
        # strftime('%m') 返回带前导零的字符串（如 '06'），直接用传入的值
        where_clauses.append("strftime('%m', replace(r.watched_date, '/', '-')) = ?")
        params.append(month)

    if rating_min is not None:
        where_clauses.append("(m.vote_average IS NULL OR m.vote_average >= ?)")
        params.append(rating_min)

    if rating_max is not None:
        where_clauses.append("(m.vote_average IS NULL OR m.vote_average <= ?)")
        params.append(rating_max)

    if decade:
        # 解析 decade 如 "1990s" -> 1990 到 1999
        decade_start = decade.replace('s', '')
        if decade_start.isdigit():
            year_start = int(decade_start)
            year_end = year_start + 9
            where_clauses.append("CAST(strftime('%Y', m.release_date) AS INTEGER) BETWEEN ? AND ?")
            params.extend([year_start, year_end])

    if vote_count_min is not None:
        where_clauses.append("(m.vote_count IS NULL OR m.vote_count >= ?)")
        params.append(vote_count_min)

    where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"

    # 需要 JOIN movies_info 的场景：评分过滤、年代过滤、评分人数过滤或搜索
    need_join = bool(decade) or rating_min is not None or rating_max is not None or vote_count_min is not None or bool(search)
    count_sql = f"""
        SELECT COUNT(*) as total
        FROM movie_records r
        {"INNER JOIN movies_info m ON m.tmdb_id = r.tmdb_id" if need_join else ""}
        WHERE {where_sql}
    """
    cursor.execute(count_sql, params)
    total = cursor.fetchone()["total"]

    # 查询数据（按观看日期降序排序）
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
            r.review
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
            END """ + order_dir + """ NULLS LAST,
            r.watched_date DESC
        LIMIT ? OFFSET ?
    """
    cursor.execute(sql, params + [sort_by, sort_by, sort_by, sort_by, sort_by, sort_by, sort_by, sort_by, limit, offset])
    records = [dict_from_row(row) for row in cursor.fetchall()]

    conn.close()

    return {
        "success": True,
        "data": records,
        "pagination": {
            "page": page,
            "limit": limit,
            "total": total,
            "pages": (total + limit - 1) // limit if total > 0 else 0,
        },
    }


@router.get("/years")
def get_years():
    """获取所有观影年份"""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT DISTINCT strftime('%Y', watched_date) as year
        FROM movie_records
        ORDER BY year DESC
    """)
    years = [row["year"] for row in cursor.fetchall()]

    conn.close()

    return {"success": True, "data": years}


@router.get("/stats")
def get_stats():
    """获取观影统计"""
    conn = get_db()
    cursor = conn.cursor()

    # 总数
    cursor.execute("SELECT COUNT(*) as total FROM movie_records")
    total = cursor.fetchone()["total"]

    # 按年统计
    cursor.execute("""
        SELECT strftime('%Y', watched_date) as year, COUNT(*) as count
        FROM movie_records
        GROUP BY year
        ORDER BY year DESC
    """)
    by_year = [{"year": row["year"], "count": row["count"]} for row in cursor.fetchall()]

    conn.close()

    return {
        "success": True,
        "data": {
            "total": total,
            "by_year": by_year,
        },
    }


@router.get("/records/{tmdb_id}")
def get_movie_detail(tmdb_id: int):
    """获取电影详情"""
    conn = get_db()
    cursor = conn.cursor()

    # 查询电影信息
    cursor.execute("SELECT * FROM movies_info WHERE tmdb_id = ?", (tmdb_id,))
    movie = dict_from_row(cursor.fetchone())

    if not movie:
        conn.close()
        raise HTTPException(status_code=404, detail="电影不存在")

    # 查询观影记录
    cursor.execute("""
        SELECT watched_date, rating, review
        FROM movie_records
        WHERE tmdb_id = ?
        ORDER BY watched_date DESC
    """, (tmdb_id,))
    records = [dict_from_row(row) for row in cursor.fetchall()]

    conn.close()

    return {
        "success": True,
        "data": {
            "movie": movie,
            "records": records,
        },
    }
