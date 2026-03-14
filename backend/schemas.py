"""
接口交互模型 - Pydantic定义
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


# ========== 遗产相关Schema ==========


class SiteResponse(BaseModel):
    """单条遗产响应"""

    unique_number: int = Field(..., description="唯一编号")
    name_en: str = Field(..., description="英文名称")
    name_zh: Optional[str] = Field("", description="中文名称")
    short_description_en: str = Field(..., description="英文简介")
    short_description_zh: Optional[str] = Field("", description="中文简介")
    country_en: str = Field(..., description="英文国家")
    country_zh: str = Field(..., description="中文国家")
    category: str = Field(..., description="类别 C/N/M")
    category_name: str = Field("", description="类别名称")
    date_inscribed: int = Field(..., description="列入年份")
    longitude: Optional[float] = Field(None, description="经度")
    latitude: Optional[float] = Field(None, description="纬度")
    area_hectares: Optional[float] = Field(None, description="面积（公顷）")
    criteria_txt: str = Field("", description="评选标准")
    danger: int = Field(0, description="是否濒危 0/1")
    is_transboundary: bool = Field(False, description="是否跨国")
    visit_date: Optional[str] = Field(None, description="访问日期")

    class Config:
        from_attributes = True


class SitesResponse(BaseModel):
    """遗产列表响应"""

    success: bool = True
    data: List[SiteResponse]
    pagination: PaginationInfo
    by_category: Dict[str, int] = Field(default_factory=dict, description="按类别统计")


class AllSitesResponse(BaseModel):
    """所有遗产响应（无分页，用于地图）"""

    success: bool = True
    data: List[SiteResponse]
    total: int


class CountriesResponse(BaseModel):
    """国家列表响应"""

    success: bool = True
    data: List[Dict[str, str]]  # [{'country_zh': '中国'}, ...]


class CategoriesResponse(BaseModel):
    """类别列表响应"""

    success: bool = True
    data: List[str]  # ['C', 'N', 'M']


class YearsResponse(BaseModel):
    """年份列表响应"""

    success: bool = True
    data: List[int]


# ========== 访问记录相关Schema ==========


class VisitCreate(BaseModel):
    """创建访问记录请求"""

    visit_date: str = Field(..., description="访问日期 ISO格式")


class VisitResponse(BaseModel):
    """访问记录响应"""

    success: bool = True
    unique_number: int
    visit_date: Optional[str]
    heritage: Optional[SiteResponse] = None


class VisitDeleteResponse(BaseModel):
    """删除访问记录响应"""

    success: bool = True
    unique_number: int
    visit_date: None = None


# ========== 统计相关Schema ==========


class StatsResponse(BaseModel):
    """统计信息响应"""

    success: bool = True
    data: Dict[str, Any]  # {'total_heritage_sites': x, ...}


class HealthResponse(BaseModel):
    """健康检查响应"""

    status: str


# ========== 管理端响应Schema ==========


class CacheClearResponse(BaseModel):
    """清除缓存响应"""

    success: bool = True
    message: str = "Cache cleared"


class DataRefreshResponse(BaseModel):
    """刷新数据响应"""

    success: bool = True
    message: str = "Data refreshed"


class ErrorResponse(BaseModel):
    """错误响应"""

    success: bool = False
    error: str


# ========== 导入相关Schema ==========


class ImportResult(BaseModel):
    """导入分析结果"""

    is_valid: bool
    missing_columns: List[str]
    total_rows: int
    to_add: List[Dict[str, Any]]
    to_update: List[Dict[str, Any]]
    to_delete: List[Dict[str, Any]]


class ImportAnalyzeResponse(BaseModel):
    """导入分析响应"""

    is_valid: bool
    total_rows: int
    summary: Dict[str, int]  # {'to_add': x, 'to_update': y, 'to_delete': z}
    additions: List[Dict[str, Any]]
    updates: List[Dict[str, Any]]
    deletions: List[Dict[str, Any]]


class ImportConfirmResponse(BaseModel):
    """导入确认响应"""

    added: int
    updated: int
    deleted: int
    message: str
