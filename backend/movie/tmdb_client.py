"""
TMDB API 客户端
"""
import os
import sys
from typing import Dict, Any, List, Optional
from datetime import datetime

import httpx

# 添加 backend 路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dotenv import load_dotenv

load_dotenv()


class TMDBClient:
    """TMDB API 客户端"""

    BASE_URL = "https://api.tmdb.org/3"

    def __init__(self):
        self.api_key = os.getenv("TMDB_KEY", "")
        self.read_token = os.getenv("TMDB_READ_TOKEN", "")
        self.client = httpx.AsyncClient(timeout=30.0)

    async def close(self):
        """关闭客户端"""
        await self.client.aclose()

    def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        return {
            "Authorization": f"Bearer {self.read_token}",
            "Content-Type": "application/json",
        }

    async def _get(self, url: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """GET 请求"""
        response = await self.client.get(url, headers=self._get_headers(), params=params)
        response.raise_for_status()
        return response.json()

    async def get_movie_detail(self, movie_id: int, language: str = "zh-CN") -> Dict[str, Any]:
        """获取电影详情"""
        url = f"{self.BASE_URL}/movie/{movie_id}"
        params = {"language": language}
        return await self._get(url, params)

    async def search_movies(
        self,
        query: str,
        language: str = "zh-CN",
        page: int = 1,
        include_adult: bool = False,
    ) -> List[Dict[str, Any]]:
        """搜索电影"""
        url = f"{self.BASE_URL}/search/movie"
        params = {
            "query": query,
            "language": language,
            "page": page,
            "include_adult": include_adult,
        }
        data = await self._get(url, params)
        return data.get("results", [])

    async def get_popular_movies(
        self, language: str = "zh-CN", page: int = 1, region: str = "US"
    ) -> List[Dict[str, Any]]:
        """获取热门电影"""
        url = f"{self.BASE_URL}/movie/popular"
        params = {"language": language, "page": page, "region": region}
        data = await self._get(url, params)
        return data.get("results", [])

    async def get_top_rated_movies(
        self, language: str = "zh-CN", page: int = 1, region: str = "US"
    ) -> List[Dict[str, Any]]:
        """获取高分电影"""
        url = f"{self.BASE_URL}/movie/top_rated"
        params = {"language": language, "page": page, "region": region}
        data = await self._get(url, params)
        return data.get("results", [])

    async def get_now_playing_movies(
        self, language: str = "zh-CN", page: int = 1, region: str = "US"
    ) -> List[Dict[str, Any]]:
        """获取正在上映的电影"""
        url = f"{self.BASE_URL}/movie/now_playing"
        params = {"language": language, "page": page, "region": region}
        data = await self._get(url, params)
        return data.get("results", [])

    async def get_upcoming_movies(
        self, language: str = "zh-CN", page: int = 1, region: str = "US"
    ) -> List[Dict[str, Any]]:
        """获取即将上映的电影"""
        url = f"{self.BASE_URL}/movie/upcoming"
        params = {"language": language, "page": page, "region": region}
        data = await self._get(url, params)
        return data.get("results", [])

    async def get_movie_recommendations(
        self, movie_id: int, language: str = "zh-CN"
    ) -> List[Dict[str, Any]]:
        """获取电影推荐"""
        url = f"{self.BASE_URL}/movie/{movie_id}/recommendations"
        params = {"language": language}
        data = await self._get(url, params)
        return data.get("results", [])

    async def get_similar_movies(
        self, movie_id: int, language: str = "zh-CN"
    ) -> List[Dict[str, Any]]:
        """获取相似电影"""
        url = f"{self.BASE_URL}/movie/{movie_id}/similar"
        params = {"language": language}
        data = await self._get(url, params)
        return data.get("results", [])

    async def discover_movies(
        self,
        language: str = "zh-CN",
        page: int = 1,
        sort_by: str = "popularity.desc",
        with_genres: str = None,
        primary_release_year: int = None,
        vote_average_gte: float = None,
        vote_count_gte: int = None,
    ) -> List[Dict[str, Any]]:
        """发现电影（高级搜索）"""
        url = f"{self.BASE_URL}/discover/movie"
        params = {
            "language": language,
            "page": page,
            "sort_by": sort_by,
        }
        if with_genres:
            params["with_genres"] = with_genres
        if primary_release_year:
            params["primary_release_year"] = primary_release_year
        if vote_average_gte:
            params["vote_average.gte"] = vote_average_gte
        if vote_count_gte:
            params["vote_count.gte"] = vote_count_gte

        data = await self._get(url, params)
        return data.get("results", [])

    def get_image_url(self, path: str, size: str = "w500") -> str:
        """获取图片 URL"""
        if not path:
            return ""
        return f"https://image.tmdb.org/t/p/{size}{path}"


# 单例实例
_tmdb_client: Optional[TMDBClient] = None


def get_tmdb_client() -> TMDBClient:
    """获取 TMDB 客户端单例"""
    global _tmdb_client
    if _tmdb_client is None:
        _tmdb_client = TMDBClient()
    return _tmdb_client
