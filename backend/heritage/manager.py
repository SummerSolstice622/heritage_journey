"""
业务逻辑层 - HeritageManager
职责：封装核心业务逻辑、协调Cache与DB交互、保证数据一致性
"""
from typing import Any, Dict, List, Optional, Tuple

from .cache import HeritageCache, VisitCache
from .db.base import BaseHeritageDB, BaseVisitDB
from .models import WorldHeritage


class HeritageManager:
    """
    遗产业务逻辑类

    职责：
    - 遗产数据查询（缓存优先）
    - 遗产增删改（先操作DB，再同步Cache）
    - 访问记录的增删改查
    - 多条件筛选过滤
    - 统计信息生成

    依赖注入：
    - heritage_db: BaseHeritageDB实例（SQLite或SubBase）
    - visit_db: BaseVisitDB实例（用于访问记录持久化）
    - cache: HeritageCache实例
    - visit_cache: VisitCache实例
    """

    def __init__(
        self,
        heritage_db: BaseHeritageDB,
        visit_db: BaseVisitDB,
        cache: HeritageCache,
        visit_cache: VisitCache
    ):
        self._heritage_db = heritage_db
        self._visit_db = visit_db
        self._cache = cache
        self._visit_cache = visit_cache

    def init_cache(self) -> int:
        """
        初始化缓存（全量加载）

        Returns:
            加载的遗产数量
        """
        # 从DB获取全量遗产
        heritages = self._heritage_db.get_all()
        # 初始化访问记录缓存
        visits = self._visit_db.get_all_visits()
        visit_dates = {v['unique_number']: v['visit_date'] for v in visits}
        self._visit_cache.refresh(visit_dates)
        # 写入遗产缓存
        self._cache.refresh(heritages)
        return len(heritages)

    def refresh_cache(self) -> int:
        """
        刷新缓存（删除后重新加载）

        Returns:
            加载的遗产数量
        """
        return self.init_cache()

    # ========== 查询操作（缓存优先）==========
    def get_all(self) -> List[WorldHeritage]:
        """获取所有遗产"""
        return self._cache.get_all()

    def get_by_id(self, unique_number: int) -> Optional[WorldHeritage]:
        """按ID查询单条遗产"""
        return self._cache.get_by_id(unique_number)

    def _is_visited(self, unique_number: int) -> bool:
        """检查是否已访问（内部使用，从VisitCache获取）"""
        return self._visit_cache.get(unique_number) is not None

    def _get_visit_date(self, unique_number: int) -> Optional[str]:
        """获取访问日期（内部使用，从VisitCache获取）"""
        return self._visit_cache.get(unique_number)

    def filter(
        self,
        country: str = '',
        category: str = '',
        date_inscribed: str = '',
        search: str = '',
        visited_only: bool = False,
        visit_year: str = '',
        transboundary: Optional[bool] = None,
        danger: Optional[bool] = None,
        page: int = 1,
        limit: int = 20
    ) -> Tuple[List[WorldHeritage], int, Dict[str, int]]:
        """
        多条件筛选遗产

        Returns:
            (sites, total, by_category)
        """
        # 从缓存获取全量数据
        all_sites = self._cache.get_all()

        # 筛选
        filtered = all_sites

        if country:
            filtered = [
                s for s in filtered
                if country in s.country_zh or country in s.country_en
            ]

        if category:
            filtered = [s for s in filtered if s.category == category]

        if date_inscribed:
            filtered = [
                s for s in filtered if s.date_inscribed == int(date_inscribed)
            ]

        if search:
            search_lower = search.lower()
            filtered = [
                s for s in filtered
                if search_lower in s.name_en.lower()
                or search_lower in (s.name_zh or '').lower()
                or search_lower in s.short_description_en.lower()
            ]

        if visited_only:
            filtered = [s for s in filtered if self._is_visited(s.unique_number)]

        if visit_year:
            filtered = [
                s for s in filtered
                if (visit_date := self._get_visit_date(s.unique_number)) and visit_date.startswith(visit_year)
            ]

        if transboundary is True:
            filtered = [s for s in filtered if s.is_transboundary]
        elif transboundary is False:
            filtered = [s for s in filtered if not s.is_transboundary]

        if danger is True:
            filtered = [s for s in filtered if s.danger == 1]
        elif danger is False:
            filtered = [s for s in filtered if s.danger == 0]

        # 按类别统计
        by_category: Dict[str, int] = {}
        for s in filtered:
            by_category[s.category] = by_category.get(s.category, 0) + 1

        # 排序
        filtered.sort(key=lambda x: x.unique_number)

        # 分页
        offset = (page - 1) * limit
        paginated = filtered[offset:offset + limit]

        return paginated, len(filtered), by_category

    def get_countries(
        self,
        category: str = '',
        date_inscribed: str = '',
        search: str = '',
        visited_only: bool = False,
        visit_year: str = '',
        transboundary: Optional[bool] = None,
        danger: Optional[bool] = None
    ) -> List[Dict[str, str]]:
        """获取所有国家列表（下拉框联动）"""
        all_sites = self._cache.get_all()
        filtered = all_sites

        if category:
            filtered = [s for s in filtered if s.category == category]
        if date_inscribed:
            filtered = [s for s in filtered if s.date_inscribed == int(date_inscribed)]
        if search:
            search_lower = search.lower()
            filtered = [
                s for s in filtered
                if search_lower in s.name_en.lower()
                or search_lower in (s.name_zh or '').lower()
            ]
        if visited_only:
            filtered = [s for s in filtered if self._is_visited(s.unique_number)]
        if visit_year:
            filtered = [
                s for s in filtered
                if (visit_date := self._get_visit_date(s.unique_number)) and visit_date.startswith(visit_year)
            ]
        if transboundary is True:
            filtered = [s for s in filtered if s.is_transboundary]
        elif transboundary is False:
            filtered = [s for s in filtered if not s.is_transboundary]
        if danger is True:
            filtered = [s for s in filtered if s.danger == 1]
        elif danger is False:
            filtered = [s for s in filtered if s.danger == 0]

        countries_set = set()
        for site in filtered:
            for c in site.countries:
                if c:
                    countries_set.add(c)

        return [{'country_zh': c} for c in sorted(countries_set)]

    def get_categories(
        self,
        country: str = '',
        date_inscribed: str = '',
        search: str = '',
        visited_only: bool = False,
        visit_year: str = '',
        transboundary: Optional[bool] = None,
        danger: Optional[bool] = None
    ) -> List[str]:
        """获取所有类别（下拉框联动）"""
        all_sites = self._cache.get_all()
        filtered = all_sites

        if country:
            filtered = [s for s in filtered if country in s.country_zh]
        if date_inscribed:
            filtered = [s for s in filtered if s.date_inscribed == int(date_inscribed)]
        if search:
            search_lower = search.lower()
            filtered = [
                s for s in filtered
                if search_lower in s.name_en.lower()
                or search_lower in (s.name_zh or '').lower()
            ]
        if visited_only:
            filtered = [s for s in filtered if self._is_visited(s.unique_number)]
        if visit_year:
            filtered = [
                s for s in filtered
                if (visit_date := self._get_visit_date(s.unique_number)) and visit_date.startswith(visit_year)
            ]
        if transboundary is True:
            filtered = [s for s in filtered if s.is_transboundary]
        elif transboundary is False:
            filtered = [s for s in filtered if not s.is_transboundary]
        if danger is True:
            filtered = [s for s in filtered if s.danger == 1]
        elif danger is False:
            filtered = [s for s in filtered if s.danger == 0]

        return sorted(set(s.category for s in filtered))

    def get_years(
        self,
        country: str = '',
        category: str = '',
        date_inscribed: str = '',
        search: str = '',
        visited_only: bool = False,
        visit_year: str = '',
        transboundary: Optional[bool] = None,
        danger: Optional[bool] = None
    ) -> List[int]:
        """获取所有列入年份（下拉框联动）"""
        all_sites = self._cache.get_all()
        filtered = all_sites

        if country:
            filtered = [s for s in filtered if country in s.country_zh]
        if category:
            filtered = [s for s in filtered if s.category == category]
        if date_inscribed:
            filtered = [s for s in filtered if s.date_inscribed == int(date_inscribed)]
        if search:
            search_lower = search.lower()
            filtered = [
                s for s in filtered
                if search_lower in s.name_en.lower()
                or search_lower in (s.name_zh or '').lower()
            ]
        if visited_only:
            filtered = [s for s in filtered if self._is_visited(s.unique_number)]
        if visit_year:
            filtered = [
                s for s in filtered
                if (visit_date := self._get_visit_date(s.unique_number)) and visit_date.startswith(visit_year)
            ]
        if transboundary is True:
            filtered = [s for s in filtered if s.is_transboundary]
        elif transboundary is False:
            filtered = [s for s in filtered if not s.is_transboundary]
        if danger is True:
            filtered = [s for s in filtered if s.danger == 1]
        elif danger is False:
            filtered = [s for s in filtered if s.danger == 0]

        return sorted(set(s.date_inscribed for s in filtered), reverse=True)

    def get_visit_years(
        self,
        country: str = '',
        category: str = '',
        date_inscribed: str = '',
        search: str = '',
        transboundary: Optional[bool] = None,
        danger: Optional[bool] = None
    ) -> List[int]:
        """获取所有有访问记录的年份（下拉框联动）"""
        all_sites = self._cache.get_all()
        visit_years = set()

        for site in all_sites:
            if not self._is_visited(site.unique_number):
                continue
            if country and country not in site.country_zh:
                continue
            if category and site.category != category:
                continue
            if date_inscribed and site.date_inscribed != int(date_inscribed):
                continue
            if search:
                search_lower = search.lower()
                if search_lower not in site.name_en.lower() and search_lower not in (site.name_zh or '').lower():
                    continue
            if transboundary is True and not site.is_transboundary:
                continue
            if transboundary is False and site.is_transboundary:
                continue
            if danger is True and site.danger != 1:
                continue
            if danger is False and site.danger != 0:
                continue

            visit_date = self._get_visit_date(site.unique_number)
            if visit_date:
                try:
                    year = int(visit_date[:4])
                    visit_years.add(year)
                except (ValueError, TypeError):
                    pass

        return sorted(visit_years, reverse=True)

    def get_visited_sites(
        self,
        page: int = 1,
        limit: int = 20
    ) -> Tuple[List[WorldHeritage], int]:
        """获取已访问的遗产"""
        all_sites = self._cache.get_all()
        visited = [s for s in all_sites if self._is_visited(s.unique_number)]
        visited.sort(key=lambda x: x.unique_number)

        offset = (page - 1) * limit
        return visited[offset:offset + limit], len(visited)

    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        all_sites = self._cache.get_all()
        total = len(all_sites)
        visited = sum(1 for s in all_sites if self._is_visited(s.unique_number))

        countries_set = set()
        for site in all_sites:
            for c in site.countries:
                if c:
                    countries_set.add(c)

        by_category: Dict[str, int] = {}
        for site in all_sites:
            by_category[site.category] = by_category.get(site.category, 0) + 1

        return {
            'total_heritage_sites': total,
            'visited_heritage_sites': visited,
            'total_countries': len(countries_set),
            'by_category': by_category
        }

    # ========== 访问记录操作 ==========
    def add_visit(self, unique_number: int, visit_date: str) -> bool:
        """
        新增或更新访问记录

        Args:
            unique_number: 遗产编号
            visit_date: 访问日期

        Returns:
            是否成功（遗产是否存在）
        """
        # 检查遗产是否存在
        if not self._cache.get_by_id(unique_number):
            return False

        # 操作DB
        self._visit_db.add_visit(unique_number, visit_date)

        # 同步Cache
        self._visit_cache.set(unique_number, visit_date)

        return True

    def remove_visit(self, unique_number: int) -> bool:
        """
        删除访问记录（取消访问）

        Args:
            unique_number: 遗产编号

        Returns:
            是否成功
        """
        # 操作DB
        result = self._visit_db.delete_visit(unique_number)

        if result:
            # 同步Cache
            self._visit_cache.delete(unique_number)

        return result

    def is_visited(self, unique_number: int) -> bool:
        """判断是否已访问"""
        return self._visit_cache.get(unique_number) is not None

    # ========== 增删改操作（遗产）==========
    def add(self, heritage: WorldHeritage) -> None:
        """新增遗产"""
        # 使用bulk_insert单条插入
        self._heritage_db.bulk_insert([heritage])
        # 同步Cache
        self._cache.add(heritage)

    def update(self, heritage: WorldHeritage) -> bool:
        """更新遗产"""
        # 1. 操作DB
        self._heritage_db.update(heritage)
        # 2. 同步Cache
        return self._cache.update(heritage)

    def delete(self, unique_number: int) -> bool:
        """删除遗产"""
        # 1. 操作DB
        result = self._heritage_db.delete(unique_number)
        # 2. 同步Cache
        if result:
            self._cache.delete(unique_number)
        return result

    def bulk_insert(self, heritages: List[WorldHeritage]) -> None:
        """批量新增（Excel导入用）"""
        # 1. 操作DB
        self._heritage_db.bulk_insert(heritages)
        # 2. 全量刷新Cache
        self.init_cache()
