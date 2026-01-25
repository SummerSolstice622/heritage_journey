"""
遗产服务模块
将 HeritageManager 拆分为多个专职服务
"""
from .query import HeritageQueryService
from .stats import HeritageStatsService
from .visit import VisitService
from .crud import HeritageCRUDService

__all__ = [
    'HeritageQueryService',
    'HeritageStatsService',
    'VisitService',
    'HeritageCRUDService',
]
