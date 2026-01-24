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

from backend.heritage.db.sqlite_db import SQLiteHeritageDB, SQLiteVisitDB, DB_PATH


@pytest.fixture
def heritage_db():
    """创建遗产数据库处理器实例"""
    return SQLiteHeritageDB()


@pytest.fixture
def visit_db():
    """创建访问记录数据库处理器实例"""
    return SQLiteVisitDB()


class TestSQLiteHeritageDB:
    """SQLiteHeritageDB 单元测试类"""

    def test_get_all(self, heritage_db):
        """测试获取所有遗产"""
        sites = heritage_db.get_all()
        assert isinstance(sites, list)
        assert len(sites) > 0


class TestSQLiteVisitDB:
    """SQLiteVisitDB 单元测试类"""

    def test_add_visit(self, visit_db):
        """测试添加访问记录"""
        test_id = 4
        result = visit_db.add_visit(test_id, "2024-01-01")
        assert result is True
        # Verify using get_all_visits
        visits = visit_db.get_all_visits()
        visit_ids = [v['unique_number'] for v in visits]
        assert test_id in visit_ids
        # Cleanup
        visit_db.delete_visit(test_id)

    def test_add_visit_update(self, visit_db):
        """测试更新访问记录"""
        test_id = 4
        visit_db.add_visit(test_id, "2024-01-01")
        result = visit_db.add_visit(test_id, "2024-02-01")
        assert result is True
        # Verify using get_all_visits
        visits = visit_db.get_all_visits()
        visit_dates = {v['unique_number']: v['visit_date'] for v in visits}
        assert visit_dates.get(test_id) == "2024-02-01"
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

    def test_delete_visit_not_exists(self, visit_db):
        """测试删除不存在的访问记录"""
        result = visit_db.delete_visit(999999)
        # SQLite实现：没有记录被删除时返回False
        assert result is False

    def test_get_all_visits(self, visit_db):
        """测试获取所有访问记录"""
        visits = visit_db.get_all_visits()
        assert isinstance(visits, list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
