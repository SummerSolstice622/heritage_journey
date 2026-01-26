"""
遗产相关 API 路由
所有路由以 /heritage 为前缀
"""
import os
import tempfile
from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, JSONResponse

from ..heritage.container import container
from ..heritage.exceptions import (HeritageException)
from ..heritage.excel_utils import (compare_heritage, export_heritage_to_xlsx,
                                    parse_heritage_excel)
from ..heritage.models import WorldHeritage
from ..heritage.schemas import (AllSitesResponse, CacheClearResponse,
                                CategoriesResponse, CountriesResponse,
                                DataRefreshResponse, SiteResponse, SitesResponse, StatsResponse,
                                VisitCreate, VisitDeleteResponse,
                                VisitResponse, YearsResponse)

router = APIRouter(prefix="/heritage", tags=["遗产管理"])


def heritage_to_response(heritage: WorldHeritage, visit_date: Optional[str] = None) -> SiteResponse:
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
        visit_date=visit_date,
    )


@router.get("/sites", response_model=SitesResponse)
def get_sites(
    country: str = Query("", description="国家名称"),
    category: str = Query("", description="遗产类别 C/N/M"),
    date_inscribed: str = Query("", description="列入年份"),
    search: str = Query("", description="搜索关键词"),
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(20, ge=1, le=100, description="每页数量"),
    visited: bool = Query(False, description="是否只显示已访问"),
    visit_year: str = Query("", description="到访年份"),
    transboundary: Optional[bool] = Query(None, description="是否只显示跨国遗产"),
    danger: Optional[bool] = Query(None, description="是否只显示濒危遗产"),
):  
    """获取遗产列表"""
    try:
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

        # 批量获取访问日期
        visit_cache = container.visit_cache.get_all()

        return {
            "success": True,
            "data": [heritage_to_response(s, visit_cache.get(s.unique_number)) for s in sites],
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total,
                "pages": (total + limit - 1) // limit,
            },
            "by_category": by_category,
        }
    except HeritageException as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


