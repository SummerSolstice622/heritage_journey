"""
业务逻辑层 - HeritageManager, VisitManager
职责：封装核心业务逻辑、协调Cache与DB交互、保证数据一致性
"""
from typing import Any, Dict, List, Optional, Tuple

from .cache import HeritageCache
from .db.base import BaseHeritageDB, BaseVisitDB
from .models import HeritageVisit, WorldHeritage


class HeritageManager:
    """
    遗产业务逻辑类

    职责：
    - 遗产数据查询（缓存优先，DB兜底）
    - 遗产增删改（先操作DB，再同步Cache）
    - 多条件筛选过滤
    - 统计信息生成

    依赖注入：
    - heritage_db: BaseHeritageDB实例（SQLite或SubBase）
    - visit_db: BaseVisitDB实例（用于获取访问状态）
    - cache: HeritageCache实例
    """

    def __init__(
        self,
        heritage_db: BaseHeritageDB,
        visit_db: BaseVisitDB,
        cache: HeritageCache
    ):
        self._heritage_db = heritage_db
        self._visit_db = visit_db
        self._cache = cache

    def init_cache(self) -> int:
        """
        初始化缓存（全量加载）

        Returns:
            加载的遗产数量
        """
        # 从DB获取全量数据（含访问状态）
        heritages = self._heritage_db.get_all_with_visits()
        # 写入缓存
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
        # 1. 先查缓存
        cached = self._cache.get_by_id(unique_number)
        if cached:
            return cached
        # 2. 缓存没有，查DB
        heritage = self._heritage_db.get_by_id(unique_number)
        if heritage:
            # 同步访问日期
            visit_date = self._visit_db.get_visit_date(unique_number)
            heritage.visit_date = visit_date
            # 写入缓存
            self._cache.add(heritage)
        return heritage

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
            filtered = [s for s in filtered if s.visit_date is not None]

        if visit_year:
            filtered = [
                s for s in filtered
                if s.visit_date and s.visit_date.startswith(visit_year)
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

    def get_countries(self, visited_only: bool = False) -> List[Dict[str, str]]:
        """获取所有国家列表"""
        all_sites = self._cache.get_all()
        countries_set = set()

        for site in all_sites:
            if visited_only and not site.visit_date:
                continue
            for c in site.countries:
                if c:
                    countries_set.add(c)

        return [{'country_zh': c} for c in sorted(countries_set)]

    def get_categories(
        self,
        country: str = '',
        visited_only: bool = False,
        visit_year: str = '',
        date_inscribed: str = '',
        transboundary: Optional[bool] = None,
        danger: Optional[bool] = None
    ) -> List[str]:
        """获取所有类别"""
        all_sites = self._cache.get_all()
        filtered = all_sites

        if country:
            filtered = [s for s in filtered if country in s.country_zh]
        if visited_only:
            filtered = [s for s in filtered if s.visit_date is not None]
        if visit_year:
            filtered = [
                s for s in filtered
                if s.visit_date and s.visit_date.startswith(visit_year)
            ]
        if date_inscribed:
            filtered = [
                s for s in filtered if s.date_inscribed == int(date_inscribed)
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
        visited_only: bool = False,
        visit_year: str = '',
        transboundary: Optional[bool] = None,
        danger: Optional[bool] = None
    ) -> List[int]:
        """获取所有列入年份"""
        all_sites = self._cache.get_all()
        filtered = all_sites

        if country:
            filtered = [s for s in filtered if country in s.country_zh]
        if category:
            filtered = [s for s in filtered if s.category == category]
        if visited_only:
            filtered = [s for s in filtered if s.visit_date is not None]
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
        transboundary: Optional[bool] = None,
        danger: Optional[bool] = None
    ) -> List[int]:
        """获取所有有访问记录的年份"""
        all_sites = self._cache.get_all()
        visit_years = set()

        for site in all_sites:
            if not site.visit_date:
                continue
            if country and country not in site.country_zh:
                continue
            if category and site.category != category:
                continue
            if date_inscribed and site.date_inscribed != int(date_inscribed):
                continue
            if transboundary is True and not site.is_transboundary:
                continue
            if transboundary is False and site.is_transboundary:
                continue
            if danger is True and site.danger != 1:
                continue
            if danger is False and site.danger != 0:
                continue

            try:
                year = int(site.visit_date[:4])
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
        visited = [s for s in all_sites if s.visit_date is not None]
        visited.sort(key=lambda x: x.unique_number)

        offset = (page - 1) * limit
        return visited[offset:offset + limit], len(visited)

    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        all_sites = self._cache.get_all()
        total = len(all_sites)
        visited = sum(1 for s in all_sites if s.visit_date is not None)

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

    # ========== 增删改操作（先DB后Cache）==========
    def add(self, heritage: WorldHeritage) -> None:
        """新增遗产"""
        # 1. 操作DB
        self._heritage_db.insert(heritage)
        # 2. 同步Cache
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


class VisitManager:
    """
    访问记录业务逻辑类

    职责：
    - 访问记录的增删改查
    - 关联查询遗产详情

    依赖注入：
    - visit_db: BaseVisitDB实例
    - heritage_manager: HeritageManager实例（用于获取遗产详情）
    """

    def __init__(self, visit_db: BaseVisitDB, heritage_manager: HeritageManager):
        self._visit_db = visit_db
        self._heritage_manager = heritage_manager

    def add_visit(self, unique_number: int, visit_date: str) -> Tuple[bool, Optional[HeritageVisit]]:
        """
        新增或更新访问记录

        Args:
            unique_number: 遗产编号
            visit_date: 访问日期

        Returns:
            (是否成功, HeritageVisit实例)
        """
        # 检查遗产是否存在
        heritage = self._heritage_manager.get_by_id(unique_number)
        if not heritage:
            return False, None

        # 操作DB
        self._visit_db.add_visit(unique_number, visit_date)

        # 更新遗产的访问日期
        heritage.visit_date = visit_date
        self._heritage_manager.update(heritage)

        # 返回访问记录
        visit = HeritageVisit(
            unique_number=unique_number,
            visit_date=visit_date,
            heritage=heritage
        )
        return True, visit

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
            # 清除遗产的访问日期
            heritage = self._heritage_manager.get_by_id(unique_number)
            if heritage:
                heritage.visit_date = None
                self._heritage_manager.update(heritage)

        return result

    def get_visit(self, unique_number: int) -> Optional[HeritageVisit]:
        """
        获取访问记录

        Args:
            unique_number: 遗产编号

        Returns:
            HeritageVisit实例，未访问返回None
        """
        visit_date = self._visit_db.get_visit_date(unique_number)
        if not visit_date:
            return None

        heritage = self._heritage_manager.get_by_id(unique_number)
        return HeritageVisit(
            unique_number=unique_number,
            visit_date=visit_date,
            heritage=heritage
        )

    def get_all_visits(self) -> List[HeritageVisit]:
        """获取所有访问记录"""
        visits = self._visit_db.get_all_visits()
        results = []
        for v in visits:
            heritage = self._heritage_manager.get_by_id(v['unique_number'])
            results.append(HeritageVisit(
                unique_number=v['unique_number'],
                visit_date=v['visit_date'],
                heritage=heritage
            ))
        return results

    def is_visited(self, unique_number: int) -> bool:
        """判断是否已访问"""
        return self._visit_db.is_visited(unique_number)
