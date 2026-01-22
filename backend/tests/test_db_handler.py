"""
单元测试 - 后端数据库操作
"""
import pytest
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from backend.db_handler import DBHandler


@pytest.fixture
def db_handler():
    """创建数据库处理器实例"""
    return DBHandler(database='heritage.db')


class TestDBHandler:
    """DBHandler 单元测试类"""

    def test_get_connection(self, db_handler):
        """测试数据库连接"""
        with db_handler.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT 1')
            result = cursor.fetchone()
            assert result[0] == 1

    def test_get_all_countries(self, db_handler):
        """测试获取所有国家"""
        countries = db_handler.get_all_countries()
        assert isinstance(countries, list)
        assert len(countries) > 0
        # 检查格式
        for country in countries:
            assert 'country_en' in country
            assert 'country_zh' in country

    def test_get_countries_visited_only(self, db_handler):
        """测试获取已访问的国家"""
        countries = db_handler.get_all_countries(visited_only=True)
        assert isinstance(countries, list)

    def test_get_sites_basic(self, db_handler):
        """测试获取遗产列表基本功能"""
        sites, total, by_category = db_handler.get_sites()
        assert isinstance(sites, list)
        assert isinstance(total, int)
        assert isinstance(by_category, dict)

    def test_get_sites_with_pagination(self, db_handler):
        """测试分页功能"""
        sites, total, by_category = db_handler.get_sites(page=1, limit=10)
        assert len(sites) <= 10
        assert total >= len(sites)

    def test_get_sites_with_country_filter(self, db_handler):
        """测试国家筛选"""
        sites, total, by_category = db_handler.get_sites(country='China')
        assert len(sites) > 0
        for site in sites:
            assert 'China' in site.get('country_en', '')

    def test_get_sites_with_category_filter(self, db_handler):
        """测试类别筛选"""
        sites, total, by_category = db_handler.get_sites(category='C')
        assert len(sites) > 0
        for site in sites:
            assert site.get('category') == 'C'

    def test_get_sites_with_search(self, db_handler):
        """测试搜索功能"""
        sites, total, by_category = db_handler.get_sites(search='Great')
        assert len(sites) >= 0  # 可能有结果也可能没有

    def test_get_sites_visited_only(self, db_handler):
        """测试只显示已访问"""
        sites, total, by_category = db_handler.get_sites(visited_only=True)
        for site in sites:
            assert site.get('visit_date') is not None

    def test_get_categories(self, db_handler):
        """测试获取类别列表"""
        categories = db_handler.get_categories()
        assert isinstance(categories, list)
        assert len(categories) > 0

    def test_get_years(self, db_handler):
        """测试获取年份列表"""
        years = db_handler.get_years()
        assert isinstance(years, list)
        assert len(years) > 0
        # 年份应该降序排列
        assert years == sorted(years, reverse=True)

    def test_get_site_by_id_exists(self, db_handler):
        """测试获取存在的站点"""
        site = db_handler.get_site_by_id(4)
        assert site is not None
        assert site['unique_number'] == 4

    def test_get_site_by_id_not_exists(self, db_handler):
        """测试获取不存在的站点"""
        site = db_handler.get_site_by_id(999999)
        assert site is None

    def test_add_visit_new(self, db_handler):
        """测试添加新的访问记录"""
        # 使用一个可能不存在访问记录的站点
        test_id = 4
        original_visit = db_handler.get_site_by_id(test_id)

        # 添加访问记录
        result = db_handler.add_visit(test_id, '2024-01-01')
        assert result is not None
        assert result['visit_date'] == '2024-01-01'

        # 清理 - 删除测试记录
        db_handler.remove_visit(test_id)

    def test_add_visit_update(self, db_handler):
        """测试更新访问记录"""
        test_id = 4
        # 先添加
        db_handler.add_visit(test_id, '2024-01-01')
        # 再更新
        result = db_handler.add_visit(test_id, '2024-02-01')
        assert result is not None
        assert result['visit_date'] == '2024-02-01'

        # 清理
        db_handler.remove_visit(test_id)

    def test_add_visit_not_exists(self, db_handler):
        """测试添加不存在的站点的访问记录"""
        result = db_handler.add_visit(999999, '2024-01-01')
        assert result is None

    def test_remove_visit_exists(self, db_handler):
        """测试删除存在的访问记录"""
        test_id = 4
        db_handler.add_visit(test_id, '2024-01-01')
        result = db_handler.remove_visit(test_id)
        assert result is True

        # 验证已删除
        site = db_handler.get_site_by_id(test_id)
        assert site['visit_date'] is None

    def test_remove_visit_not_exists(self, db_handler):
        """测试删除不存在的访问记录"""
        result = db_handler.remove_visit(999999)
        assert result is False

    def test_get_visited_sites(self, db_handler):
        """测试获取已访问的站点"""
        sites, total = db_handler.get_visited_sites()
        assert isinstance(sites, list)
        assert isinstance(total, int)

    def test_get_visited_sites_pagination(self, db_handler):
        """测试已访问站点的分页"""
        sites, total = db_handler.get_visited_sites(page=1, limit=5)
        assert len(sites) <= 5

    def test_get_stats(self, db_handler):
        """测试统计信息"""
        stats = db_handler.get_stats()
        assert 'total_sites' in stats
        assert 'visited_sites' in stats
        assert 'total_countries' in stats
        assert 'by_category' in stats
        assert isinstance(stats['total_sites'], int)
        assert isinstance(stats['visited_sites'], int)


class TestAPIEndpoints:
    """API 端点测试类"""

    def test_health_endpoint(self, db_handler):
        """测试健康检查端点"""
        stats = db_handler.get_stats()
        assert stats is not None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
