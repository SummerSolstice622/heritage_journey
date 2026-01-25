"""
遗产统计服务
职责：封装遗产统计相关的业务逻辑
"""
from typing import Any, Dict, List

from .query import HeritageQueryService


class HeritageStatsService:
    """
    遗产统计服务

    职责：
    - 基础统计（总数、已访问、国家数等）
    - 国家维度统计
    - 按类别统计
    """

    def __init__(self, query_service: HeritageQueryService):
        self._query = query_service

    def get_stats(self) -> Dict[str, Any]:
        """获取基础统计信息"""
        all_sites = self._query.get_all()
        total = len(all_sites)
        visited = sum(1 for s in all_sites if self._query._is_visited(s.unique_number))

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

    def get_country_stats(self) -> List[Dict[str, Any]]:
        """
        获取按国家统计的遗产数据
        
        Returns:
            按国家统计的遗产列表
        """
        all_sites = self._query.get_all()
        
        # 按国家分组统计
        country_stats: Dict[str, Dict[str, Any]] = {}
        
        for site in all_sites:
            # 处理跨国遗产：每个国家都计入
            countries = site.countries if site.countries else [site.country_zh or site.country_en]
            is_visited = self._query._is_visited(site.unique_number)
            
            for country in countries:
                if not country:
                    continue
                    
                if country not in country_stats:
                    country_stats[country] = {
                        'country': country,
                        'total': 0,
                        'cultural': 0,
                        'natural': 0,
                        'mixed': 0,
                        'danger': 0,
                        'transboundary': 0,
                        'visited': 0,
                    }
                
                stats = country_stats[country]
                stats['total'] += 1
                
                # 按类别统计
                if site.category == 'C':
                    stats['cultural'] += 1
                elif site.category == 'N':
                    stats['natural'] += 1
                elif site.category == 'M':
                    stats['mixed'] += 1
                
                # 濒危统计
                if site.danger == 1:
                    stats['danger'] += 1
                
                # 跨国统计
                if site.is_transboundary:
                    stats['transboundary'] += 1
                
                # 已访问统计
                if is_visited:
                    stats['visited'] += 1
        
        # 计算访问百分比
        result = []
        for stats in country_stats.values():
            stats['visited_percent'] = round(
                stats['visited'] / stats['total'] * 100, 2
            ) if stats['total'] > 0 else 0
            result.append(stats)
        
        # 按总数倒序排列
        result.sort(key=lambda x: x['total'], reverse=True)
        
        return result
