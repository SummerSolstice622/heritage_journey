"""
电影相关 API 路由
所有路由以 /movie 为前缀
"""

from fastapi import APIRouter, HTTPException, Query

from ..movie.db import get_movie_db

router = APIRouter(prefix="/movie", tags=["电影管理"])

# 获取数据库实例
_db = None


def get_db():
    """获取数据库实例（懒加载）"""
    global _db
    if _db is None:
        _db = get_movie_db()
    return _db


@router.get("/records")
def get_movie_records(
    year: str = Query("", description="观看年份"),
    month: str = Query("", description="观看月份"),
    rating_min: float = Query(None, ge=0, le=10, description="最低评分"),
    rating_max: float = Query(None, ge=0, le=10, description="最高评分"),
    decade: str = Query("", description="出品年代 (如 1990s, 2010s)"),
    vote_count_min: int = Query(None, ge=0, description="最少评分人数"),
    search: str = Query("", description="搜索电影名称"),
    sort_by: str = Query(
        "watched_date",
        description="排序字段",
        pattern="^(watched_date|vote_average|vote_count|release_date)$",
    ),
    sort_order: str = Query("desc", description="排序方向", pattern="^(asc|desc)$"),
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(20, ge=1, le=100, description="每页数量"),
):
    """获取观影记录列表"""
    db = get_db()
    records, total = db.get_records(
        year=year,
        month=month,
        rating_min=rating_min,
        rating_max=rating_max,
        decade=decade,
        vote_count_min=vote_count_min,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
        page=page,
        limit=limit,
    )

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
def get_years(
    month: str = Query("", description="观看月份"),
    decade: str = Query("", description="出品年代"),
    rating_min: float = Query(None, ge=0, le=10, description="最低评分"),
    rating_max: float = Query(None, ge=0, le=10, description="最高评分"),
    vote_count_min: int = Query(None, ge=0, description="最少评分人数"),
    search: str = Query("", description="搜索电影名称"),
):
    """获取所有观影年份（联动筛选）"""
    db = get_db()
    years = db.get_years(
        month=month,
        decade=decade,
        rating_min=rating_min,
        rating_max=rating_max,
        vote_count_min=vote_count_min,
        search=search,
    )
    return {"success": True, "data": years}


@router.get("/months")
def get_months(
    year: str = Query("", description="观看年份"),
    decade: str = Query("", description="出品年代"),
    rating_min: float = Query(None, ge=0, le=10, description="最低评分"),
    rating_max: float = Query(None, ge=0, le=10, description="最高评分"),
    vote_count_min: int = Query(None, ge=0, description="最少评分人数"),
    search: str = Query("", description="搜索电影名称"),
):
    """获取所有观影月份（联动筛选）"""
    db = get_db()
    months = db.get_months(
        year=year,
        decade=decade,
        rating_min=rating_min,
        rating_max=rating_max,
        vote_count_min=vote_count_min,
        search=search,
    )
    return {"success": True, "data": months}


@router.get("/decades")
def get_decades(
    year: str = Query("", description="观看年份"),
    month: str = Query("", description="观看月份"),
    rating_min: float = Query(None, ge=0, le=10, description="最低评分"),
    rating_max: float = Query(None, ge=0, le=10, description="最高评分"),
    vote_count_min: int = Query(None, ge=0, description="最少评分人数"),
    search: str = Query("", description="搜索电影名称"),
):
    """获取所有出品年代（联动筛选）"""
    db = get_db()
    decades = db.get_decades(
        year=year,
        month=month,
        rating_min=rating_min,
        rating_max=rating_max,
        vote_count_min=vote_count_min,
        search=search,
    )
    return {"success": True, "data": decades}


@router.get("/stats")
def get_stats():
    """获取观影统计"""
    db = get_db()
    stats = db.get_stats()
    return {
        "success": True,
        "data": stats,
    }


@router.get("/records/{tmdb_id}")
def get_movie_detail(tmdb_id: int):
    """获取电影详情"""
    db = get_db()
    result = db.get_movie_detail(tmdb_id)

    if not result:
        raise HTTPException(status_code=404, detail="电影不存在")

    return {
        "success": True,
        "data": result,
    }
