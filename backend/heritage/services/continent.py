"""
洲际映射服务
通过外部API获取国家所属洲的信息
"""
import aiohttp
import asyncio
from typing import Dict, Optional
import json
import os
import logging
import re

logger = logging.getLogger(__name__)

# 缓存文件路径
CACHE_FILE = os.path.join(os.path.dirname(__file__), 'continent_cache.json')

# 洲名称中英文映射
CONTINENT_NAMES = {
    'Africa': '非洲',
    'Antarctica': '南极洲',
    'Asia': '亚洲',
    'Europe': '欧洲',
    'North America': '北美洲',
    'Oceania': '大洋洲',
    'South America': '南美洲',
}

# 特殊情况：直接映射到洲（用于无法通过API查询的条目）
SPECIAL_CONTINENT_MAPPING = {
    'Jerusalem (Site proposed by Jordan)': '亚洲',
    'Palestine': '亚洲',
    'State of Palestine': '亚洲',
}


class ContinentService:
    """洲际映射服务"""
    
    def __init__(self):
        self._cache: Dict[str, str] = {}
        self._load_cache()
    
    def _load_cache(self):
        """从文件加载缓存"""
        if os.path.exists(CACHE_FILE):
            try:
                with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                    self._cache = json.load(f)
                logger.info(f"Loaded {len(self._cache)} continent mappings from cache")
            except Exception as e:
                logger.error(f"Failed to load continent cache: {e}")
                self._cache = {}
    
    def _save_cache(self):
        """保存缓存到文件"""
        try:
            with open(CACHE_FILE, 'w', encoding='utf-8') as f:
                json.dump(self._cache, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save continent cache: {e}")
    
    async def get_continent(self, country: str) -> Optional[str]:
        """获取国家所属的洲"""
        if not country:
            return None
        
        country = country.strip()
        
        # 检查特殊映射
        if country in SPECIAL_CONTINENT_MAPPING:
            continent = SPECIAL_CONTINENT_MAPPING[country]
            self._cache[country] = continent
            return continent
        
        # 检查缓存
        if country in self._cache:
            return self._cache[country]
        
        # 去掉括号部分，如 "Iran (Islamic Republic of)" -> "Iran"
        clean_country = re.sub(r'\s*\([^)]*\)\s*$', '', country).strip()
        
        # 如果清理后的名称在缓存中
        if clean_country != country and clean_country in self._cache:
            self._cache[country] = self._cache[clean_country]
            return self._cache[country]
        
        # 调用外部API（优先使用清理后的名称）
        continent = await self._fetch_continent_from_api(clean_country)
        
        if continent:
            self._cache[country] = continent
            if clean_country != country:
                self._cache[clean_country] = continent
            self._save_cache()
        
        return continent
    
    async def _fetch_continent_from_api(self, country: str) -> Optional[str]:
        """从restcountries API获取洲信息"""
        import ssl
        import certifi
        
        try:
            url = f"https://restcountries.com/v3.1/name/{country}?fields=continents"
            ssl_context = ssl.create_default_context(cafile=certifi.where())
            connector = aiohttp.TCPConnector(ssl=ssl_context)
            
            async with aiohttp.ClientSession(connector=connector) as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data and len(data) > 0 and 'continents' in data[0]:
                            continent_en = data[0]['continents'][0]
                            return CONTINENT_NAMES.get(continent_en, continent_en)
                    elif response.status == 404:
                        logger.warning(f"Country not found: {country}")
                    else:
                        logger.warning(f"API returned status {response.status} for {country}")
        except asyncio.TimeoutError:
            logger.error(f"Timeout fetching continent for {country}")
        except Exception as e:
            logger.error(f"Error fetching continent for {country}: {e}")
        
        return None
    
    async def get_continents_batch(self, countries: list) -> Dict[str, str]:
        """批量获取多个国家的洲信息（并发请求）"""
        result = {}
        pending_countries = []
        
        for country in countries:
            if country in self._cache:
                result[country] = self._cache[country]
            elif country in SPECIAL_CONTINENT_MAPPING:
                result[country] = SPECIAL_CONTINENT_MAPPING[country]
                self._cache[country] = SPECIAL_CONTINENT_MAPPING[country]
            else:
                pending_countries.append(country)
        
        if pending_countries:
            # 并发获取所有待查询国家的洲信息
            tasks = [self.get_continent(country) for country in pending_countries]
            continents = await asyncio.gather(*tasks, return_exceptions=True)
            
            for country, continent in zip(pending_countries, continents):
                if isinstance(continent, Exception):
                    logger.error(f"Error getting continent for {country}: {continent}")
                    continue
                if continent:
                    result[country] = continent
        
        return result


_continent_service: Optional[ContinentService] = None


def get_continent_service() -> ContinentService:
    """获取洲际映射服务单例"""
    global _continent_service
    if _continent_service is None:
        _continent_service = ContinentService()
    return _continent_service
