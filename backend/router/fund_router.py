"""
基金相关 API 路由
所有路由以 /fund 为前缀
"""
import os
import tempfile
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

from backend.fund.excel_utils import export_funds_to_excel
from backend.fund.manager import get_manager

router = APIRouter(prefix="/fund", tags=["基金管理"])


@router.get("/health")
def health():
    """健康检查"""
    return {"status": "ok"}


@router.get("/funds")
async def get_funds(
    index_codes: str = Query("", description="指数代码列表，逗号分隔"),
    fund_types: str = Query("", description="基金类型列表，逗号分隔"),
    categories: str = Query("", description="基金类别列表，逗号分隔"),
    currencies: str = Query("", description="份额货币列表，逗号分隔"),
    search: str = Query("", description="搜索关键词"),
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(20, ge=1, le=100, description="每页数量"),
    sort_by: str = Query("name", description="排序字段"),
    sort_order: str = Query("asc", description="排序方向 asc/desc"),
):
    """获取基金列表"""
    manager = await get_manager()

    # 解析逗号分隔的列表
    index_codes_list = [x.strip() for x in index_codes.split(",") if x.strip()] if index_codes else None
    fund_types_list = [x.strip() for x in fund_types.split(",") if x.strip()] if fund_types else None
    categories_list = [x.strip() for x in categories.split(",") if x.strip()] if categories else None
    currencies_list = [x.strip() for x in currencies.split(",") if x.strip()] if currencies else None

    result = await manager.get_funds(
        index_codes=index_codes_list,
        fund_types=fund_types_list,
        categories=categories_list,
        currencies=currencies_list,
        search=search,
        page=page,
        limit=limit,
        sort_by=sort_by,
        sort_order=sort_order,
    )

    return {
        "success": True,
        "data": result["funds"],
        "pagination": result["pagination"],
        "stats": result["stats"],
    }


@router.get("/nav/{fund_code}")
async def get_fund_nav(fund_code: str):
    """获取基金净值和收益"""
    manager = await get_manager()
    result = await manager.get_fund_nav(fund_code)

    if not result.get("success"):
        raise HTTPException(status_code=404, detail=result.get("error", "Fund not found"))

    return {
        "success": True,
        "code": fund_code,
        "name": result.get("name", ""),
        "returns": result.get("returns", {}),
        "last_nav": result.get("last_nav"),
        "last_nav_date": result.get("last_nav_date"),
    }


@router.get("/returns/{fund_code}")
async def get_fund_returns(fund_code: str):
    """获取基金收益率 - 复用 nav 接口"""
    return await get_fund_nav(fund_code)


@router.get("/filter-options")
async def get_filter_options():
    """获取筛选选项"""
    manager = await get_manager()
    options = await manager.get_filter_options()

    return {
        "success": True,
        "indices": options["indices"],
        "fund_types": options["fund_types"],
        "categories": options["categories"],
        "currencies": options["currencies"],
    }


@router.get("/export")
async def export_funds(
    index_codes: str = Query("", description="指数代码列表，逗号分隔"),
    fund_types: str = Query("", description="基金类型列表，逗号分隔"),
    categories: str = Query("", description="基金类别列表，逗号分隔"),
    search: str = Query("", description="搜索关键词"),
    sort_by: str = Query("name", description="排序字段"),
    sort_order: str = Query("asc", description="排序方向"),
):
    """导出基金列表到 Excel"""
    manager = await get_manager()

    # 解析逗号分隔的列表
    index_codes_list = [x.strip() for x in index_codes.split(",") if x.strip()] if index_codes else None
    fund_types_list = [x.strip() for x in fund_types.split(",") if x.strip()] if fund_types else None
    categories_list = [x.strip() for x in categories.split(",") if x.strip()] if categories else None

    result = await manager.get_funds(
        index_codes=index_codes_list,
        fund_types=fund_types_list,
        categories=categories_list,
        search=search,
        page=1,
        limit=10000,
        sort_by=sort_by,
        sort_order=sort_order,
    )

    funds = result["funds"]

    # 生成临时文件
    with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp:
        tmp_path = tmp.name

    try:
        # 使用 excel_utils 导出数据
        export_funds_to_excel(funds, tmp_path)

        return FileResponse(
            tmp_path,
            filename="fund_list.xlsx",
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    except Exception as e:
        # 如果 openpyxl 不可用，删除临时文件并报错
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise HTTPException(status_code=500, detail=f"导出失败: {str(e)}")
