"""
基金相关 API 路由
所有路由以 /fund 为前缀
"""

import tempfile
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel

from backend.fund.core.exceptions import FundAPIError, FundException, FundNotFoundError
from backend.fund.db.base import FundHolding, HoldingSnapshot
from backend.fund.db.sqlite_db import get_holding_db, get_snapshot_db
from backend.fund.manager import get_manager
from backend.fund.utils.excel_exporter import export_funds_to_excel
from backend.fund.utils.return_calculator import (
    calculate_multiple_funds_return as batch_calculate_period_return,
)
from backend.fund.utils.return_calculator import (
    calculate_period_return,
    get_month_date_range,
    get_year_date_range,
)
from backend.fund.yfinance_client import get_yfinance_client

router = APIRouter(prefix="/fund", tags=["基金管理"])

# 初始化数据库（根据 DB_TYPE 环境变量选择）
holding_db = get_holding_db()
snapshot_db = get_snapshot_db()


class HoldingCreate(BaseModel):
    """创建持有基金请求"""

    fund_code: str
    fund_name: str = ""
    shares: float
    cost_price: float
    purchase_date: str = ""


class HoldingUpdate(BaseModel):
    """更新持有基金请求"""

    fund_name: Optional[str] = None
    shares: Optional[float] = None
    cost_price: Optional[float] = None
    purchase_date: Optional[str] = None


@router.get("/health")
def health():
    """健康检查"""
    return {"status": "ok"}


