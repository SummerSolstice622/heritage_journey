"""
FastAPI 后端 API - 世界遗产列表展示
"""
from fastapi import FastAPI, HTTPException, Query, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Optional, List, Dict, Any
import tempfile
import os

from backend.db_handler import DBHandler
from backend.import_handler import ImportHandler
from backend.models import (
    VisitCreate,
    SiteResponse,
    SitesResponse,
    CountriesResponse,
    CategoriesResponse,
    YearsResponse,
    VisitResponse,
    StatsResponse,
    HealthResponse,
    VisitedSitesResponse,
)

app = FastAPI(
    title="World Heritage API",
    description="世界遗产浏览器后端 API",
    version="1.0.0"
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 数据库处理器
db = DBHandler()


# ==================== API Endpoints ====================

@app.get("/api/sites", response_model=SitesResponse)
def get_sites(
    country: str = Query('', description='国家名称'),
    category: str = Query('', description='遗产类别 C/N/M'),
    date_inscribed: str = Query('', description='列入年份'),
    search: str = Query('', description='搜索关键词'),
    page: int = Query(1, ge=1, description='页码'),
    limit: int = Query(20, ge=1, le=100, description='每页数量'),
    visited: bool = Query(False, description='是否只显示已访问'),
    visit_year: str = Query('', description='到访年份'),
    transboundary: bool = Query(None, description='是否只显示跨国遗产'),
    danger: bool = Query(None, description='是否只显示濒危遗产')
):
    """获取遗产列表"""
    sites, total, by_category = db.get_heritage_sites(
        country=country,
        category=category,
        date_inscribed=date_inscribed,
        search=search,
        visited_only=visited,
        visit_year=visit_year,
        transboundary=transboundary,
        danger=danger,
        page=page,
        limit=limit
    )

    return {
        'success': True,
        'data': sites,
        'pagination': {
            'page': page,
            'limit': limit,
            'total': total,
            'pages': (total + limit - 1) // limit
        },
        'by_category': by_category
    }


@app.get("/api/sites/all")
def get_all_sites(
    country: str = Query('', description='国家名称'),
    category: str = Query('', description='遗产类别 C/N/M'),
    date_inscribed: str = Query('', description='列入年份'),
    search: str = Query('', description='搜索关键词'),
    visited: bool = Query(False, description='是否只显示已访问'),
    visit_year: str = Query('', description='到访年份'),
    transboundary: bool = Query(None, description='是否只显示跨国遗产'),
    danger: bool = Query(None, description='是否只显示濒危遗产')
):
    """获取所有遗产（无分页，用于地图显示）"""
    sites, total, by_category = db.get_heritage_sites(
        country=country,
        category=category,
        date_inscribed=date_inscribed,
        search=search,
        visited_only=visited,
        visit_year=visit_year,
        transboundary=transboundary,
        danger=danger,
        page=1,
        limit=1000  # 获取全部数据用于地图
    )
    return {
        'success': True,
        'data': sites,
        'total': total
    }


@app.get("/api/countries", response_model=CountriesResponse)
def get_countries(
    visited: bool = Query(False, description='是否只显示已访问的国家'),
    visit_year: str = Query('', description='到访年份'),
    date_inscribed: str = Query('', description='列入年份'),
    transboundary: bool = Query(None, description='是否只显示跨国遗产'),
    danger: bool = Query(None, description='是否只显示濒危遗产')
):
    """获取所有国家列表"""
    countries = db.get_all_countries(
        visited_only=visited,
        visit_year=visit_year,
        date_inscribed=date_inscribed,
        transboundary=transboundary,
        danger=danger
    )
    return {'success': True, 'data': countries}


@app.get("/api/categories", response_model=CategoriesResponse)
def get_categories(
    country: str = Query('', description='国家名称'),
    visited: bool = Query(False, description='是否只显示已访问的类别'),
    visit_year: str = Query('', description='到访年份'),
    date_inscribed: str = Query('', description='列入年份'),
    transboundary: bool = Query(None, description='是否只显示跨国遗产'),
    danger: bool = Query(None, description='是否只显示濒危遗产')
):
    """获取所有遗产类别"""
    categories = db.get_categories(
        country=country,
        visited_only=visited,
        visit_year=visit_year,
        date_inscribed=date_inscribed,
        transboundary=transboundary,
        danger=danger
    )
    return {'success': True, 'data': categories}


@app.get("/api/years", response_model=YearsResponse)
def get_years(
    country: str = Query('', description='国家名称'),
    category: str = Query('', description='遗产类别'),
    visited: bool = Query(False, description='是否只显示已访问的年份'),
    visit_year: str = Query('', description='到访年份'),
    transboundary: bool = Query(None, description='是否只显示跨国遗产'),
    danger: bool = Query(None, description='是否只显示濒危遗产')
):
    """获取所有列入年份"""
    years = db.get_years(
        country=country,
        category=category,
        visited_only=visited,
        visit_year=visit_year,
        transboundary=transboundary,
        danger=danger
    )
    return {'success': True, 'data': years}


@app.get("/api/visit-years", response_model=YearsResponse)
def get_visit_years(
    country: str = Query('', description='国家名称'),
    category: str = Query('', description='遗产类别'),
    date_inscribed: str = Query('', description='列入年份'),
    transboundary: bool = Query(None, description='是否只显示跨国遗产'),
    danger: bool = Query(None, description='是否只显示濒危遗产')
):
    """获取所有到访年份"""
    years = db.get_visit_years(
        country=country,
        category=category,
        date_inscribed=date_inscribed,
        transboundary=transboundary,
        danger=danger
    )
    return {'success': True, 'data': years}


@app.get("/api/sites/{unique_number}/visit", response_model=VisitResponse)
def get_visit(unique_number: int):
    """获取单个遗产的访问记录"""
    site = db.get_site_by_id(unique_number)
    if not site:
        raise HTTPException(status_code=404, detail='Site not found')
    return {'success': True, 'data': site}


@app.post("/api/sites/{unique_number}/visit", response_model=VisitResponse)
def add_visit(unique_number: int, visit: VisitCreate):
    """添加或更新访问记录"""
    site = db.add_visit(unique_number, visit.visit_date)
    if site is None:
        raise HTTPException(status_code=404, detail='Site not found')
    return {'success': True, 'data': site}


@app.delete("/api/sites/{unique_number}/visit", response_model=VisitResponse)
def remove_visit(unique_number: int):
    """删除访问记录"""
    if not db.remove_visit(unique_number):
        raise HTTPException(status_code=404, detail='Visit record not found')
    return {'success': True, 'data': {}}


@app.get("/api/visited", response_model=VisitedSitesResponse)
def get_visited_sites(
    page: int = Query(1, ge=1, description='页码'),
    limit: int = Query(20, ge=1, le=100, description='每页数量')
):
    """获取已到访的遗产列表"""
    sites, total = db.get_visited_sites(page=page, limit=limit)
    return {
        'success': True,
        'data': sites,
        'pagination': {
            'page': page,
            'limit': limit,
            'total': total,
            'pages': (total + limit - 1) // limit
        }
    }


@app.get("/api/stats", response_model=StatsResponse)
def get_stats():
    """获取统计信息"""
    stats = db.get_stats()
    return {'success': True, 'data': stats}


@app.get("/api/health", response_model=HealthResponse)
def health():
    """健康检查"""
    return {'status': 'ok'}


# ==================== 导入管理 API ====================

@app.post("/api/admin/import/analyze")
async def analyze_import(file: UploadFile = File(...)):
    """分析上传的 Excel 文件，返回差异摘要"""
    # 保存临时文件
    with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        handler = ImportHandler()
        result = handler.validate_and_analyze(tmp_path)

        if not result.is_valid:
            return JSONResponse(
                status_code=400,
                content={'success': False, 'error': f'缺少必要列: {result.missing_columns}'}
            )

        return {
            'success': True,
            'data': {
                'is_valid': True,
                'total_rows': result.total_rows,
                'summary': {
                    'to_add': len(result.to_add),
                    'to_update': len(result.to_update),
                    'to_delete': len(result.to_delete)
                },
                'additions': result.to_add[:10],
                'updates': result.to_update[:10],
                'deletions': result.to_delete[:10]
            }
        }
    finally:
        os.unlink(tmp_path)


@app.post("/api/admin/import/confirm")
async def confirm_import(
    file: UploadFile = File(...),
    changes: str = Query(..., description='JSON 字符串格式的变更信息')
):
    """确认执行导入"""
    import json
    changes_dict = json.loads(changes)
    add_numbers = changes_dict.get('add_unique_numbers', [])
    update_numbers = changes_dict.get('update_unique_numbers', [])
    delete_numbers = changes_dict.get('delete_unique_numbers', [])

    # 保存临时文件
    with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        handler = ImportHandler()
        stats = handler.execute_import(add_numbers, update_numbers, delete_numbers, tmp_path)

        return {
            'success': True,
            'data': {
                'added': stats['added'],
                'updated': stats['updated'],
                'deleted': stats['deleted'],
                'message': f'成功新增 {stats["added"]} 条，更新 {stats["updated"]} 条，删除 {stats["deleted"]} 条遗产记录'
            }
        }
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={'success': False, 'error': str(e)}
        )
    finally:
        os.unlink(tmp_path)


# ==================== 异常处理 ====================

@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={'success': False, 'error': 'Not found'}
    )


@app.exception_handler(500)
async def server_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={'success': False, 'error': 'Server error'}
    )


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='127.0.0.1', port=5001)
