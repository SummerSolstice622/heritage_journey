"""
Pydantic Models - FastAPI 请求/响应模型定义
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel


class VisitCreate(BaseModel):
    visit_date: Optional[str] = None


class SiteResponse(BaseModel):
    unique_number: int
    name_en: Optional[str]
    name_zh: Optional[str]
    category: Optional[str]
    country_en: Optional[str]
    country_zh: Optional[str]
    date_inscribed: Optional[int]
    short_description_en: Optional[str]
    short_description_zh: Optional[str]
    longitude: Optional[float]
    latitude: Optional[float]
    visit_date: Optional[str]

    class Config:
        arbitrary_types_allowed = True


class SitesResponse(BaseModel):
    success: bool
    data: List[Dict[str, Any]]
    pagination: Dict[str, int]
    by_category: Dict[str, int]


class CountriesResponse(BaseModel):
    success: bool
    data: List[Dict[str, str]]


class CategoriesResponse(BaseModel):
    success: bool
    data: List[str]


class YearsResponse(BaseModel):
    success: bool
    data: List[int]


class VisitResponse(BaseModel):
    success: bool
    data: Dict[str, Any]


class StatsResponse(BaseModel):
    success: bool
    data: Dict[str, Any]


class HealthResponse(BaseModel):
    status: str
