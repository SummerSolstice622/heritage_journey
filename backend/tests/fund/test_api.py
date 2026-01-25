"""
基金 API 测试
"""
import asyncio
from unittest.mock import AsyncMock, patch

import pytest


# 测试夹具
@pytest.fixture
def event_loop():
    """创建事件循环"""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def fund_manager():
    """创建基金管理器"""
    from ..manager import FundManager
    manager = FundManager()
    await manager.initialize()
    return manager


class TestFundManager:
    """基金管理器测试"""

    @pytest.mark.asyncio
    async def test_get_funds(self, fund_manager):
        """测试获取基金列表"""
        result = await fund_manager.get_funds()

        assert result["pagination"]["total"] > 0
        assert len(result["funds"]) > 0
        assert "pagination" in result
        assert "stats" in result

    @pytest.mark.asyncio
    async def test_get_funds_with_filter(self, fund_manager):
        """测试带筛选条件获取基金"""
        # 按基金类型筛选
        result = await fund_manager.get_funds(fund_type="ETF")

        for fund in result["funds"]:
            assert fund["fund_type"] == "ETF"

    @pytest.mark.asyncio
    async def test_get_funds_with_search(self, fund_manager):
        """测试搜索基金"""
        result = await fund_manager.get_funds(search="纳斯达克")

        for fund in result["funds"]:
            assert "纳斯达克" in fund["name"]

    @pytest.mark.asyncio
    async def test_get_fund_nav(self, fund_manager):
        """测试获取基金净值"""
        result = await fund_manager.get_fund_nav("513300")

        assert result["success"]
        assert result["code"] == "513300"
        assert len(result["nav_records"]) > 0
        assert "returns" in result

    @pytest.mark.asyncio
    async def test_get_fund_returns(self, fund_manager):
        """测试获取基金收益率"""
        result = await fund_manager.get_fund_nav("513300")

        assert result["success"]
        returns = result.get("returns", {})
        # 检查各时间段收益率
        for period in ["1Y", "6M", "3M", "1M"]:
            if period in returns:
                assert "return" in returns[period]

    @pytest.mark.asyncio
    async def test_get_filter_options(self, fund_manager):
        """测试获取筛选选项"""
        options = await fund_manager.get_filter_options()

        assert "indices" in options
        assert "fund_types" in options
        assert "categories" in options

    @pytest.mark.asyncio
    async def test_get_stats(self, fund_manager):
        """测试获取统计信息"""
        stats = await fund_manager.get_stats()

        assert "total_funds" in stats
        assert "by_type" in stats
        assert "by_index" in stats


class TestFundProcessor:
    """基金处理器测试"""

    def test_calculate_return(self):
        """测试计算收益率"""
        from ..processor import FundProcessor

        # 正收益
        result = FundProcessor.calculate_return(1.5, 1.0)
        assert result == 50.0

        # 负收益
        result = FundProcessor.calculate_return(0.8, 1.0)
        assert result == -20.0

        # 零收益
        result = FundProcessor.calculate_return(1.0, 1.0)
        assert result == 0.0

    def test_calculate_returns_by_period(self):
        """测试计算各时间段收益率"""
        from ..processor import FundProcessor

        # 创建测试数据
        records = []
        base_nav = 1.0

        for i in range(400):  # 超过1年的数据
            base_nav *= 1 + (0.001 if i < 200 else -0.0005)
            records.append({
                "date": f"2024-{(i % 12) + 1:02d}-{(i % 28) + 1:02d}",
                "nav": round(base_nav, 4),
            })

        result = FundProcessor.calculate_returns_by_period(
            records, ["1Y", "6M", "3M"]
        )

        assert "1Y" in result
        assert "6M" in result
        assert "3M" in result

    def test_process_nav_records(self):
        """测试处理净值记录"""
        from ..processor import FundProcessor

        records = [
            {"date": "2024-01-01", "nav": 1.0, "acc_nav": 1.0},
            {"date": "2024-01-02", "nav": 1.01, "acc_nav": 1.01},
            {"date": "2024-01-03", "nav": 1.005, "acc_nav": 1.005},
        ]

        result = FundProcessor.process_nav_records(records)

        assert len(result) == 3
        assert result[0]["daily_growth"] is None  # 第一条没有日增长率
        assert result[1]["daily_growth"] == 1.0  # (1.01 - 1.0) / 1.0 * 100

    def test_aggregate_fund_stats(self):
        """测试聚合基金统计"""
        from ..processor import FundProcessor

        funds = [
            {"code": "1", "name": "基金1", "fund_type": "ETF", "category": "A"},
            {"code": "2", "name": "基金2", "fund_type": "ETF", "category": "C"},
            {"code": "3", "name": "基金3", "fund_type": "LOF", "category": "A"},
        ]

        result = FundProcessor.aggregate_fund_stats(funds)

        assert result["total"] == 3
        assert result["by_type"]["ETF"] == 2
        assert result["by_type"]["LOF"] == 1

    def test_sort_funds(self):
        """测试排序基金 - 使用正确的 returns 数据结构"""
        from ..processor import FundProcessor

        # 使用与 processor 返回一致的数据结构
        funds = [
            {"code": "1", "name": "基金A", "returns": {"1Y": {"return": 10}}},
            {"code": "2", "name": "基金B", "returns": {"1Y": {"return": 5}}},
            {"code": "3", "name": "基金C", "returns": {"1Y": {"return": 15}}},
        ]

        # 按收益率降序
        result = FundProcessor.sort_funds(funds, sort_by="return_1y", ascending=False)

        assert result[0]["code"] == "3"
        assert result[1]["code"] == "1"
        assert result[2]["code"] == "2"


class TestFundReturnsCalculator:
    """基金收益计算器测试"""

    def test_calculate_all_periods(self):
        """测试计算所有时间段收益"""
        from ..processor import FundReturnsCalculator

        # 创建测试数据 - 需要包含近1年的数据
        records = []
        base_nav = 1.0

        # 生成从去年到现在的数据
        for i in range(400):
            base_nav *= 1 + 0.001  # 持续上涨
            month = (i % 12) + 1
            day = (i % 28) + 1
            # 模拟历史日期（去年到今年）
            year = 2024 if i < 200 else 2025
            records.append({
                "date": f"{year}-{month:02d}-{day:02d}",
                "nav": round(base_nav, 4),
            })

        result = FundReturnsCalculator.calculate_all_periods(records)

        # 验证有数据返回
        assert len(result) > 0, f"Expected results but got empty dict. Records count: {len(records)}"

        # 如果有数据，验证结构
        for period, data in result.items():
            assert "label" in data, f"Missing 'label' in period {period}"
            assert "return" in data, f"Missing 'return' in period {period}"
            assert "start_date" in data, f"Missing 'start_date' in period {period}"
            assert "end_date" in data, f"Missing 'end_date' in period {period}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
