"""
遗产查询服务
职责：封装遗产查询相关的业务逻辑
"""
from typing import Any, Dict, List, Optional, Tuple

from ..cache import HeritageCache, VisitCache
from ..models import WorldHeritage


class HeritageQueryService:
    """
    遗产查询服务

    职责：
    - 多条件筛选过滤
    - 下拉框联动（国家、类别、年份）
    - 分页查询
    """

    def __init__(self, cache: HeritageCache, visit_cache: VisitCache):
        self._cache = cache
        self._visit_cache = visit_cache

    def _is_visited(self, unique_number: int) -> bool:
        """检查是否已访问"""
        return self._visit_cache.get(unique_number) is not None

    def _get_visit_date(self, unique_number: int) -> Optional[str]:
        """获取访问日期"""
        return self._visit_cache.get(unique_number)

    def _apply_filters(
        self,
        sites: List[WorldHeritage],
        country: str = '',
        category: str = '',
        date_inscribed: str = '',
        search: str = '',
        visited_only: bool = False,
        visit_year: str = '',
        transboundary: Optional[bool] = None,
        danger: Optional[bool] = None,
    ) -> List[WorldHeritage]:
        """应用通用过滤条件"""
        filtered = sites
        
        if country:
            # 精确匹配国家名（支持跨国遗产的多个国家）
            filtered = [
                s for s in filtered
                if country in s.countries or country == s.country_zh or country == s.country_en
            ]
        
        if category:
            filtered = [s for s in filtered if s.category == category]
        
        if date_inscribed:
            try:
                year = int(date_inscribed)
                filtered = [s for s in filtered if s.date_inscribed == year]
            except ValueError:
                pass
        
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
        
        return filtered

    def get_all(self) -> List[WorldHeritage]:
        """获取所有遗产"""
        return self._cache.get_all()

    def get_by_id(self, unique_number: int) -> Optional[WorldHeritage]:
        """按ID查询单条遗产"""
        return self._cache.get_by_id(unique_number)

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
        """多条件筛选遗产"""
        all_sites = self._cache.get_all()
        filtered = self._apply_filters(
            all_sites,
            country=country,
            category=category,
            date_inscribed=date_inscribed,
            search=search,
            visited_only=visited_only,
            visit_year=visit_year,
            transboundary=transboundary,
            danger=danger,
        )

        # 按类别统计
        by_category: Dict[str, int] = {}
        for s in filtered:
            by_category[s.category] = by_category.get(s.category, 0) + 1

        # 排序（按 unique_number 倒序）
        filtered.sort(key=lambda x: x.unique_number, reverse=True)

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
        filtered = self._apply_filters(
            all_sites,
            category=category,
            date_inscribed=date_inscribed,
            search=search,
            visited_only=visited_only,
            visit_year=visit_year,
            transboundary=transboundary,
            danger=danger,
        )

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
        filtered = self._apply_filters(
            all_sites,
            country=country,
            date_inscribed=date_inscribed,
            search=search,
            visited_only=visited_only,
            visit_year=visit_year,
            transboundary=transboundary,
            danger=danger,
        )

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
        filtered = self._apply_filters(
            all_sites,
            country=country,
            category=category,
            date_inscribed=date_inscribed,
            search=search,
            visited_only=visited_only,
            visit_year=visit_year,
            transboundary=transboundary,
            danger=danger,
        )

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
        
        filtered = self._apply_filters(
            all_sites,
            country=country,
            category=category,
            date_inscribed=date_inscribed,
            search=search,
            visited_only=True,
            transboundary=transboundary,
            danger=danger,
        )
        
        visit_years = set()
        for site in filtered:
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
