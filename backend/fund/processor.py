"""
基金数据处理器
对东方财富接口返回的数据进行处理
"""
from datetime import datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, Dict, List, Optional


class FundProcessor:
    """基金数据处理器"""

    @staticmethod
    def calculate_return(
        current_nav: float, start_nav: float
    ) -> float:
        """
        计算收益率

        Args:
            current_nav: 当前净值
            start_nav: 起始净值

        Returns:
            收益率 (百分比)
        """
        if start_nav == 0:
            return 0.0
        return round((current_nav - start_nav) / start_nav * 100, 2)

    @staticmethod
    def calculate_returns_by_period(
        records: List[Dict[str, Any]], periods: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        计算不同时间段的收益率

        Args:
            records: 净值记录列表 (按日期升序排列)
            periods: 时间段列表 ['1Y', '6M', '3M', '1M']

        Returns:
            各时间段收益率字典
        """
        if not records:
            return {}

        if periods is None:
            periods = ["1Y", "6M", "3M", "1M"]

        # 按日期排序 (升序)
        sorted_records = sorted(records, key=lambda x: x.get("date", ""))

        results = {}

        for period in periods:
            days = FundProcessor._period_to_days(period)
            if days:
                return_rate = FundProcessor._calculate_period_return(sorted_records, days)
                results[period] = return_rate

        return results

    @staticmethod
    def _period_to_days(period: str) -> Optional[int]:
        """将时间段转换为天数"""
        period_map = {
            "1Y": 365,
            "6M": 180,
            "3M": 90,
            "1M": 30,
            "YTD": FundProcessor._get_ytd_days(),
        }
        return period_map.get(period.upper())

    @staticmethod
    def _get_ytd_days() -> int:
        """获取年初至今的天数"""
        now = datetime.now()
        start_of_year = datetime(now.year, 1, 1)
        return (now - start_of_year).days + 1

    @staticmethod
    def _calculate_period_return(
        records: List[Dict[str, Any]], days: int
    ) -> Optional[float]:
        """
        计算指定天数的收益率

        Args:
            records: 净值记录列表
            days: 天数

        Returns:
            收益率 (百分比)
        """
        if not records:
            return None

        today = datetime.now()
        cutoff_date = today - timedelta(days=days)

        # 找到 cutoff_date 之后的第一条记录
        start_record = None
        end_record = None

        for record in records:
            record_date_str = record.get("date", "")
            if not record_date_str:
                continue

            try:
                record_date = datetime.strptime(record_date_str, "%Y-%m-%d")
            except ValueError:
                try:
                    record_date = datetime.strptime(record_date_str, "%Y/%m/%d")
                except ValueError:
                    continue

            if start_record is None and record_date >= cutoff_date:
                start_record = record

            end_record = record

        if start_record is None or end_record is None:
            return None

        start_nav = float(start_record.get("nav", 0))
        end_nav = float(end_record.get("nav", 0))

        if start_nav == 0:
            return None

        return round((end_nav - start_nav) / start_nav * 100, 2)

    @staticmethod
    def process_nav_records(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        处理净值记录，添加计算字段

        Args:
            records: 原始净值记录

        Returns:
            处理后的净值记录
        """
        processed = []

        for i, record in enumerate(records):
            nav = float(record.get("nav", 0) or 0)
            acc_nav = float(record.get("acc_nav", 0) or 0)
            date = record.get("date", "")

            # 计算日增长率
            daily_growth = None
            if i > 0:
                prev_nav = float(processed[i - 1].get("nav", 0)) if processed else 0
                if prev_nav > 0:
                    daily_growth = round((nav - prev_nav) / prev_nav * 100, 4)

            processed_record = {
                "date": date,
                "nav": nav,
                "acc_nav": acc_nav,
                "daily_growth": daily_growth,
                "index": i + 1,
            }

            processed.append(processed_record)

        return processed

    @staticmethod
    def aggregate_fund_stats(funds: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        聚合基金统计数据

        Args:
            funds: 基金列表

        Returns:
            统计信息
        """
        if not funds:
            return {
                "total": 0,
                "by_type": {},
                "by_category": {},
            }

        by_type = {}
        by_category = {}

        for fund in funds:
            fund_type = fund.get("fund_type", "未知")
            category = fund.get("category", "未知")

            by_type[fund_type] = by_type.get(fund_type, 0) + 1
            by_category[category] = by_category.get(category, 0) + 1

        return {
            "total": len(funds),
            "by_type": by_type,
            "by_category": by_category,
        }

    @staticmethod
    def _get_return_value(returns: Dict[str, Any], period: str) -> float:
        """
        从 returns 字典中获取收益率值

        Args:
            returns: 收益率字典
            period: 时间段

        Returns:
            收益率值，默认为 0
        """
        return_data = returns.get(period, {})
        if isinstance(return_data, dict):
            return return_data.get("return", 0) or 0
        return return_data or 0

    @staticmethod
    def sort_funds(
        funds: List[Dict[str, Any]], sort_by: str = "name", ascending: bool = True
    ) -> List[Dict[str, Any]]:
        """
        排序基金列表

        Args:
            funds: 基金列表
            sort_by: 排序字段 (name, nav, return_1y, return_6m, etc.)
            ascending: 是否升序

        Returns:
            排序后的基金列表
        """
        reverse = not ascending

        if sort_by.startswith("return_"):
            # 按收益率排序
            period = sort_by.replace("return_", "").upper()  # 转为大写
            return sorted(
                funds,
                key=lambda x: FundProcessor._get_return_value(x.get("returns", {}), period),
                reverse=reverse,
            )
        else:
            # 按普通字段排序
            return sorted(funds, key=lambda x: x.get(sort_by, ""), reverse=reverse)

    @staticmethod
    def format_number(value: float, decimals: int = 2) -> str:
        """
        格式化数字

        Args:
            value: 数值
            decimals: 小数位数

        Returns:
            格式化后的字符串
        """
        if value is None:
            return "-"
        return f"{value:.{decimals}f}"


class FundReturnsCalculator:
    """基金收益计算器"""

    PERIODS = {
        "1Y": ("近1年", 365),
        "6M": ("近6月", 180),
        "3M": ("近3月", 90),
        "1M": ("近1月", 30),
        "YTD": ("年初至今", None),
    }

    @classmethod
    def calculate_all_periods(
        cls, nav_records: List[Dict[str, Any]]
    ) -> Dict[str, Dict[str, Any]]:
        """
        计算所有时间段的收益率

        Args:
            nav_records: 净值记录列表

        Returns:
            各时间段收益率信息
        """
        if not nav_records:
            return {}

        # 按日期排序
        sorted_records = sorted(nav_records, key=lambda x: x.get("date", ""))
        today = datetime.now()

        results = {}

        for period, (label, days) in cls.PERIODS.items():
            if days is None:
                # YTD
                cutoff_date = datetime(today.year, 1, 1)
            else:
                cutoff_date = today - timedelta(days=days)

            # 找到起始和结束的净值
            start_record = None
            end_record = None

            for record in sorted_records:
                record_date_str = record.get("date", "")
                if not record_date_str:
                    continue

                try:
                    record_date = datetime.strptime(record_date_str, "%Y-%m-%d")
                except ValueError:
                    continue

                if start_record is None and record_date >= cutoff_date:
                    start_record = record

                end_record = record

            if start_record and end_record:
                start_nav = float(start_record.get("nav", 0))
                end_nav = float(end_record.get("nav", 0))

                if start_nav > 0:
                    return_rate = round((end_nav - start_nav) / start_nav * 100, 2)

                    results[period] = {
                        "label": label,
                        "return": return_rate,
                        "start_date": start_record.get("date", ""),
                        "start_nav": start_nav,
                        "end_date": end_record.get("date", ""),
                        "end_nav": end_nav,
                    }

        return results