@router.get("/sites/all", response_model=AllSitesResponse)
def get_all_sites(
    country: str = Query("", description="国家名称"),
    category: str = Query("", description="遗产类别 C/N/M"),
    date_inscribed: str = Query("", description="列入年份"),
    search: str = Query("", description="搜索关键词"),
    visited: bool = Query(False, description="是否只显示已访问"),
    visit_year: str = Query("", description="到访年份"),
    transboundary: Optional[bool] = Query(None, description="是否只显示跨国遗产"),
    danger: Optional[bool] = Query(None, description="是否只显示濒危遗产"),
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
    # 批量获取访问日期
    visit_cache = container.visit_cache.get_all()
    return {
        "success": True,
        "data": [heritage_to_response(s, visit_cache.get(s.unique_number)) for s in sites],
        "total": total,
    }


@router.get("/countries", response_model=CountriesResponse)
def get_countries(
    category: str = Query("", description="遗产类别"),
    date_inscribed: str = Query("", description="列入年份"),
    search: str = Query("", description="搜索关键词"),
    visited: bool = Query(False, description="是否只显示已访问的国家"),
    visit_year: str = Query("", description="到访年份"),
    transboundary: Optional[bool] = Query(None, description="是否只显示跨国遗产"),
    danger: Optional[bool] = Query(None, description="是否只显示濒危遗产"),
):
    """获取所有国家列表（下拉框联动）"""
    countries = container.heritage_manager.get_countries(
        category=category,
        date_inscribed=date_inscribed,
        search=search,
        visited_only=visited,
        visit_year=visit_year,
        transboundary=transboundary,
        danger=danger,
    )
    return {"success": True, "data": countries}


@router.get("/categories", response_model=CategoriesResponse)
def get_categories(
    country: str = Query("", description="国家名称"),
    date_inscribed: str = Query("", description="列入年份"),
    search: str = Query("", description="搜索关键词"),
    visited: bool = Query(False, description="是否只显示已访问的类别"),
    visit_year: str = Query("", description="到访年份"),
    transboundary: Optional[bool] = Query(None, description="是否只显示跨国遗产"),
    danger: Optional[bool] = Query(None, description="是否只显示濒危遗产"),
):
    """获取所有遗产类别（下拉框联动）"""
    categories = container.heritage_manager.get_categories(
        country=country,
        date_inscribed=date_inscribed,
        search=search,
        visited_only=visited,
        visit_year=visit_year,
        transboundary=transboundary,
        danger=danger,
    )
    return {"success": True, "data": categories}


@router.get("/years", response_model=YearsResponse)
def get_years(
    country: str = Query("", description="国家名称"),
    category: str = Query("", description="遗产类别"),
    date_inscribed: str = Query("", description="列入年份"),
    search: str = Query("", description="搜索关键词"),
    visited: bool = Query(False, description="是否只显示已访问的年份"),
    visit_year: str = Query("", description="到访年份"),
    transboundary: Optional[bool] = Query(None, description="是否只显示跨国遗产"),
    danger: Optional[bool] = Query(None, description="是否只显示濒危遗产"),
):
    """获取所有列入年份（下拉框联动）"""
    years = container.heritage_manager.get_years(
        country=country,
        category=category,
        date_inscribed=date_inscribed,
        search=search,
        visited_only=visited,
        visit_year=visit_year,
        transboundary=transboundary,
        danger=danger,
    )
    return {"success": True, "data": years}


@router.get("/visit-years", response_model=YearsResponse)
def get_visit_years(
    country: str = Query("", description="国家名称"),
    category: str = Query("", description="遗产类别"),
    date_inscribed: str = Query("", description="列入年份"),
    search: str = Query("", description="搜索关键词"),
    transboundary: Optional[bool] = Query(None, description="是否只显示跨国遗产"),
    danger: Optional[bool] = Query(None, description="是否只显示濒危遗产"),
):
    """获取所有到访年份（下拉框联动）"""
    years = container.heritage_manager.get_visit_years(
        country=country,
        category=category,
        date_inscribed=date_inscribed,
        search=search,
        transboundary=transboundary,
        danger=danger,
    )
    return {"success": True, "data": years}


@router.post("/sites/{unique_number}/visit", response_model=VisitResponse)
def add_visit(unique_number: int, visit: VisitCreate):
    """添加或更新访问记录"""
    try:
        success = container.heritage_manager.add_visit(unique_number, visit.visit_date)
        if not success:
            raise HTTPException(status_code=404, detail="遗产不存在")
        return VisitResponse(
            success=True,
            unique_number=unique_number,
            visit_date=visit.visit_date
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"添加访问记录失败: {str(e)}")


@router.delete("/sites/{unique_number}/visit", response_model=VisitDeleteResponse)
def remove_visit(unique_number: int):
    """删除访问记录"""
    try:
        if not container.heritage_manager.remove_visit(unique_number):
            raise HTTPException(status_code=404, detail="访问记录不存在")
        return VisitDeleteResponse(
            success=True,
            unique_number=unique_number,
            visit_date=None,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除访问记录失败: {str(e)}")


@router.get("/stats", response_model=StatsResponse)
def get_stats():
    """获取统计信息"""
    stats = container.heritage_manager.get_stats()
    return {"success": True, "data": stats}


@router.get("/country-stats")
def get_country_stats():
    """获取按国家统计的遗产数据"""
    stats = container.heritage_manager.get_country_stats()
    return {"success": True, "data": stats}


@router.get("/visit-stats-by-year")
def get_visit_stats_by_year():
    """获取按年份统计的到访数据"""
    stats = container.heritage_manager.get_visit_stats_by_year()
    return {"success": True, "data": stats}


@router.get("/country-stats/export")
def export_country_stats():
    """导出国家统计数据到 Excel 文件"""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    
    stats = container.heritage_manager.get_country_stats()
    
    # 创建工作簿
    wb = Workbook()
    ws = wb.active
    ws.title = "国家统计"
    
    # 表头
    headers = ['国家/地区', '总数', '文化遗产', '自然遗产', '混合遗产', '濒危遗产', '跨国遗产', '已到访', '到访率(%)']
    
    # 样式
    header_font = Font(bold=True, color='FFFFFF', size=11)
    header_fill = PatternFill(start_color='4F81BD', end_color='4F81BD', fill_type='solid')
    header_alignment = Alignment(horizontal='center', vertical='center')
    thin_border = Border(
        left=Side(style='thin', color='CCCCCC'),
        right=Side(style='thin', color='CCCCCC'),
        top=Side(style='thin', color='CCCCCC'),
        bottom=Side(style='thin', color='CCCCCC')
    )
    
    # 写入表头
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border
    
    # 写入数据
    for row_idx, stat in enumerate(stats, 2):
        ws.cell(row=row_idx, column=1, value=stat.get('country', '')).border = thin_border
        ws.cell(row=row_idx, column=2, value=stat.get('total', 0)).border = thin_border
        ws.cell(row=row_idx, column=3, value=stat.get('cultural', 0)).border = thin_border
        ws.cell(row=row_idx, column=4, value=stat.get('natural', 0)).border = thin_border
        ws.cell(row=row_idx, column=5, value=stat.get('mixed', 0)).border = thin_border
        ws.cell(row=row_idx, column=6, value=stat.get('danger', 0)).border = thin_border
        ws.cell(row=row_idx, column=7, value=stat.get('transboundary', 0)).border = thin_border
        ws.cell(row=row_idx, column=8, value=stat.get('visited', 0)).border = thin_border
        ws.cell(row=row_idx, column=9, value=stat.get('visited_percent', 0)).border = thin_border
    
    # 设置列宽
    column_widths = [20, 8, 10, 10, 10, 10, 10, 10, 12]
    for col_idx, width in enumerate(column_widths, 1):
        ws.column_dimensions[get_column_letter(col_idx)].width = width
    
    # 冻结首行
    ws.freeze_panes = 'A2'
    
    # 保存到临时文件
    with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
        tmp_path = tmp.name
    
    wb.save(tmp_path)
    wb.close()
    
    return FileResponse(
        tmp_path,
        filename="world_heritage_country_stats.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


# ========== 管理端API ==========


@router.post("/admin/cache/clear", response_model=CacheClearResponse)
def clear_cache():
    """清除缓存"""
    try:
        container.cache.clear()
        container.heritage_manager.init_cache()
        return CacheClearResponse(success=True, message="缓存已清除")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"清除缓存失败: {str(e)}")


@router.post("/admin/data/refresh", response_model=DataRefreshResponse)
def refresh_data():
    """刷新数据"""
    try:
        container.heritage_manager.refresh_cache()
        return DataRefreshResponse(success=True, message="数据已刷新")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"刷新数据失败: {str(e)}")


@router.post("/admin/import/analyze")
async def analyze_import(file: UploadFile = File(...)):
    """分析上传的 Excel 文件，返回差异摘要"""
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

        # 与缓存数据对比，精确判断新增、更新、删除
        current_sites = {
            s.unique_number: s for s in container.heritage_manager.get_all()
        }
        excel_sites = {h.unique_number: h for h in result.valid_heritages}

        to_add = []
        to_update = []
        to_delete = []

        # 判断新增和更新（需要比较字段是否有实际变化）
        for num, h in excel_sites.items():
            if num not in current_sites:
                to_add.append(h)
            else:
                # 只有当字段有实际变化时才视为更新
                if compare_heritage(current_sites[num], h)['changed_fields']:
                    to_update.append(h)

        # 判断删除（数据库中有但Excel中没有的）
        for num, s in current_sites.items():
            if num not in excel_sites:
                to_delete.append(s)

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
                "additions": [h.to_dict() for h in to_add],
                "updates": [
                    {
                        "unique_number": h.unique_number,
                        "name_zh": h.name_zh,
                        "name_en": h.name_en,
                    }
                    for h in to_update
                ],
                "deletions": [
                    {
                        "unique_number": s.unique_number,
                        "name_zh": s.name_zh,
                        "name_en": s.name_en,
                    }
                    for s in to_delete
                ],
            },
        }
    finally:
        os.unlink(tmp_path)