@router.get("/funds")
async def get_funds(
    is_qdii: str = Query("", description="是否QDII (true/false/空)"),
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
        index_names_list = (
            [x.strip() for x in index_names.split(",") if x.strip()]
            if index_names
            else None
        )
        # 单选值转为列表（fund_type 可能是逗号分隔）
        fund_types_list = (
            [t.strip() for t in fund_type.split(",") if t.strip()]
            if fund_type
            else None
        )
        categories_list = [category.strip()] if category else None
        currencies_list = [currency.strip()] if currency else None

        # 解析 is_feeder 参数
        is_feeder_bool = None
        if is_feeder.lower() == "true":
            is_feeder_bool = True
        elif is_feeder.lower() == "false":
            is_feeder_bool = False

        # 解析 is_qdii 参数
        is_qdii_bool = None
        if is_qdii.lower() == "true":
            is_qdii_bool = True
        elif is_qdii.lower() == "false":
            is_qdii_bool = False

        result = await manager.get_funds(
            is_qdii=is_qdii_bool,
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
        return {"success": True, "data": results}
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
        result["year"] = year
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
        result["year"] = year
        result["month"] = month
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"计算收益率失败: {str(e)}")


@router.get("/filter-options")
async def get_filter_options(
    fund_type: str = Query("", description="基金类型，用于过滤可用指数"),
    is_qdii: str = Query("", description="是否QDII (true/false/空)"),
):
    """获取筛选选项"""
    manager = await get_manager()

    # 解析 is_qdii 参数
    is_qdii_bool = None
    if is_qdii.lower() == "true":
        is_qdii_bool = True
    elif is_qdii.lower() == "false":
        is_qdii_bool = False

    options = await manager.get_filter_options(
        fund_type=fund_type, is_qdii=is_qdii_bool
    )

    return {
        "success": True,
        "indices": options["indices"],
        "fund_types": options["fund_types"],
        "categories": options["categories"],
        "currencies": options["currencies"],
    }


@router.get("/linked-filter-options")
async def get_linked_filter_options(
    is_qdii: str = Query("", description="是否QDII (true/false/空)"),
    index_names: str = Query("", description="指数名称列表，逗号分隔"),
    fund_type: str = Query("", description="基金类型"),
    category: str = Query("", description="份额类别"),
    currency: str = Query("", description="货币"),
):
    """
    获取联动筛选选项
    根据当前筛选条件返回所有符合条件的选项
    """
    manager = await get_manager()

    # 解析参数
    is_qdii_bool = None
    if is_qdii.lower() == "true":
        is_qdii_bool = True
    elif is_qdii.lower() == "false":
        is_qdii_bool = False

    index_names_list = (
        [x.strip() for x in index_names.split(",") if x.strip()]
        if index_names
        else None
    )
    fund_types_list = (
        [t.strip() for t in fund_type.split(",") if t.strip()] if fund_type else None
    )

    options = await manager.get_linked_filter_options(
        is_qdii=is_qdii_bool,
        index_names=index_names_list,
        fund_types=fund_types_list,
        category=category if category else None,
        currency=currency if currency else None,
    )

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

    index_names_list = (
        [x.strip() for x in index_names.split(",") if x.strip()]
        if index_names
        else None
    )
    fund_types_list = (
        [t.strip() for t in fund_type.split(",") if t.strip()] if fund_type else None
    )

    categories = await manager.get_available_categories(
        index_names=index_names_list,
        fund_types=fund_types_list,
        currency=currency if currency else None,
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

    index_names_list = (
        [x.strip() for x in index_names.split(",") if x.strip()]
        if index_names
        else None
    )
    fund_types_list = (
        [t.strip() for t in fund_type.split(",") if t.strip()] if fund_type else None
    )

    currencies = await manager.get_available_currencies(
        index_names=index_names_list,
        fund_types=fund_types_list,
        category=category if category else None,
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
        index_names_list = (
            [x.strip() for x in index_names.split(",") if x.strip()]
            if index_names
            else None
        )
        # 单选值转为列表
        fund_types_list = (
            [t.strip() for t in fund_type.split(",") if t.strip()]
            if fund_type
            else None
        )
        categories_list = [category.strip()] if category else None
        currencies_list = [currency.strip()] if currency else None

        # 解析 is_feeder 参数
        is_feeder_bool = None
        if is_feeder.lower() == "true":
            is_feeder_bool = True
        elif is_feeder.lower() == "false":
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
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    except Exception as e:
        # 如果发生错误，删除临时文件并报错
        import traceback

        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"导出失败: {str(e)}")


# ========== 持有基金相关 API ==========


@router.get("/holdings")
async def get_holdings():
    """获取所有持有基金列表"""
    try:
        holdings = holding_db.get_all_holdings()

        # 获取最新净值信息
        manager = await get_manager()
        result = []
        for h in holdings:
            holding_dict = h.to_dict()
            # 尝试获取最新净值
            try:
                nav_result = await manager.get_fund_nav(h.fund_code)
                holding_dict["last_nav"] = nav_result.get("last_nav")
                holding_dict["last_nav_date"] = nav_result.get("last_nav_date")
                holding_dict["returns"] = nav_result.get("returns", {})
                # 计算市值和盈亏
                if holding_dict["last_nav"]:
                    holding_dict["current_value"] = holding_dict["last_nav"] * h.shares
                    holding_dict["cost_value"] = h.cost_price * h.shares
                    holding_dict["profit"] = (
                        holding_dict["current_value"] - holding_dict["cost_value"]
                    )
                    holding_dict["profit_rate"] = (
                        (holding_dict["profit"] / holding_dict["cost_value"] * 100)
                        if holding_dict["cost_value"] > 0
                        else 0
                    )
            except Exception:  # noqa: E722
                holding_dict["last_nav"] = None
                holding_dict["last_nav_date"] = None
                holding_dict["returns"] = {}
                holding_dict["current_value"] = 0
                holding_dict["profit"] = 0
                holding_dict["profit_rate"] = 0

            result.append(holding_dict)

        # 计算汇总
        total_value = sum(h.get("current_value", 0) or 0 for h in result)
        total_cost = sum(h.get("cost_value", 0) or 0 for h in result)
        total_profit = total_value - total_cost
        total_profit_rate = (total_profit / total_cost * 100) if total_cost > 0 else 0

        return {
            "success": True,
            "data": result,
            "summary": {
                "total_value": round(total_value, 2),
                "total_cost": round(total_cost, 2),
                "total_profit": round(total_profit, 2),
                "total_profit_rate": round(total_profit_rate, 2),
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取持有基金失败: {str(e)}")


@router.post("/holdings")
async def add_holding(request: HoldingCreate):
    """新增持有基金"""
    try:
        # 检查是否已存在
        existing = holding_db.get_holding_by_code(request.fund_code)
        if existing:
            raise HTTPException(status_code=400, detail="该基金已在持有列表中")

        # 如果没有提供基金名称，从缓存获取
        fund_name = request.fund_name
        if not fund_name:
            manager = await get_manager()
            try:
                nav_result = await manager.get_fund_nav(request.fund_code)
                fund_name = nav_result.get("name", request.fund_code)
            except Exception:  # noqa: E722
                fund_name = request.fund_code

        holding = FundHolding(
            fund_code=request.fund_code,
            fund_name=fund_name,
            shares=request.shares,
            cost_price=request.cost_price,
            purchase_date=request.purchase_date,
        )

        holding_id = holding_db.add_holding(holding)
        return {"success": True, "id": holding_id, "message": "添加成功"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"添加持有基金失败: {str(e)}")


@router.put("/holdings/{fund_code}")
async def update_holding(fund_code: str, request: HoldingUpdate):
    """更新持有基金"""
    try:
        holdings = holding_db.get_all_holdings()
        existing = next((h for h in holdings if h.fund_code == fund_code), None)
        if not existing:
            raise HTTPException(status_code=404, detail="持有记录不存在")

        # 更新字段
        if request.fund_name is not None:
            existing.fund_name = request.fund_name
        if request.shares is not None:
            existing.shares = request.shares
        if request.cost_price is not None:
            existing.cost_price = request.cost_price
        if request.purchase_date is not None:
            existing.purchase_date = request.purchase_date

        success = holding_db.update_holding(existing)
        if success:
            return {"success": True, "message": "更新成功"}
        else:
            raise HTTPException(status_code=500, detail="更新失败")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新持有基金失败: {str(e)}")


@router.delete("/holdings/{fund_code}")
def delete_holding(fund_code: str):
    """删除持有基金"""
    try:
        success = holding_db.delete_holding(fund_code)
        if success:
            return {"success": True, "message": "删除成功"}
        else:
            raise HTTPException(status_code=404, detail="持有记录不存在")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除持有基金失败: {str(e)}")


@router.get("/holdings/snapshots")
def get_holding_snapshots(
    start_date: str = Query("", description="开始日期"),
    end_date: str = Query("", description="结束日期"),
):
    """获取持仓快照（用于折线图）"""
    try:
        snapshots = snapshot_db.get_snapshots(start_date, end_date)
        return {"success": True, "data": [s.to_dict() for s in snapshots]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取快照失败: {str(e)}")


@router.post("/holdings/snapshots")
async def save_holding_snapshot():
    """保存当前持仓快照（手动触发，用于生成走势图）"""
    try:
        # 获取当前持仓
        holdings = holding_db.get_all_holdings()
        if not holdings:
            return {"success": True, "message": "没有持仓数据"}

        # 获取最新净值信息
        manager = await get_manager()
        total_value = 0
        total_cost = 0

        for h in holdings:
            total_cost += h.cost_price * h.shares
            try:
                nav_result = await manager.get_fund_nav(h.fund_code)
                last_nav = nav_result.get("last_nav")
                if last_nav:
                    total_value += last_nav * h.shares
            except Exception:  # noqa: E722
                pass

        profit = total_value - total_cost
        profit_rate = (profit / total_cost * 100) if total_cost > 0 else 0

        # 保存快照
        from datetime import date

        today = date.today().isoformat()
        snapshot = HoldingSnapshot(
            date=today,
            total_value=round(total_value, 2),
            total_cost=round(total_cost, 2),
            profit=round(profit, 2),
            profit_rate=round(profit_rate, 2),
        )
        snapshot_db.save_snapshot(snapshot)

        return {
            "success": True,
            "message": f"快照保存成功: {today}",
            "data": snapshot.to_dict(),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"保存快照失败: {str(e)}")


@router.get("/holdings/daily-change")
def get_daily_change():
    """获取日涨幅（最后一个快照相对于倒数第二个快照的涨跌幅）"""
    try:
        snapshots = snapshot_db.get_snapshots("", "")
        if len(snapshots) < 2:
            return {
                "success": True,
                "data": {
                    "daily_change": None,
                    "last_date": None,
                    "prev_date": None,
                    "last_value": None,
                    "prev_value": None,
                },
                "message": "快照数据不足，无法计算日涨幅",
            }

        # 按日期排序
        sorted_snapshots = sorted(snapshots, key=lambda s: s.date, reverse=True)
        last_snapshot = sorted_snapshots[0]
        prev_snapshot = sorted_snapshots[1]

        # 计算日涨幅和日盈亏
        last_value = last_snapshot.total_value
        prev_value = prev_snapshot.total_value
        daily_change = (
            ((last_value - prev_value) / prev_value * 100) if prev_value > 0 else 0
        )
        daily_profit = last_value - prev_value

        return {
            "success": True,
            "data": {
                "daily_change": round(daily_change, 2),
                "daily_profit": round(daily_profit, 2),
                "last_date": last_snapshot.date,
                "prev_date": prev_snapshot.date,
                "last_value": last_value,
                "prev_value": prev_value,
            },
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"计算日涨幅失败: {str(e)}")


# ==================== 指数统计相关端点 ====================


@router.get("/index/list")
async def get_supported_indices():
    """获取支持的指数列表"""
    try:
        client = get_yfinance_client()
        indices_dict = client.get_supported_indices()

        # 如果返回的是错误（dict中有'error'字段），直接返回错误
        if "error" in indices_dict:
            return {"success": False, "error": indices_dict["error"]}

        return {
            "success": True,
            "data": [
                {
                    "symbol": symbol,
                    "name": info["name"],
                    "display": info["display"],
                    "description": info["description"],
                }
                for symbol, info in indices_dict.items()
            ],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取指数列表失败: {str(e)}")


@router.get("/index/data")
async def get_index_data(
    symbol: str = Query(..., description="指数代码，如^GSPC"),
    start_date: Optional[str] = Query(None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期 YYYY-MM-DD"),
):
    """获取指数历史数据"""
    try:
        client = get_yfinance_client()
        result = await client.get_index_data(symbol, start_date, end_date)

        if not result.get("success"):
            raise HTTPException(
                status_code=400, detail=result.get("error", "获取数据失败")
            )

        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取指数数据失败: {str(e)}")


@router.get("/index/stats")
async def get_index_stats(
    symbol: str = Query(..., description="指数代码"),
    start_date: Optional[str] = Query(None, description="开始日期 YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="结束日期 YYYY-MM-DD"),
):
    """获取指数统计信息（年度、月度收益率等）"""
    try:
        client = get_yfinance_client()
        result = await client.get_index_stats(symbol, start_date, end_date)

        if not result.get("success"):
            raise HTTPException(
                status_code=400, detail=result.get("error", "获取统计失败")
            )

        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取指数统计失败: {str(e)}")
