"""
FastAPI 后端 API - 世界遗产列表展示
"""

import os
import tempfile
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .cache import HeritageCache
from .db.sqlite_db import SQLiteHeritageDB, SQLiteVisitDB
from .db.subabase_db import SubBaseHeritageDB, SubBaseVisitDB
from .manager import HeritageManager, VisitManager
from .models import WorldHeritage
from .schemas import (
    AllSitesResponse,
    BaseResponse,
    CategoriesResponse,
    CountriesResponse,
    HealthResponse,
    SiteResponse,
    SitesResponse,
    StatsResponse,
    VisitCreate,
    VisitedSitesResponse,
    VisitResponse,
    YearsResponse,
)

# ========== 依赖注入容器 ==========


class AppContainer:
    """应用依赖注入容器"""

    def __init__(self):
        self._initialized = False

    def initialize(self):
        """初始化所有依赖"""
        if self._initialized:
            return

        # 选择数据库类型
        db_type = os.getenv("DB_TYPE", "sqlite")

        # 实例化数据库层
        if db_type == "supabase":
            self.heritage_db = SubBaseHeritageDB()
            self.visit_db = SubBaseVisitDB()
        else:
            self.heritage_db = SQLiteHeritageDB()
            self.visit_db = SQLiteVisitDB()

        # 实例化缓存层
        self.cache = HeritageCache()

        # 实例化业务层
        self.heritage_manager = HeritageManager(
            heritage_db=self.heritage_db, visit_db=self.visit_db, cache=self.cache
        )
        self.visit_manager = VisitManager(
            visit_db=self.visit_db, heritage_manager=self.heritage_manager
        )

        # 初始化缓存
        self.heritage_manager.init_cache()

        self._initialized = True


# 全局容器
container = AppContainer()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化
    container.initialize()
    yield
    # 关闭时清理（如需要）


