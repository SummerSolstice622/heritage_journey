"""
基金数据构建器
将 API 返回的原始数据转换为 Fund 对象
"""
import re
from datetime import datetime
from typing import Any, Dict, List

from .models import INDEX_NAME_MAP, Fund, NetWorth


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
            # data[1] is pinyin_short, data[2] is the Chinese name
            self.fund.name = data[2] or data[1] or ""  # Use Chinese name if available
            self.fund.pinyin_full = data[2] or ""
            self.fund.pinyin_short = data[1] or ""
            self.fund.type_ = data[4] or ""  # pinyin type

    def _calculate_fields(self):
        """计算派生字段"""
        name = self.fund.name
        name_lower = name.lower()
        type_lower = self.fund.type_.lower()

        # 1. 是否 QDII - 检查 name 和 type_ 字段
        self.fund.is_qdii = "qdii" in type_lower or "qdii" in name_lower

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
        elif name.endswith("D") or "(D)" in name or "D类" in name:
            self.fund.share_class = "D"
        elif name.endswith("B") or "(B)" in name or "B类" in name:
            self.fund.share_class = "B"
        elif name.endswith("F") or "(F)" in name or "F类" in name:
            self.fund.share_class = "F"
        elif name.endswith("H") or "(H)" in name or "H类" in name:
            self.fund.share_class = "H"
        elif name.endswith("A") or "(A)" in name or "A类" in name or "A1" in name:
            self.fund.share_class = "A"
        elif name.endswith("C") or "(C)" in name or "C类" in name or "C2" in name:
            self.fund.share_class = "C"
        elif name.endswith("E") or "(E)" in name or "E类" in name:
            self.fund.share_class = "E"
        elif name.endswith("I") or "(I)" in name or "I类" in name:
            self.fund.share_class = "I"
        else:
            self.fund.share_class = "A"  # 默认A类

        # 5. 份额货币 (人民币/美元)
        if "美元" in name or "usd" in name_lower or "dollar" in name_lower:
            self.fund.currency = "美元"
        else:
            self.fund.currency = "人民币"  # 默认人民币

        # 6. 跟踪指数
        self._detect_tracking_index()

    def _detect_tracking_index(self):
        """检测跟踪指数"""
        name = self.fund.name
        name_lower = name.lower()

        # 检测标普信息科技 (必须在检测标普500之前)
        if any(kw in name_lower for kw in ["标普信息科技", "sp500 information", "sp500 info"]):
            self.fund.tracking_index = "SPINFO"
            self.fund.index_code = "SPINFO"
            self.fund.index_name = "标普信息科技"
            return

        # 检测标普消费
        if any(kw in name_lower for kw in ["标普消费", "sp500 consumption", "sp500 consumer"]):
            self.fund.tracking_index = "SPCONS"
            self.fund.index_code = "SPCONS"
            self.fund.index_name = "标普消费"
            return

        # 检测标普生物科技
        if "生物" in name or "bio" in name_lower:
            if "标普" in name or "sp" in name_lower:
                self.fund.tracking_index = "SP500BIO"
                self.fund.index_code = "SP500BIO"
                self.fund.index_name = "标普生物科技"
                return

        # 检测标普500
        if any(keyword in name_lower for keyword in ["标普", "sp500", "s&p500", "sp 500"]):
            if "500" in name:
                self.fund.tracking_index = "SP500"
                self.fund.index_code = "SP500"
                self.fund.index_name = "标普500"
            else:
                self.fund.tracking_index = "SP500"
                self.fund.index_code = "SP500"
                self.fund.index_name = "标普500"
            return

        # 检测道琼斯
        if "道琼斯" in name or "dow jones" in name_lower or "dj" in name_lower:
            self.fund.tracking_index = "DJ"
            self.fund.index_code = "DJ"
            self.fund.index_name = "道琼斯"
            return

        # 检测恒生科技 (必须在检测恒生之前)
        if "恒生科技" in name or "hsi tech" in name_lower:
            self.fund.tracking_index = "HSTECH"
            self.fund.index_code = "HSTECH"
            self.fund.index_name = "恒生科技"
            return

        # 检测恒生
        if "恒生" in name or "hsi" in name_lower:
            self.fund.tracking_index = "HSI"
            self.fund.index_code = "HSI"
            self.fund.index_name = "恒生指数"
            return

        # 检测纳斯达克科技 (必须在检测纳斯达克100之前)
        if "纳斯达克科技" in name or "nasdaq tech" in name_lower:
            self.fund.tracking_index = "NASDAQ50"
            self.fund.index_code = "NASDAQ50"
            self.fund.index_name = "纳斯达克科技"
            return

        # 检测纳斯达克
        if "纳斯达克" in name or "nasdaq" in name_lower:
            # 进一步判断是纳斯达克100还是其他
            if "100" in name:
                self.fund.tracking_index = "NASDAQ100"
                self.fund.index_code = "NASDAQ100"
                self.fund.index_name = "纳斯达克100"
            else:
                self.fund.tracking_index = "Other"
                self.fund.index_code = "IXIC"
                self.fund.index_name = "纳斯达克综合指数"
            return

        # 检测美国50 (MSCI USA 50)
        if any(kw in name_lower for kw in ["美国50", "msci usa 50", "msci us50", "msusa50", "msci美国50"]):
            self.fund.tracking_index = "MSUSA50"
            self.fund.index_code = "MSUSA50"
            self.fund.index_name = "美国50"
            return

        # 检测中证
        if "中证" in name:
            if "500" in name:
                self.fund.tracking_index = "000905"
                self.fund.index_code = "000905"
                self.fund.index_name = "中证500"
            elif "300" in name:
                self.fund.tracking_index = "000300"
                self.fund.index_code = "000300"
                self.fund.index_name = "沪深300"
            else:
                self.fund.tracking_index = "Other"
            return

        # 默认为 Other
        self.fund.tracking_index = "Other"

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
            ('syl_1n', 'return_1y'),   # 近1年
            ('syl_6y', 'return_6m'),   # 近6月
            ('syl_3y', 'return_3m'),   # 近3月
            ('syl_1y', 'return_1m'),   # 近1月
        ]

        for pattern, attr in return_patterns:
            match = re.search(rf'{pattern}\s*=\s*"([^"]*)"', text)
            if match and match.group(1):
                try:
                    setattr(self.fund, attr, float(match.group(1)))
                except (ValueError, TypeError):
                    pass

        # 4. 提取最新净值
        nav_match = re.search(r'Data_netWorthTrend\s*=\s*(\[.*?\]);', text, re.DOTALL)
        if nav_match:
            try:
                nav_data = json.loads(nav_match.group(1))
                if nav_data:
                    latest = nav_data[-1]
                    self.fund.last_nav = latest.get('y')
                    self.fund.last_nav_date = datetime.fromtimestamp(
                        latest['x'] / 1000
                    ).strftime('%Y-%m-%d')
            except (json.JSONDecodeError, KeyError, IndexError, TypeError):
                pass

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
        if 'x' in item:
            date_str = datetime.fromtimestamp(item['x'] / 1000).strftime('%Y-%m-%d')

        return NetWorth(
            date=date_str,
            nav=item.get('y', 0.0),
            equity_return=item.get('equityReturn', 0.0),
            unit_money=item.get('unitMoney', 0.0)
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


# 导入需要的模块
import json