@router.post("/admin/import/confirm")
async def confirm_import(
    file: UploadFile = File(...),
    changes: str = Form(..., description="JSON 字符串格式的变更信息"),
):
    """确认执行导入"""
    import json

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


@router.get("/export")
def export_sites(
    country: str = Query("", description="国家名称"),
    category: str = Query("", description="遗产类别 C/N/M"),
    date_inscribed: str = Query("", description="列入年份"),
    search: str = Query("", description="搜索关键词"),
    visited: bool = Query(False, description="是否只显示已访问"),
    visit_year: str = Query("", description="到访年份"),
    transboundary: Optional[bool] = Query(None, description="是否只显示跨国遗产"),
    danger: Optional[bool] = Query(None, description="是否只显示濒危遗产"),
):
    """导出过滤后的遗产列表到 Excel 文件"""
    sites, _, _ = container.heritage_manager.filter(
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

    # 批量获取访问日期
    visit_cache = container.visit_cache.get_all()

    # 生成临时文件
    with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
        tmp_path = tmp.name

    try:
        export_heritage_to_xlsx(sites, visit_cache, tmp_path)
        return FileResponse(
            tmp_path,
            filename="world_heritage_sites.xlsx",
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    except Exception as e:
        os.unlink(tmp_path)
        raise HTTPException(status_code=500, detail=f"导出失败: {str(e)}")