app = FastAPI(
    title="World Heritage API",
    description="世界遗产浏览器后端 API",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def heritage_to_response(heritage: WorldHeritage) -> SiteResponse:
    """将WorldHeritage转换为响应模型"""
    return SiteResponse(
        unique_number=heritage.unique_number,
        name_en=heritage.name_en,
        name_zh=heritage.name_zh or None,
        short_description_en=heritage.short_description_en,
        short_description_zh=heritage.short_description_zh or None,
        country_en=heritage.country_en,
        country_zh=heritage.country_zh,
        category=heritage.category,
        category_name=heritage.category_name,
        date_inscribed=heritage.date_inscribed,
        longitude=heritage.longitude,
        latitude=heritage.latitude,
        area_hectares=heritage.area_hectares,
        criteria_txt=heritage.criteria_txt,
        danger=heritage.danger,
        is_transboundary=heritage.is_transboundary,
        visit_date=heritage.visit_date,
    )


# ========== API Endpoints ==========


@app.get("/api/sites", response_model=SitesResponse)
def get_sites(
    country: str = Query("", description="国家名称"),
    category: str = Query("", description="遗产类别 C/N/M"),
    date_inscribed: str = Query("", description="列入年份"),
    search: str = Query("", description="搜索关键词"),
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(20, ge=1, le=100, description="每页数量"),
    visited: bool = Query(False, description="是否只显示已访问"),
    visit_year: str = Query("", description="到访年份"),
    transboundary: bool = Query(None, description="是否只显示跨国遗产"),
    danger: bool = Query(None, description="是否只显示濒危遗产"),
):
    """获取遗产列表"""
    sites, total, by_category = container.heritage_manager.filter(
        country=country,
        category=category,
        date_inscribed=date_inscribed,
        search=search,
        visited_only=visited,
        visit_year=visit_year,
        transboundary=transboundary,
        danger=danger,
        page=page,
        limit=limit,
    )

    return {
        "success": True,
        "data": [heritage_to_response(s) for s in sites],
        "pagination": {
            "page": page,
            "limit": limit,
            "total": total,
            "pages": (total + limit - 1) // limit,
        },
        "by_category": by_category,
    }


@app.get("/api/sites/all", response_model=AllSitesResponse)
def get_all_sites(
    country: str = Query("", description="国家名称"),
    category: str = Query("", description="遗产类别 C/N/M"),
    date_inscribed: str = Query("", description="列入年份"),
    search: str = Query("", description="搜索关键词"),
    visited: bool = Query(False, description="是否只显示已访问"),
    visit_year: str = Query("", description="到访年份"),
    transboundary: bool = Query(None, description="是否只显示跨国遗产"),
    danger: bool = Query(None, description="是否只显示濒危遗产"),
):
    """获取所有遗产（无分页，用于地图显示）"""
    sites, total, _ = container.heritage_manager.filter(
        country=country,
        category=category,
        date_inscribed=date_inscribed,
        search=search,
        visited_only=visited,
        visit_year=visit_year,
        transboundary=transboundary,
        danger=danger,
        page=1,
        limit=10000,
    )
    return {
        "success": True,
        "data": [heritage_to_response(s) for s in sites],
        "total": total,
    }


@app.get("/api/countries", response_model=CountriesResponse)
def get_countries(visited: bool = Query(False, description="是否只显示已访问的国家")):
    """获取所有国家列表"""
    countries = container.heritage_manager.get_countries(visited_only=visited)
    return {"success": True, "data": countries}


@app.get("/api/categories", response_model=CategoriesResponse)
def get_categories(
    country: str = Query("", description="国家名称"),
    visited: bool = Query(False, description="是否只显示已访问的类别"),
    visit_year: str = Query("", description="到访年份"),
    date_inscribed: str = Query("", description="列入年份"),
    transboundary: bool = Query(None, description="是否只显示跨国遗产"),
    danger: bool = Query(None, description="是否只显示濒危遗产"),
):
    """获取所有遗产类别"""
    categories = container.heritage_manager.get_categories(
        country=country,
        visited_only=visited,
        visit_year=visit_year,
        date_inscribed=date_inscribed,
        transboundary=transboundary,
        danger=danger,
    )
    return {"success": True, "data": categories}


@app.get("/api/years", response_model=YearsResponse)
def get_years(
    country: str = Query("", description="国家名称"),
    category: str = Query("", description="遗产类别"),
    visited: bool = Query(False, description="是否只显示已访问的年份"),
    visit_year: str = Query("", description="到访年份"),
    transboundary: bool = Query(None, description="是否只显示跨国遗产"),
    danger: bool = Query(None, description="是否只显示濒危遗产"),
):
    """获取所有列入年份"""
    years = container.heritage_manager.get_years(
        country=country,
        category=category,
        visited_only=visited,
        visit_year=visit_year,
        transboundary=transboundary,
        danger=danger,
    )
    return {"success": True, "data": years}


@app.get("/api/visit-years", response_model=YearsResponse)
def get_visit_years(
    country: str = Query("", description="国家名称"),
    category: str = Query("", description="遗产类别"),
    date_inscribed: str = Query("", description="列入年份"),
    transboundary: bool = Query(None, description="是否只显示跨国遗产"),
    danger: bool = Query(None, description="是否只显示濒危遗产"),
):
    """获取所有到访年份"""
    years = container.heritage_manager.get_visit_years(
        country=country,
        category=category,
        date_inscribed=date_inscribed,
        transboundary=transboundary,
        danger=danger,
    )
    return {"success": True, "data": years}


@app.get("/api/sites/{unique_number}/visit", response_model=VisitResponse)
def get_visit(unique_number: int):
    """获取单个遗产的访问记录"""
    visit = container.visit_manager.get_visit(unique_number)
    if not visit:
        raise HTTPException(status_code=404, detail="Site not found")
    return {
        "success": True,
        "unique_number": visit.unique_number,
        "visit_date": visit.visit_date,
        "heritage": heritage_to_response(visit.heritage) if visit.heritage else None,
    }


@app.post("/api/sites/{unique_number}/visit", response_model=VisitResponse)
def add_visit(unique_number: int, visit: VisitCreate):
    """添加或更新访问记录"""
    success, result = container.visit_manager.add_visit(unique_number, visit.visit_date)
    if not success:
        raise HTTPException(status_code=404, detail="Site not found")
    return {
        "success": True,
        "unique_number": result.unique_number,
        "visit_date": result.visit_date,
        "heritage": heritage_to_response(result.heritage) if result.heritage else None,
    }


@app.delete("/api/sites/{unique_number}/visit", response_model=VisitResponse)
def remove_visit(unique_number: int):
    """删除访问记录"""
    if not container.visit_manager.remove_visit(unique_number):
        raise HTTPException(status_code=404, detail="Visit record not found")
    return {
        "success": True,
        "unique_number": unique_number,
        "visit_date": None,
        "heritage": None,
    }


@app.get("/api/visited", response_model=VisitedSitesResponse)
def get_visited_sites(
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(20, ge=1, le=100, description="每页数量"),
):
    """获取已到访的遗产列表"""
    sites, total = container.heritage_manager.get_visited_sites(page=page, limit=limit)
    return {
        "success": True,
        "data": [heritage_to_response(s) for s in sites],
        "pagination": {
            "page": page,
            "limit": limit,
            "total": total,
            "pages": (total + limit - 1) // limit,
        },
    }


@app.get("/api/stats", response_model=StatsResponse)
def get_stats():
    """获取统计信息"""
    stats = container.heritage_manager.get_stats()
    return {"success": True, "data": stats}


@app.get("/api/health", response_model=HealthResponse)
def health():
    """健康检查"""
    return {"status": "ok"}


# ========== 管理端API ==========


@app.post("/api/admin/cache/clear")
def clear_cache():
    """清除缓存"""
    container.cache.clear()
    container.heritage_manager.init_cache()
    return {"success": True, "message": "Cache cleared"}


@app.post("/api/admin/data/refresh")
def refresh_data():
    """刷新数据"""
    container.heritage_manager.refresh_cache()
    return {"success": True, "message": "Data refreshed"}


@app.post("/api/admin/import/analyze")
async def analyze_import(file: UploadFile = File(...)):
    """分析上传的 Excel 文件，返回差异摘要"""
    from .utils import parse_heritage_excel

    with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        result = parse_heritage_excel(tmp_path)

        if not result.is_valid:
            return JSONResponse(
                status_code=400,
                content={
                    "success": False,
                    "error": f"缺少必要列: {result.missing_columns}",
                },
            )

        # 与缓存数据对比
        current_sites = {
            s.unique_number: s for s in container.heritage_manager.get_all()
        }
        excel_sites = {h.unique_number: h for h in result.valid_heritages}

        to_add = [h for num, h in excel_sites.items() if num not in current_sites]
        to_update = [h for num, h in excel_sites.items() if num in current_sites]
        to_delete = [s for num, s in current_sites.items() if num not in excel_sites]

        return {
            "success": True,
            "data": {
                "is_valid": True,
                "total_rows": result.total_rows,
                "summary": {
                    "to_add": len(to_add),
                    "to_update": len(to_update),
                    "to_delete": len(to_delete),
                },
                "additions": [h.to_dict() for h in to_add[:10]],
                "updates": [
                    {
                        "unique_number": h.unique_number,
                        "name_zh": h.name_zh,
                        "name_en": h.name_en,
                    }
                    for h in to_update[:10]
                ],
                "deletions": [
                    {
                        "unique_number": s.unique_number,
                        "name_zh": s.name_zh,
                        "name_en": s.name_en,
                    }
                    for s in to_delete[:10]
                ],
            },
        }
    finally:
        os.unlink(tmp_path)


@app.post("/api/admin/import/confirm")
async def confirm_import(
    file: UploadFile = File(...),
    changes: str = Query(..., description="JSON 字符串格式的变更信息"),
):
    """确认执行导入"""
    import json

    from .utils import parse_heritage_excel

    changes_dict = json.loads(changes)
    add_numbers = set(changes_dict.get("add_unique_numbers", []))
    update_numbers = set(changes_dict.get("update_unique_numbers", []))
    delete_numbers = set(changes_dict.get("delete_unique_numbers", []))

    with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        parse_result = parse_heritage_excel(tmp_path)

        stats = {"added": 0, "updated": 0, "deleted": 0}

        # 处理新增
        for heritage in parse_result.valid_heritages:
            if heritage.unique_number in add_numbers:
                container.heritage_manager.add(heritage)
                stats["added"] += 1

        # 处理更新
        for heritage in parse_result.valid_heritages:
            if heritage.unique_number in update_numbers:
                container.heritage_manager.update(heritage)
                stats["updated"] += 1

        # 处理删除
        for num in delete_numbers:
            if container.heritage_manager.delete(num):
                stats["deleted"] += 1

        return {
            "success": True,
            "data": {
                "added": stats["added"],
                "updated": stats["updated"],
                "deleted": stats["deleted"],
                "message": f'成功新增 {stats["added"]} 条，更新 {stats["updated"]} 条，删除 {stats["deleted"]} 条遗产记录',
            },
        }
    except Exception as e:
        return JSONResponse(
            status_code=500, content={"success": False, "error": str(e)}
        )
    finally:
        os.unlink(tmp_path)


# ========== 异常处理 ==========


@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404, content={"success": False, "error": "Not found"}
    )


@app.exception_handler(500)
async def server_error_handler(request, exc):
    return JSONResponse(
        status_code=500, content={"success": False, "error": "Server error"}
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=5001)
