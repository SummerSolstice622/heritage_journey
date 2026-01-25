"""
基金相关 API 路由
所有路由以 /fund 为前缀
"""
import tempfile

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

from backend.fund.excel_utils import export_funds_to_excel
from backend.fund.exceptions import (FundAPIError, FundException,
                                      FundNotFoundError)
from backend.fund.manager import get_manager
from backend.fund.return_calculator import (
    calculate_period_return,
    batch_calculate_period_return,
    get_year_date_range,
    get_month_date_range
)

router = APIRouter(prefix="/fund", tags=["基金管理"])


@router.get("/health")
def health():
    """健康检查"""
    return {"status": "ok"}


@router.get("/funds")
async def get_funds(
    index_names: str = Query("", description="指数名称列表，逗号分隔"),
    fund_type: str = Query("", description="基金类型 (单选)"),
    category: str = Query("", description="份额类别 (单选)"),
    currency: str = Query("", description="份额货币 (单选)"),
    is_feeder: str = Query("", description="是否联接基金 (true/false/空)"),
    search: str = Query("", description="搜索关键词"),
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(20, ge=1, le=100, description="每页数量"),
    sort_by: str = Query("name", description="排序字段"),
    sort_order: str = Query("asc", description="排序方向 asc/desc"),
):
    """获取基金列表"""
    try:
        manager = await get_manager()

        # 解析逗号分隔的列表
        index_names_list = [x.strip() for x in index_names.split(",") if x.strip()] if index_names else None
        # 单选值转为列表（fund_type 可能是逗号分隔）
        fund_types_list = [t.strip() for t in fund_type.split(",") if t.strip()] if fund_type else None
        categories_list = [category.strip()] if category else None
        currencies_list = [currency.strip()] if currency else None
        
        # 解析 is_feeder 参数
        is_feeder_bool = None
        if is_feeder.lower() == 'true':
            is_feeder_bool = True
        elif is_feeder.lower() == 'false':
            is_feeder_bool = False

        result = await manager.get_funds(
            index_names=index_names_list,
            fund_types=fund_types_list,
            categories=categories_list,
            currencies=currencies_list,
            is_feeder=is_feeder_bool,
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
    except FundAPIError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except FundException as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


@router.get("/nav/{fund_code}")
async def get_fund_nav(fund_code: str):
    """获取基金净值和收益"""
    try:
        manager = await get_manager()
        result = await manager.get_fund_nav(fund_code)

        return {
            "success": True,
            "code": fund_code,
            "name": result.get("name", ""),
            "returns": result.get("returns", {}),
            "last_nav": result.get("last_nav"),
            "last_nav_date": result.get("last_nav_date"),
        }
    except FundNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except FundAPIError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except FundException as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


@router.get("/returns/{fund_code}")
async def get_fund_returns(fund_code: str):
    """获取基金收益率 - 复用 nav 接口"""
    return await get_fund_nav(fund_code)


@router.get("/period-return/{fund_code}")
async def get_fund_period_return(
    fund_code: str,
    start_date: str = Query(..., description="开始日期 YYYY-MM-DD"),
    end_date: str = Query(..., description="结束日期 YYYY-MM-DD"),
):
    """获取基金指定时间段的收益率"""
    try:
        result = await calculate_period_return(fund_code, start_date, end_date)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"计算收益率失败: {str(e)}")


@router.get("/period-return-batch")
async def get_funds_period_return_batch(
    fund_codes: str = Query(..., description="基金代码列表，逗号分隔"),
    start_date: str = Query(..., description="开始日期 YYYY-MM-DD"),
    end_date: str = Query(..., description="结束日期 YYYY-MM-DD"),
):
    """批量获取多个基金指定时间段的收益率"""
    try:
        codes = [c.strip() for c in fund_codes.split(",") if c.strip()]
        if not codes:
            raise HTTPException(status_code=400, detail="基金代码不能为空")
        
        results = await batch_calculate_period_return(codes, start_date, end_date)
        return {
            "success": True,
            "data": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"计算收益率失败: {str(e)}")


