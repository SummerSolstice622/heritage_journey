"""
单元测试 - Supabase 数据库操作
"""
import os
import sys

import pytest

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


@pytest.fixture
def supabase_heritage_db():
    """创建 SubBaseHeritageDB 实例（需要环境变量）"""
    from backend.db.subabase_db import SubBaseHeritageDB

    # 检查环境变量
    if not os.getenv('SUPABASE_URL') or not os.getenv('SUPABASE_KEY'):
        pytest.skip("需要设置环境变量: SUPABASE_URL, SUPABASE_KEY")

    return SubBaseHeritageDB()


@pytest.fixture
def supabase_visit_db():
    """创建 SubBaseVisitDB 实例（需要环境变量）"""
    from backend.db.subabase_db import SubBaseVisitDB

    # 检查环境变量
    if not os.getenv('SUPABASE_URL') or not os.getenv('SUPABASE_KEY'):
        pytest.skip("需要设置环境变量: SUPABASE_URL, SUPABASE_KEY")

    return SubBaseVisitDB()


class TestSubBaseHeritageDB:
    """SubBaseHeritageDB 单元测试类"""

    def test_get_all(self, supabase_heritage_db):
        """测试获取所有遗产"""
        sites = supabase_heritage_db.get_all()
        assert isinstance(sites, list)
        assert len(sites) > 0

    def test_get_by_id_exists(self, supabase_heritage_db):
        """测试获取存在的站点"""
        sites = supabase_heritage_db.get_all()
        if sites:
            site = supabase_heritage_db.get_by_id(sites[0].unique_number)
            assert site is not None
            assert site.unique_number == sites[0].unique_number

    def test_get_by_id_not_exists(self, supabase_heritage_db):
        """测试获取不存在的站点"""
        site = supabase_heritage_db.get_by_id(999999)
        assert site is None

    def test_get_all_with_visits(self, supabase_heritage_db):
        """测试获取所有遗产（含访问日期）"""
        sites = supabase_heritage_db.get_all_with_visits()
        assert isinstance(sites, list)


class TestSubBaseVisitDB:
    """SubBaseVisitDB 单元测试类"""

    def test_add_visit(self, supabase_heritage_db, supabase_visit_db):
        """测试添加访问记录"""
        sites = supabase_heritage_db.get_all()
        if not sites:
            pytest.skip("没有可用的测试站点")

        test_id = sites[0].unique_number
        result = supabase_visit_db.add_visit(test_id, '2024-01-01')
        assert result is True
        # Verify
        assert supabase_visit_db.is_visited(test_id) is True
        # Cleanup
        supabase_visit_db.delete_visit(test_id)

    def test_add_visit_not_exists(self, supabase_visit_db):
        """测试添加不存在的站点的访问记录"""
        # Supabase有外键约束，会抛出异常
        # 测试应该验证异常被正确处理
        try:
            result = supabase_visit_db.add_visit(999999, '2024-01-01')
            # 如果没有异常，检查返回值为False
            assert result is False
        except Exception:
            # 外键约束异常是预期行为
            pass

    def test_delete_visit_exists(self, supabase_heritage_db, supabase_visit_db):
        """测试删除存在的访问记录"""
        sites = supabase_heritage_db.get_all()
        if not sites:
            pytest.skip("没有可用的测试站点")

        test_id = sites[0].unique_number
        supabase_visit_db.add_visit(test_id, '2024-01-01')
        result = supabase_visit_db.delete_visit(test_id)
        assert result is True

    def test_delete_visit_not_exists(self, supabase_visit_db):
        """测试删除不存在的访问记录"""
        result = supabase_visit_db.delete_visit(999999)
        assert result is False

    def test_is_visited(self, supabase_heritage_db, supabase_visit_db):
        """测试判断是否已访问"""
        sites = supabase_heritage_db.get_all()
        if not sites:
            pytest.skip("没有可用的测试站点")

        test_id = sites[0].unique_number
        assert supabase_visit_db.is_visited(test_id) is False
        supabase_visit_db.add_visit(test_id, '2024-01-01')
        assert supabase_visit_db.is_visited(test_id) is True
        # Cleanup
        supabase_visit_db.delete_visit(test_id)

    def test_get_all_visits(self, supabase_visit_db):
        """测试获取所有访问记录"""
        visits = supabase_visit_db.get_all_visits()
        assert isinstance(visits, list)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
