"""
单元测试 - SQLite 数据库操作
"""

import os
import sys

import pytest

# 添加项目根目录到路径
sys.path.insert(
    0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
)

from backend.db.sqlite_db import SQLiteHeritageDB, SQLiteVisitDB


@pytest.fixture
def heritage_db():
    """创建遗产数据库处理器实例"""
    return SQLiteHeritageDB(
        db_path="/Users/wangchao/Downloads/life_tracker/heritage.db"
    )


@pytest.fixture
def visit_db():
    """创建访问记录数据库处理器实例"""
    return SQLiteVisitDB(db_path="/Users/wangchao/Downloads/life_tracker/heritage.db")


class TestSQLiteHeritageDB:
    """SQLiteHeritageDB 单元测试类"""

    def test_get_all(self, heritage_db):
        """测试获取所有遗产"""
        sites = heritage_db.get_all()
        assert isinstance(sites, list)
        assert len(sites) > 0

    def test_get_by_id_exists(self, heritage_db):
        """测试获取存在的站点"""
        site = heritage_db.get_by_id(4)
        assert site is not None
        assert site.unique_number == 4

    def test_get_by_id_not_exists(self, heritage_db):
        """测试获取不存在的站点"""
        site = heritage_db.get_by_id(999999)
        assert site is None

    def test_insert_and_delete(self, heritage_db):
        """测试插入和删除"""
        from backend.models import WorldHeritage

        test_site = WorldHeritage(
            unique_number=999999,
            name_en="Test Site",
            name_zh="测试站点",
            short_description_en="Test description",
            short_description_zh="测试描述",
            country_en="China",
            country_zh="中国",
            category="C",
            date_inscribed=2024,
        )
        # Insert
        heritage_db.insert(test_site)
        # Verify
        site = heritage_db.get_by_id(999999)
        assert site is not None
        assert site.name_en == "Test Site"
        # Delete
        result = heritage_db.delete(999999)
        assert result is True
        # Verify deleted
        site = heritage_db.get_by_id(999999)
        assert site is None

    def test_get_all_with_visits(self, heritage_db):
        """测试获取所有遗产（含访问日期）"""
        sites = heritage_db.get_all_with_visits()
        assert isinstance(sites, list)
        assert len(sites) > 0


class TestSQLiteVisitDB:
    """SQLiteVisitDB 单元测试类"""

    def test_add_visit(self, visit_db):
        """测试添加访问记录"""
        test_id = 4
        result = visit_db.add_visit(test_id, "2024-01-01")
        assert result is True
        # Verify
        assert visit_db.is_visited(test_id) is True
        date = visit_db.get_visit_date(test_id)
        assert date == "2024-01-01"
        # Cleanup
        visit_db.delete_visit(test_id)

    def test_add_visit_update(self, visit_db):
        """测试更新访问记录"""
        test_id = 4
        visit_db.add_visit(test_id, "2024-01-01")
        result = visit_db.add_visit(test_id, "2024-02-01")
        assert result is True
        date = visit_db.get_visit_date(test_id)
        assert date == "2024-02-01"
        # Cleanup
        visit_db.delete_visit(test_id)

    def test_add_visit_not_exists(self, visit_db):
        """测试添加不存在的站点的访问记录"""
        # SQLite实现不检查遗产是否存在，直接添加访问记录
        # 如果需要在业务层检查，需要使用VisitManager
        result = visit_db.add_visit(999999, "2024-01-01")
        # 验证记录被添加了（虽然遗产不存在）
        assert result is True
        # 清理
        visit_db.delete_visit(999999)

    def test_delete_visit_exists(self, visit_db):
        """测试删除存在的访问记录"""
        test_id = 4
        visit_db.add_visit(test_id, "2024-01-01")
        result = visit_db.delete_visit(test_id)
        assert result is True
        assert visit_db.is_visited(test_id) is False

    def test_delete_visit_not_exists(self, visit_db):
        """测试删除不存在的访问记录"""
        result = visit_db.delete_visit(999999)
        # SQLite实现：没有记录被删除时返回False
        assert result is False

    def test_is_visited(self, visit_db):
        """测试判断是否已访问"""
        test_id = 4
        assert visit_db.is_visited(test_id) is False
        visit_db.add_visit(test_id, "2024-01-01")
        assert visit_db.is_visited(test_id) is True
        # Cleanup
        visit_db.delete_visit(test_id)

    def test_get_visit_date(self, visit_db):
        """测试获取访问日期"""
        test_id = 4
        visit_db.add_visit(test_id, "2024-01-01")
        date = visit_db.get_visit_date(test_id)
        assert date == "2024-01-01"
        # Cleanup
        visit_db.delete_visit(test_id)

    def test_get_all_visits(self, visit_db):
        """测试获取所有访问记录"""
        visits = visit_db.get_all_visits()
        assert isinstance(visits, list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
