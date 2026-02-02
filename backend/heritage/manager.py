"""
业务逻辑层 - HeritageManager（门面类）
职责：组合各个专职服务，提供统一接口，保持向后兼容
"""

from typing import Any, Dict, List, Optional, Tuple

from .cache import HeritageCache, VisitCache
from .db.base import BaseHeritageDB, BaseVisitDB
from .exceptions import HeritageCacheError, HeritageDBError, HeritageNotFoundError
from .models import WorldHeritage
from .services import (
    HeritageCRUDService,
    HeritageQueryService,
    HeritageStatsService,
    VisitService,
)


class HeritageManager:
    """
    遗产业务管理器（门面类）

    将具体业务逻辑委托给专职服务：
    - HeritageQueryService: 查询和筛选
    - HeritageStatsService: 统计信息
    - VisitService: 访问记录
    - HeritageCRUDService: 增删改操作
    """

    def __init__(
        self,
        heritage_db: BaseHeritageDB,
        visit_db: BaseVisitDB,
        cache: HeritageCache,
        visit_cache: VisitCache,
    ):
        self._heritage_db = heritage_db
        self._visit_db = visit_db
        self._cache = cache
        self._visit_cache = visit_cache

        # 初始化服务（延迟到 init_cache 之后）
        self._query_service: Optional[HeritageQueryService] = None
        self._stats_service: Optional[HeritageStatsService] = None
        self._visit_service: Optional[VisitService] = None
        self._crud_service: Optional[HeritageCRUDService] = None

    def _init_services(self):
        """初始化各个服务"""
        self._query_service = HeritageQueryService(self._cache, self._visit_cache)
        self._stats_service = HeritageStatsService(self._query_service)
        self._visit_service = VisitService(
            self._visit_db, self._visit_cache, self._query_service
        )
        self._crud_service = HeritageCRUDService(
            self._heritage_db, self._cache, self.init_cache
        )

    def init_cache(self) -> int:
        """初始化缓存（全量加载）"""
        try:
            heritages = self._heritage_db.get_all()
        except Exception as e:
            raise HeritageDBError(f"获取遗产数据失败: {str(e)}")

        try:
            visits = self._visit_db.get_all_visits()
            visit_dates = {v["unique_number"]: v["visit_date"] for v in visits}
            self._visit_cache.refresh(visit_dates)
            self._cache.refresh(heritages)
        except Exception as e:
            raise HeritageCacheError(f"缓存初始化失败: {str(e)}")

        # 缓存初始化后再初始化服务
        self._init_services()

        return len(heritages)

    def refresh_cache(self) -> int:
        """刷新缓存"""
        return self.init_cache()

    # ========== 查询操作（委托给 QueryService）==========
    def get_all(self) -> List[WorldHeritage]:
        return self._query_service.get_all()

    def get_by_id(self, unique_number: int) -> WorldHeritage:
        heritage = self._query_service.get_by_id(unique_number)
        if not heritage:
            raise HeritageNotFoundError(unique_number)
        return heritage

    def filter(
        self,
        country: str = "",
        category: str = "",
        date_inscribed: str = "",
        search: str = "",
        visited_only: bool = False,
        visit_year: str = "",
        transboundary: Optional[bool] = None,
        danger: Optional[bool] = None,
        page: int = 1,
        limit: int = 20,
    ) -> Tuple[List[WorldHeritage], int, Dict[str, int]]:
        return self._query_service.filter(
            country,
            category,
            date_inscribed,
            search,
            visited_only,
            visit_year,
            transboundary,
            danger,
            page,
            limit,
        )

    def get_countries(self, **kwargs) -> List[Dict[str, str]]:
        return self._query_service.get_countries(**kwargs)

    def get_categories(self, **kwargs) -> List[str]:
        return self._query_service.get_categories(**kwargs)

    def get_years(self, **kwargs) -> List[int]:
        return self._query_service.get_years(**kwargs)

    def get_visit_years(self, **kwargs) -> List[int]:
        return self._query_service.get_visit_years(**kwargs)

    def get_visited_sites(
        self, page: int = 1, limit: int = 20
    ) -> Tuple[List[WorldHeritage], int]:
        return self._query_service.get_visited_sites(page, limit)

    # ========== 统计操作（委托给 StatsService）==========
    def get_stats(self) -> Dict[str, Any]:
        return self._stats_service.get_stats()

    def get_country_stats(self) -> List[Dict[str, Any]]:
        return self._stats_service.get_country_stats()

    def get_visit_stats_by_year(self) -> List[Dict[str, Any]]:
        return self._stats_service.get_visit_stats_by_year()

    async def get_continent_stats(
        self, visited_only: bool = False
    ) -> List[Dict[str, Any]]:
        """获取按洲统计的遗产数据"""
        return await self._stats_service.get_continent_stats(visited_only)

    # ========== 访问记录操作（委托给 VisitService）==========
    def add_visit(self, unique_number: int, visit_date: str) -> bool:
        return self._visit_service.add_visit(unique_number, visit_date)

    def remove_visit(self, unique_number: int) -> bool:
        return self._visit_service.remove_visit(unique_number)

    def is_visited(self, unique_number: int) -> bool:
        return self._visit_service.is_visited(unique_number)

    # ========== CRUD 操作（委托给 CRUDService）==========
    def add(self, heritage: WorldHeritage) -> None:
        self._crud_service.add(heritage)

    def update(self, heritage: WorldHeritage) -> bool:
        return self._crud_service.update(heritage)

    def delete(self, unique_number: int) -> bool:
        return self._crud_service.delete(unique_number)

    def bulk_insert(self, heritages: List[WorldHeritage]) -> None:
        self._crud_service.bulk_insert(heritages)

    # ========== 内部方法（为向后兼容保留）==========
    def _is_visited(self, unique_number: int) -> bool:
        return self._visit_service.is_visited(unique_number)

    def _get_visit_date(self, unique_number: int) -> Optional[str]:
        return self._visit_service.get_visit_date(unique_number)
