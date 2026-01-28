"""
遗产统计服务
职责：封装遗产统计相关的业务逻辑
"""
from typing import Any, Dict, List

from .query import HeritageQueryService
from .continent import get_continent_service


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
                elif site.category in ('M', 'C/N'):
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

    def get_visit_stats_by_year(self) -> List[Dict[str, Any]]:
        """
        获取按年份统计的到访数据
        
        Returns:
            按年份统计的到访列表，包括每年的到访总数和分类统计
        """
        all_sites = self._query.get_all()
        
        # 按年份分组统计
        year_stats: Dict[str, Dict[str, Any]] = {}
        
        for site in all_sites:
            visit_date = self._query._get_visit_date(site.unique_number)
            if not visit_date:
                continue
            
            # 提取年份
            year = visit_date[:4] if len(visit_date) >= 4 else None
            if not year:
                continue
            
            if year not in year_stats:
                year_stats[year] = {
                    'year': year,
                    'total': 0,
                    'cultural': 0,
                    'natural': 0,
                    'mixed': 0,
                }
            
            stats = year_stats[year]
            stats['total'] += 1
            
            # 按类别统计
            if site.category == 'C':
                stats['cultural'] += 1
            elif site.category == 'N':
                stats['natural'] += 1
            elif site.category in ('M', 'C/N'):
                stats['mixed'] += 1
        
        # 转为列表并按年份排序
        result = list(year_stats.values())
        result.sort(key=lambda x: x['year'])
        
        # 计算累计值
        cumulative = {
            'total': 0,
            'cultural': 0,
            'natural': 0,
            'mixed': 0,
        }
        
        for item in result:
            cumulative['total'] += item['total']
            cumulative['cultural'] += item['cultural']
            cumulative['natural'] += item['natural']
            cumulative['mixed'] += item['mixed']
            
            item['cumulative_total'] = cumulative['total']
            item['cumulative_cultural'] = cumulative['cultural']
            item['cumulative_natural'] = cumulative['natural']
            item['cumulative_mixed'] = cumulative['mixed']
        
        return result

    async def get_continent_stats(self, visited_only: bool = False) -> List[Dict[str, Any]]:
        """
        获取按洲统计的遗产数据
        
        Args:
            visited_only: 是否只统计已到访的遗产
            
        Returns:
            按洲统计的遗产列表
        """
        all_sites = self._query.get_all()
        continent_service = get_continent_service()
        
        # 收集所有英文国家名（直接用英文名调用API更准确）
        all_countries_en = set()
        for site in all_sites:
            if site.country_en:
                # 处理跨国遗产：用逗号分隔的多个国家
                for c in site.country_en.split(','):
                    c = c.strip()
                    if c:
                        all_countries_en.add(c)
        
        # 获取所有国家的洲信息（使用英文名）
        country_to_continent = await continent_service.get_continents_batch(list(all_countries_en))
        
        # 按洲分组统计
        continent_stats: Dict[str, Dict[str, Any]] = {}
        
        for site in all_sites:
            is_visited = self._query._is_visited(site.unique_number)
            
            # 如果只统计已到访的，跳过未到访的
            if visited_only and not is_visited:
                continue
            
            # 使用英文国家名获取洲（取第一个国家）
            continent = None
            if site.country_en:
                for c in site.country_en.split(','):
                    c = c.strip()
                    if c and c in country_to_continent:
                        continent = country_to_continent[c]
                        break
            
            if not continent:
                continue  # 跳过没有洲信息的遗产

            if continent not in continent_stats:
                continent_stats[continent] = {
                    'continent': continent,
                    'total': 0,
                    'cultural': 0,
                    'natural': 0,
                    'mixed': 0,
                    'visited': 0,
                }
            
            stats = continent_stats[continent]
            stats['total'] += 1
            
            # 按类别统计
            if site.category == 'C':
                stats['cultural'] += 1
            elif site.category == 'N':
                stats['natural'] += 1
            elif site.category in ('M', 'C/N'):
                stats['mixed'] += 1
            
            # 已访问统计
            if is_visited:
                stats['visited'] += 1
        
        # 计算访问百分比
        result = []
        for stats in continent_stats.values():
            # 过滤掉空洲名
            if not stats.get('continent') or not stats['continent'].strip():
                continue
            stats['visited_percent'] = round(
                stats['visited'] / stats['total'] * 100, 2
            ) if stats['total'] > 0 else 0
            result.append(stats)
        
        # 按总数倒序排列
        result.sort(key=lambda x: x['total'], reverse=True)
        
        return result
