"""
基金数据模型定义
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class NetWorth:
    """基金净值记录"""
    date: str = ""           # 日期
    nav: float = 0.0         # 单位净值
    equity_return: float = 0.0  # 日增长率
    unit_money: float = 0.0  # 万份收益（货币基金）

    @classmethod
    def from_dict(cls, data: dict) -> 'NetWorth':
        """从字典创建 NetWorth"""
        return cls(
            date=data.get('date', ''),
            nav=data.get('nav', 0.0),
            equity_return=data.get('equity_return', 0.0),
            unit_money=data.get('unit_money', 0.0)
        )


@dataclass
class Fund:
    """
    基金数据类

    包含：
    - 基础信息（从 get_all_funds 获取）
    - 计算字段（通过 builder 计算）
    - 详情信息（从 get_fund_detail 获取）
    """
    # === 基础信息（从第一个接口获取）===
    code: str = ""                       # 基金代码
    name: str = ""                       # 基金名称
    type_: str = ""                      # 基金类型（原始）
    pinyin_full: str = ""                # 拼音全称
    pinyin_short: str = ""               # 拼音简称

    # === 计算字段（通过 builder 计算）===
    is_qdii: bool = False                # 是否 QDII
    fund_type: str = "其他"              # 场内/场外/LOF/其他
    product_type: str = ""               # 指数型/股票型
    share_class: str = ""                # 份额类别 (A/C/E/I)
    index_name: str = ""                 # 跟踪指数名称
    currency: str = "人民币"              # 份额货币 (人民币/美元)
    is_feeder: bool = False              # 是否联接基金（名称包含"联接"）

    # === 详情信息（从第二个接口获取）===
    fund_rate: Optional[float] = None    # 基金费率
    establish_date: Optional[str] = None # 成立时间
    return_1y: Optional[float] = None    # 近1年收益率
    return_6m: Optional[float] = None    # 近6月收益率
    return_3m: Optional[float] = None    # 近3月收益率
    return_1m: Optional[float] = None    # 近1月收益率
    return_1d: Optional[float] = None    # 近1日收益率
    last_nav: Optional[float] = None     # 最新净值
    last_nav_date: Optional[str] = None  # 最新净值日期

    # === 净值列表 ===
    net_worths: List[NetWorth] = field(default_factory=list)

    # === 缓存字段 ===
    _cache_time: Optional[datetime] = None

    def to_dict(self) -> dict:
        """转换为字典（用于 API 返回）"""
        return {
            "code": self.code,
            "name": self.name,
            "fund_type": self.fund_type,
            "index_name": self.index_name,
            "category": self.share_class,
            "currency": self.currency,
            "is_feeder": self.is_feeder,
            "fund_rate": self.fund_rate,
            "establish_date": self.establish_date,
            "last_nav": self.last_nav,
            "last_nav_date": self.last_nav_date,
            "returns": {
                "1d": self.return_1d,
                "1m": self.return_1m,
                "3m": self.return_3m,
                "6m": self.return_6m,
                "1y": self.return_1y,
            }
        }

    @property
    def is_expired(self, ttl_minutes: int = 30) -> bool:
        """检查缓存是否过期"""
        if self._cache_time is None:
            return True
        return (datetime.now() - self._cache_time).total_seconds() > ttl_minutes * 60


# === 筛选选项常量 ===

# 指数选项 - 前端写死
INDEX_OPTIONS = [
    # 国际指数（name 与 index_config.json 保持一致）
    {"code": "纳斯达克100", "name": "纳斯达克100"},
    {"code": "美国50", "name": "美国50"},
    {"code": "纳斯达克科技", "name": "纳斯达克科技"},
    {"code": "标普500", "name": "标普500"},
    {"code": "标普信息科技", "name": "标普信息科技"},
    {"code": "标普消费", "name": "标普消费"},
    {"code": "标普生物科技", "name": "标普生物科技"},
    {"code": "恒生指数", "name": "恒生指数"},
    {"code": "恒生科技", "name": "恒生科技"},
    {"code": "道琼斯", "name": "道琼斯"},
    # 国内指数
    {"code": "沪深300", "name": "沪深300"},
    {"code": "中证500", "name": "中证500"},
    {"code": "中证1000", "name": "中证1000"},
    {"code": "创业板指", "name": "创业板指"},
    {"code": "科创50", "name": "科创50"},
    {"code": "红利低波", "name": "红利低波"},
    {"code": "中证红利", "name": "中证红利"},
    {"code": "沪深300价值", "name": "沪深300价值"},
]

# 基金类型选项 - 多选
FUND_TYPE_OPTIONS = [
    {"code": "场内", "name": "场内"},
    {"code": "场外", "name": "场外"},
    {"code": "LOF", "name": "LOF"},
]

# 基金类别选项
FUND_CATEGORY_OPTIONS = [
    {"code": "A", "name": "A类"},
    {"code": "B", "name": "B类"},
    {"code": "C", "name": "C类"},
    {"code": "D", "name": "D类"},
    {"code": "E", "name": "E类"},
    {"code": "F", "name": "F类"},
    {"code": "H", "name": "H类"},
    {"code": "I", "name": "I类"},
    {"code": "其他", "name": "其他"},
]

# 份额货币选项
CURRENCY_OPTIONS = [
    {"code": "人民币", "name": "人民币"},
    {"code": "美元", "name": "美元"},
]

# 指数名称映射
INDEX_NAME_MAP = {
    "nasdaq": "纳斯达克100",
    "nasdaq100": "纳斯达克100",
    "sp500": "标普500",
    "sp 500": "标普500",
    "s&p500": "标普500",
    "s&p 500": "标普500",
}
