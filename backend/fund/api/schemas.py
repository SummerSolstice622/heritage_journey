"""
FastAPI 接口交互模型 - Pydantic定义
用于前后端数据传输，定义请求/响应格式
"""
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

# ========== 基础响应结构 ==========


class BaseResponse(BaseModel):
    """基础响应结构"""
    success: bool = True
    message: str = ""
    data: Optional[Dict[str, Any]] = None


class PaginationInfo(BaseModel):
    """分页信息"""
    page: int = 1
    limit: int = 20
    total: int = 0
    pages: int = 0


# ========== 基金相关Schema ==========


class FundNavResponseItem(BaseModel):
    """单条净值响应"""
    date: str = Field(..., description="日期")
    nav: float = Field(..., description="单位净值")
    acc_nav: float = Field(0, description="累计净值")
    daily_growth: Optional[float] = Field(None, description="日增长率")


class FundResponse(BaseModel):
    """单条基金响应"""
    code: str = Field(..., description="基金代码")
    name: str = Field(..., description="基金名称")
    full_name: Optional[str] = Field(None, description="基金全称")
    fund_type: str = Field("QDII", description="基金类型")
    index_code: Optional[str] = Field(None, description="跟踪指数代码")
    index_name: Optional[str] = Field(None, description="跟踪指数名称")
    management: Optional[str] = Field(None, description="基金管理人")
    custodian: Optional[str] = Field(None, description="基金托管人")
    setup_date: Optional[str] = Field(None, description="成立日期")
    category: str = Field("A", description="基金类别 A/C/E")


class FundWithNavResponse(BaseModel):
    """基金及净值响应"""
    code: str = Field(..., description="基金代码")
    name: str = Field(..., description="基金名称")
    fund_type: str = Field(..., description="基金类型")
    index_code: Optional[str] = Field(None, description="跟踪指数代码")
    index_name: Optional[str] = Field(None, description="跟踪指数名称")
    category: str = Field(..., description="基金类别")
    last_nav: Optional[float] = Field(None, description="最新净值")
    last_nav_date: Optional[str] = Field(None, description="最新净值日期")
    returns: Dict[str, Any] = Field(default_factory=dict, description="各时间段收益率")


class FundsResponse(BaseModel):
    """基金列表响应"""
    success: bool = True
    data: List[FundWithNavResponse]
    pagination: PaginationInfo
    stats: Dict[str, Any] = Field(default_factory=dict, description="统计信息")


class FundNavHistoryResponse(BaseModel):
    """基金净值历史响应"""
    success: bool = True
    code: str
    name: str
    data: List[FundNavResponseItem]
    pagination: PaginationInfo


class FundReturnsResponse(BaseModel):
    """基金收益率响应"""
    success: bool = True
    code: str
    name: str
    returns: Dict[str, Any] = Field(default_factory=dict, description="各时间段收益率")


# ========== 筛选相关Schema ==========


class FundFilterRequest(BaseModel):
    """基金筛选请求"""
    fund_type: Optional[str] = Field(None, description="基金类型")
    index_code: Optional[str] = Field(None, description="指数代码")
    category: Optional[str] = Field(None, description="基金类别")
    search: str = Field("", description="搜索关键词")
    page: int = Field(1, ge=1, description="页码")
    limit: int = Field(20, ge=1, le=100, description="每页数量")
    sort_by: str = Field("name", description="排序字段")
    sort_order: str = Field("asc", description="排序方向")


class FilterOption(BaseModel):
    """筛选选项"""
    code: str
    name: str


class IndexOption(BaseModel):
    """指数选项"""
    code: str
    name: str
    category: str


class FundTypeOption(BaseModel):
    """基金类型选项"""
    code: str
    name: str


class CategoryOption(BaseModel):
    """基金类别选项"""
    code: str
    name: str


class FilterOptionsResponse(BaseModel):
    """筛选选项响应"""
    success: bool = True
    indices: List[IndexOption]
    fund_types: List[FundTypeOption]
    categories: List[CategoryOption]


# ========== 导出相关Schema ==========


class ExportResponse(BaseModel):
    """导出响应"""
    success: bool = True
    filename: str
    record_count: int


# ========== 统计相关Schema ==========


class StatsResponse(BaseModel):
    """统计信息响应"""
    success: bool = True
    data: Dict[str, Any]


# ========== 健康检查 ==========


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str
