"""
基金数据构建器
将 API 返回的原始数据转换为 Fund 对象
"""

import json
import re
from datetime import datetime
from typing import List

from ..utils.index_config import detect_index_name
from .models import Fund, NetWorth


class FundBasicBuilder:
    """
    第一个 Builder
    处理 get_all_funds 返回的单个基金元素
    将逗号分隔的数据解析并计算字段
    """

    def __init__(self, data: tuple):
        """
        初始化，解析 get_all_funds 返回的原始数据

        Args:
            data: (code, name, pinyin_full, pinyin_short, type_) 元组
        """
        self.fund = Fund()
        self._parse_raw_data(data)
        self._calculate_fields()

    def _parse_raw_data(self, data: tuple):
        """解析原始数据"""
        if len(data) >= 5:
            self.fund.code = data[0] or ""
            self.fund.name = data[2] or ""  # 中文名称
            self.fund.pinyin_full = data[4] or ""  # 拼音全称
            self.fund.pinyin_short = data[1] or ""  # 拼音简称
            self.fund.type_ = data[3] or ""  # 基金类型，如 "指数型-海外股票"

    def _calculate_fields(self):
        """计算派生字段"""
        name = self.fund.name
        name_lower = name.lower()
        type_lower = self.fund.type_.lower()

        # 1. 是否 QDII - 检查 name 和 type_ 字段
        self.fund.is_qdii = (
            "qdii" in type_lower or "qdii" in name_lower or "海外" in type_lower
        )

        # 2. 基金类型（场内/场外/LOF/其他）
        if "联接" in name or "link" in name_lower:
            self.fund.fund_type = "场外"
        elif "lof" in name_lower:
            self.fund.fund_type = "LOF"
        elif "etf" in name_lower:
            self.fund.fund_type = "场内"
        elif "指数" in type_lower or "指数" in name:
            self.fund.fund_type = "场外"
        else:
            self.fund.fund_type = "其他"

        # 3. 产品类型（指数型/股票型）
        # 根据名称判断是否为指数基金
        if ("指数" in name) or ("etf" in name_lower) or ("lof" in name_lower):
            self.fund.product_type = "指数型"
        else:
            self.fund.product_type = "股票型"

        # 4. 份额类别 (A/B/C/D/E/F/H/I)
        # 场内基金没有份额类别，统一设为"其他"
        if self.fund.fund_type == "场内":
            self.fund.share_class = "其他"
        elif "(后端)" in name or "后端" in name:
            # 后端收费类
            if "A" in name and "(后端)" in name:
                self.fund.share_class = "A"
            elif "B" in name and "(后端)" in name:
                self.fund.share_class = "B"
            else:
                self.fund.share_class = "A"
        elif self._has_share_class(name, "D"):
            self.fund.share_class = "D"
        elif self._has_share_class(name, "B"):
            self.fund.share_class = "B"
        elif self._has_share_class(name, "F"):
            self.fund.share_class = "F"
        elif self._has_share_class(name, "H"):
            self.fund.share_class = "H"
        elif self._has_share_class(name, "A") or "A1" in name:
            self.fund.share_class = "A"
        elif self._has_share_class(name, "C") or "C2" in name:
            self.fund.share_class = "C"
        elif self._has_share_class(name, "E"):
            self.fund.share_class = "E"
        elif self._has_share_class(name, "I"):
            self.fund.share_class = "I"
        else:
            self.fund.share_class = "A"  # 默认A类

        # 5. 份额货币 (人民币/美元)
        if "美元" in name or "usd" in name_lower or "dollar" in name_lower:
            self.fund.currency = "美元"
        else:
            self.fund.currency = "人民币"  # 默认人民币

        # 6. 跟踪指数（从配置文件匹配）
        self.fund.index_name = detect_index_name(name)

        # 7. 是否联接基金
        self.fund.is_feeder = "联接" in name or "link" in name_lower

    def _has_share_class(self, name: str, class_letter: str) -> bool:
        """
        判断基金名称是否包含特定的份额类别
        支持以下格式：
        - 以字母结尾（如"基金A"）
        - 括号格式（如"(A)"、"（A）"）
        - 类别格式（如"A类"）
        - 紧跟货币类型（如"D人民币"、"A美元"）
        """
        import re

        # 匹配以下模式：
        # 1. 名称以该字母结尾
        # 2. (A) 或 （A）格式
        # 3. A类 格式
        # 4. A人民币、A美元 格式（字母紧跟货币）
        pattern = rf"(?:^|[^A-Za-z]){class_letter}(?:$|[人美]|类|\)|）)"
        return bool(re.search(pattern, name))

    def build(self) -> Fund:
        """返回构建好的 Fund 对象"""
        return self.fund