@router.get("/year-return/{fund_code}")
async def get_fund_year_return(
    fund_code: str,
    year: int = Query(..., description="年份，如 2024"),
):
    """获取基金指定年份的收益率"""
    try:
        start_date, end_date = get_year_date_range(year)
        result = await calculate_period_return(fund_code, start_date, end_date)
        result['year'] = year
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"计算收益率失败: {str(e)}")


@router.get("/month-return/{fund_code}")
async def get_fund_month_return(
    fund_code: str,
    year: int = Query(..., description="年份"),
    month: int = Query(..., ge=1, le=12, description="月份 1-12"),
):
    """获取基金指定月份的收益率"""
    try:
        start_date, end_date = get_month_date_range(year, month)
        result = await calculate_period_return(fund_code, start_date, end_date)
        result['year'] = year
        result['month'] = month
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"计算收益率失败: {str(e)}")


@router.get("/filter-options")
async def get_filter_options(
    fund_type: str = Query("", description="基金类型，用于过滤可用指数")
):
    """获取筛选选项"""
    manager = await get_manager()
    options = await manager.get_filter_options(fund_type=fund_type)

    return {
        "success": True,
        "indices": options["indices"],
        "fund_types": options["fund_types"],
        "categories": options["categories"],
        "currencies": options["currencies"],
    }


@router.get("/available-categories")
async def get_available_categories(
    index_names: str = Query("", description="指数名称列表，逗号分隔"),
    fund_type: str = Query("", description="基金类型"),
    currency: str = Query("", description="货币"),
):
    """获取可用的份额类别（动态联动）"""
    manager = await get_manager()
    
    index_names_list = [x.strip() for x in index_names.split(",") if x.strip()] if index_names else None
    fund_types_list = [t.strip() for t in fund_type.split(",") if t.strip()] if fund_type else None
    
    categories = await manager.get_available_categories(
        index_names=index_names_list,
        fund_types=fund_types_list,
        currency=currency if currency else None
    )
    
    return {"success": True, "categories": categories}


@router.get("/available-currencies")
async def get_available_currencies(
    index_names: str = Query("", description="指数名称列表，逗号分隔"),
    fund_type: str = Query("", description="基金类型"),
    category: str = Query("", description="份额类别"),
):
    """获取可用的货币类型（动态联动）"""
    manager = await get_manager()
    
    index_names_list = [x.strip() for x in index_names.split(",") if x.strip()] if index_names else None
    fund_types_list = [t.strip() for t in fund_type.split(",") if t.strip()] if fund_type else None
    
    currencies = await manager.get_available_currencies(
        index_names=index_names_list,
        fund_types=fund_types_list,
        category=category if category else None
    )
    
    return {"success": True, "currencies": currencies}


@router.get("/export")
async def export_funds(
    index_names: str = Query("", description="指数名称列表，逗号分隔"),
    fund_type: str = Query("", description="基金类型 (单选)"),
    category: str = Query("", description="份额类别 (单选)"),
    currency: str = Query("", description="份额货币 (单选)"),
    is_feeder: str = Query("", description="是否联接基金 (true/false/空)"),
    search: str = Query("", description="搜索关键词"),
    sort_by: str = Query("name", description="排序字段"),
    sort_order: str = Query("asc", description="排序方向"),
):
    """导出基金列表到 Excel"""
    try:
        manager = await get_manager()

        # 解析逗号分隔的列表
        index_names_list = [x.strip() for x in index_names.split(",") if x.strip()] if index_names else None
        # 单选值转为列表
        fund_types_list = [t.strip() for t in fund_type.split(",") if t.strip()] if fund_type else None
        categories_list = [category.strip()] if category else None
        currencies_list = [currency.strip()] if currency else None
        
        # 解析 is_feeder 参数
        is_feeder_bool = None
        if is_feeder.lower() == 'true':
            is_feeder_bool = True
        elif is_feeder.lower() == 'false':
            is_feeder_bool = False

        result = await manager.get_funds(
            index_names=index_names_list,
            fund_types=fund_types_list,
            categories=categories_list,
            currencies=currencies_list,
            is_feeder=is_feeder_bool,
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

        # 使用 excel_utils 导出数据
        export_funds_to_excel(funds, tmp_path)

        return FileResponse(
            tmp_path,
            filename="fund_list.xlsx",
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    except Exception as e:
        # 如果发生错误，删除临时文件并报错
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"导出失败: {str(e)}")
