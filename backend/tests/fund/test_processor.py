"""
基金处理器单元测试
"""
from datetime import datetime, timedelta

import pytest


class TestFundProcessor:
    """基金处理器测试"""

    def test_calculate_return(self):
        """测试计算收益率"""
        from backend.fund.processor import FundProcessor

        # 正收益
        result = FundProcessor.calculate_return(1.5, 1.0)
        assert result == 50.0

        # 负收益
        result = FundProcessor.calculate_return(0.8, 1.0)
        assert result == -20.0

        # 零收益
        result = FundProcessor.calculate_return(1.0, 1.0)
        assert result == 0.0

        # 除以零
        result = FundProcessor.calculate_return(1.5, 0)
        assert result == 0.0

    def test_calculate_returns_by_period(self):
        """测试计算各时间段收益率"""
        from backend.fund.processor import FundProcessor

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
        from backend.fund.processor import FundProcessor

        records = [
            {"date": "2024-01-01", "nav": 1.0, "acc_nav": 1.0},
            {"date": "2024-01-02", "nav": 1.01, "acc_nav": 1.01},
            {"date": "2024-01-03", "nav": 1.005, "acc_nav": 1.005},
        ]

        result = FundProcessor.process_nav_records(records)

        assert len(result) == 3
        assert result[0]["daily_growth"] is None  # 第一条没有日增长率
        assert result[1]["daily_growth"] == 1.0  # (1.01 - 1.0) / 1.0 * 100
        assert result[2]["daily_growth"] == -0.495  # (1.005 - 1.01) / 1.01 * 100

    def test_aggregate_fund_stats(self):
        """测试聚合基金统计"""
        from backend.fund.processor import FundProcessor

        funds = [
            {"code": "1", "name": "基金1", "fund_type": "ETF", "category": "A"},
            {"code": "2", "name": "基金2", "fund_type": "ETF", "category": "C"},
            {"code": "3", "name": "基金3", "fund_type": "LOF", "category": "A"},
        ]

        result = FundProcessor.aggregate_fund_stats(funds)

        assert result["total"] == 3
        assert result["by_type"]["ETF"] == 2
        assert result["by_type"]["LOF"] == 1
        assert result["by_category"]["A"] == 2
        assert result["by_category"]["C"] == 1

    def test_sort_funds_by_name(self):
        """测试按名称排序基金"""
        from backend.fund.processor import FundProcessor

        funds = [
            {"code": "1", "name": "基金C"},
            {"code": "2", "name": "基金A"},
            {"code": "3", "name": "基金B"},
        ]

        result = FundProcessor.sort_funds(funds, sort_by="name", ascending=True)

        assert result[0]["name"] == "基金A"
        assert result[1]["name"] == "基金B"
        assert result[2]["name"] == "基金C"

    def test_sort_funds_by_return(self):
        """测试按收益率排序基金 - 使用正确的 returns 数据结构"""
        from backend.fund.processor import FundProcessor

        # 使用与 processor 返回一致的数据结构
        funds = [
            {"code": "1", "name": "基金A", "returns": {"1Y": {"return": 10}}},
            {"code": "2", "name": "基金B", "returns": {"1Y": {"return": 5}}},
            {"code": "3", "name": "基金C", "returns": {"1Y": {"return": 15}}},
        ]

        # 降序
        result = FundProcessor.sort_funds(funds, sort_by="return_1y", ascending=False)

        assert result[0]["code"] == "3"
        assert result[1]["code"] == "1"
        assert result[2]["code"] == "2"

    def test_format_number(self):
        """测试格式化数字"""
        from backend.fund.processor import FundProcessor

        assert FundProcessor.format_number(1.234567) == "1.23"
        assert FundProcessor.format_number(1.2, decimals=4) == "1.2000"
        assert FundProcessor.format_number(None) == "-"


class TestFundReturnsCalculator:
    """基金收益计算器测试"""

    def test_period_mapping(self):
        """测试时间段映射"""
        from backend.fund.processor import FundReturnsCalculator

        assert FundReturnsCalculator.PERIODS["1Y"] == ("近1年", 365)
        assert FundReturnsCalculator.PERIODS["6M"] == ("近6月", 180)
        assert FundReturnsCalculator.PERIODS["3M"] == ("近3月", 90)
        assert FundReturnsCalculator.PERIODS["1M"] == ("近1月", 30)

    def test_calculate_all_periods_empty(self):
        """测试空数据计算"""
        from backend.fund.processor import FundReturnsCalculator

        result = FundReturnsCalculator.calculate_all_periods([])

        assert result == {}

    def test_calculate_all_periods(self):
        """测试计算所有时间段收益"""
        from backend.fund.processor import FundReturnsCalculator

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
        assert len(result) > 0, f"Expected results but got empty dict"

        # 验证各时间段数据
        for period, data in result.items():
            assert "label" in data
            assert "return" in data
            assert "start_date" in data
            assert "start_nav" in data
            assert "end_date" in data
            assert "end_nav" in data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
