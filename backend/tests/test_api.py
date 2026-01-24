"""
FastAPI 端点测试
"""

import os
import sys

import pytest

# 添加项目根目录到路径
sys.path.insert(
    0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
)

from fastapi.testclient import TestClient

from backend.db.sqlite_db import SQLiteHeritageDB, SQLiteVisitDB
from backend.main import app, container


@pytest.fixture(scope="module")
def client():
    """创建测试客户端并初始化容器"""
    # 初始化容器（会自动加载缓存）
    container.initialize()
    return TestClient(app)


class TestHealthEndpoint:
    """健康检查端点测试"""

    def test_health_check(self, client):
        """测试健康检查端点"""
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"


class TestSitesEndpoints:
    """遗产列表端点测试"""

    def test_get_sites_basic(self, client):
        """测试获取遗产列表基本功能"""
        response = client.get("/api/sites")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "data" in data
        assert "pagination" in data
        assert "by_category" in data
        assert isinstance(data["data"], list)

    def test_get_sites_with_pagination(self, client):
        """测试分页功能"""
        response = client.get("/api/sites?page=1&limit=5")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) <= 5
        assert data["pagination"]["page"] == 1
        assert data["pagination"]["limit"] == 5

    def test_get_sites_with_country_filter(self, client):
        """测试国家筛选"""
        response = client.get("/api/sites?country=China")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        for site in data["data"]:
            assert "China" in site.get("country_en", "")

    def test_get_sites_with_category_filter(self, client):
        """测试类别筛选"""
        response = client.get("/api/sites?category=C")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        for site in data["data"]:
            assert site.get("category") == "C"

    def test_get_sites_with_search(self, client):
        """测试搜索功能"""
        response = client.get("/api/sites?search=Great")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True

    def test_get_sites_visited_only(self, client):
        """测试只显示已访问"""
        response = client.get("/api/sites?visited=true")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        for site in data["data"]:
            assert site.get("visit_date") is not None


class TestCountriesEndpoint:
    """国家列表端点测试"""

    def test_get_countries_basic(self, client):
        """测试获取国家列表"""
        response = client.get("/api/countries")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert isinstance(data["data"], list)

    def test_get_countries_visited_only(self, client):
        """测试只显示已访问的国家"""
        response = client.get("/api/countries?visited=true")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True


class TestCategoriesEndpoint:
    """类别列表端点测试"""

    def test_get_categories_basic(self, client):
        """测试获取类别列表"""
        response = client.get("/api/categories")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert isinstance(data["data"], list)
        assert len(data["data"]) > 0

    def test_get_categories_with_country(self, client):
        """测试按国家筛选类别"""
        response = client.get("/api/categories?country=China")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True


class TestYearsEndpoint:
    """年份列表端点测试"""

    def test_get_years_basic(self, client):
        """测试获取年份列表"""
        response = client.get("/api/years")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert isinstance(data["data"], list)
        assert len(data["data"]) > 0

    def test_get_years_with_filters(self, client):
        """测试带筛选条件的年份列表"""
        response = client.get("/api/years?country=China&category=C")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True


class TestVisitEndpoints:
    """访问记录端点测试"""

    def test_get_visit_exists(self, client):
        """测试获取存在的访问记录"""
        # 先添加一个访问记录
        client.post("/api/sites/4/visit", json={"visit_date": "2024-12-01"})
        response = client.get("/api/sites/4/visit")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "visit_date" in data

    def test_get_visit_not_exists(self, client):
        """测试获取不存在的访问记录"""
        response = client.get("/api/sites/999999/visit")
        assert response.status_code == 404

    def test_add_visit_new(self, client):
        """测试添加新的访问记录"""
        response = client.post("/api/sites/4/visit", json={"visit_date": "2024-12-01"})
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert data["visit_date"] == "2024-12-01"

    def test_add_visit_not_exists(self, client):
        """测试添加不存在的站点的访问记录"""
        response = client.post(
            "/api/sites/999999/visit", json={"visit_date": "2024-12-01"}
        )
        assert response.status_code == 404

    def test_remove_visit_exists(self, client):
        """测试删除存在的访问记录"""
        # 先添加
        client.post("/api/sites/4/visit", json={"visit_date": "2024-12-01"})
        # 再删除
        response = client.delete("/api/sites/4/visit")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True

    def test_remove_visit_not_exists(self, client):
        """测试删除不存在的访问记录"""
        response = client.delete("/api/sites/999999/visit")
        assert response.status_code == 404


class TestVisitedSitesEndpoint:
    """已访问站点端点测试"""

    def test_get_visited_sites_basic(self, client):
        """测试获取已访问的站点"""
        response = client.get("/api/visited")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "data" in data
        assert "pagination" in data

    def test_get_visited_sites_pagination(self, client):
        """测试已访问站点的分页"""
        response = client.get("/api/visited?page=1&limit=5")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) <= 5


class TestStatsEndpoint:
    """统计信息端点测试"""

    def test_get_stats_basic(self, client):
        """测试获取统计信息"""
        response = client.get("/api/stats")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "data" in data
        stats = data["data"]
        assert "total_heritage_sites" in stats
        assert "visited_heritage_sites" in stats
        assert "total_countries" in stats
        assert "by_category" in stats


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