class FundDetailBuilder:
    """
    第二个 Builder
    处理 get_fund_detail 返回的原始响应文本
    提取基金费率、收益率等详情信息
    """

    def __init__(self, fund: Fund):
        """
        初始化

        Args:
            fund: 已部分构建的 Fund 对象
        """
        self.fund = fund

    def parse(self, text: str) -> Fund:
        """
        解析响应文本，提取详情信息

        Args:
            text: get_fund_detail 返回的原始响应文本

        Returns:
            完善后的 Fund 对象
        """
        # 1. 提取基金名称
        name_match = re.search(r'fS_name\s*=\s*"([^"]+)"', text)
        if name_match:
            self.fund.name = name_match.group(1)

        # 2. 提取基金代码
        code_match = re.search(r'fS_code\s*=\s*"([^"]+)"', text)
        if code_match:
            self.fund.code = code_match.group(1)

        # 3. 提取基金费率 (fund_Rate = 现费率)
        rate_match = re.search(r'fund_Rate\s*=\s*"?([\d.]+)', text)
        if rate_match:
            try:
                self.fund.fund_rate = float(rate_match.group(1)) / 100  # 转换为小数
            except (ValueError, TypeError):
                pass

        # 4. 提取收益率 (syl_1y=近1月, syl_3y=近3月, syl_6y=近6月, syl_1n=近1年)
        return_patterns = [
            ("syl_1n", "return_1y"),  # 近1年
            ("syl_6y", "return_6m"),  # 近6月
            ("syl_3y", "return_3m"),  # 近3月
            ("syl_1y", "return_1m"),  # 近1月
        ]

        for pattern, attr in return_patterns:
            match = re.search(rf'{pattern}\s*=\s*"([^"]*)"', text)
            if match and match.group(1):
                try:
                    setattr(self.fund, attr, float(match.group(1)))
                except (ValueError, TypeError):
                    pass

        # 5. 提取成立时间 - 优先从净值数据获取（最早净值为1.0的日期）
        # 6. 提取最新净值
        nav_match = re.search(r"Data_netWorthTrend\s*=\s*(\[.*?\]);", text, re.DOTALL)
        if nav_match:
            try:
                nav_data = json.loads(nav_match.group(1))
                if nav_data:
                    # 获取最新净值
                    latest = nav_data[-1]
                    self.fund.last_nav = latest.get("y")
                    self.fund.last_nav_date = datetime.fromtimestamp(
                        latest["x"] / 1000
                    ).strftime("%Y-%m-%d")

                    # 计算近1日收益率
                    if len(nav_data) >= 2:
                        prev = nav_data[-2]
                        latest_nav = latest.get("y")
                        prev_nav = prev.get("y")
                        if latest_nav and prev_nav and prev_nav > 0:
                            self.fund.return_1d = round(
                                (latest_nav - prev_nav) / prev_nav * 100, 2
                            )

                    # 获取成立时间：最早的一条净值数据（通常净值为1.0）
                    first = nav_data[0]
                    self.fund.establish_date = datetime.fromtimestamp(
                        first["x"] / 1000
                    ).strftime("%Y-%m-%d")
            except (json.JSONDecodeError, KeyError, IndexError, TypeError):
                pass

        # 如果没有从净值获取到成立时间，尝试从 fS_date 获取
        if not self.fund.establish_date:
            date_match = re.search(r'fS_date\s*=\s*"([^"]+)"', text)
            if date_match:
                self.fund.establish_date = date_match.group(1)

        return self.fund

    def build(self) -> Fund:
        """返回构建好的 Fund 对象"""
        return self.fund


class NetWorthBuilder:
    """
    第三个 Builder
    处理净值列表的单个元素
    """

    @staticmethod
    def from_dict(data: dict) -> NetWorth:
        """
        从字典创建 NetWorth

        Args:
            data: 净值数据字典

        Returns:
            NetWorth 对象
        """
        return NetWorth.from_dict(data)

    @staticmethod
    def from_api_item(item: dict) -> NetWorth:
        """
        从 API 返回的单个元素创建 NetWorth
        API 返回格式: {"x": timestamp, "y": nav, "equityReturn": pct, ...}

        Args:
            item: API 返回的单个元素

        Returns:
            NetWorth 对象
        """
        date_str = ""
        if "x" in item:
            date_str = datetime.fromtimestamp(item["x"] / 1000).strftime("%Y-%m-%d")

        return NetWorth(
            date=date_str,
            nav=item.get("y", 0.0),
            equity_return=item.get("equityReturn", 0.0),
            unit_money=item.get("unitMoney", 0.0),
        )

    @staticmethod
    def build_list(data: list) -> List[NetWorth]:
        """
        从列表数据批量创建 NetWorth 列表

        Args:
            data: 净值数据列表

        Returns:
            NetWorth 列表
        """
        return [NetWorthBuilder.from_api_item(item) for item in data]
