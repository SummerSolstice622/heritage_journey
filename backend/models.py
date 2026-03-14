"""
后端业务模型 - dataclass定义
用于DB/Cache/Manager层内部交互
"""
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class WorldHeritage:
    """世界遗产业务模型（与数据库heritage_sites表字段一致）"""
    unique_number: int
    name_en: str = ''
    name_zh: str = ''
    short_description_en: str = ''
    short_description_zh: str = ''
    country_en: str = ''
    country_zh: str = ''
    category: str = ''  # 'C' 文化, 'N' 自然, 'M' 混合
    date_inscribed: int = 0
    longitude: float = 0.0
    latitude: float = 0.0
    area_hectares: float = 0.0
    criteria_txt: str = ''
    danger: int = 0  # 0: 正常, 1: 濒危
    transboundary: int = 0  # 0: 非跨国, 1: 跨国
    secondary_dates: str = ''
    date_end: Optional[int] = None  # 除名或移出濒危列表的年份
    danger_list: str = ''

    # ========== 计算属性 ==========

    @property
    def countries(self) -> List[str]:
        """获取国家列表（处理跨国遗产）"""
        if ',' in self.country_zh:
            return [c.strip() for c in self.country_zh.split(',') if c.strip()]
        return [self.country_zh.strip()] if self.country_zh and self.country_zh.strip() else []

    @property
    def is_transboundary(self) -> bool:
        """是否跨国遗产"""
        return self.transboundary == 1

    @property
    def category_name(self) -> str:
        """类别名称"""
        names = {'C': '文化遗产', 'N': '自然遗产', 'M': '混合遗产'}
        return names.get(self.category, '')

    # ========== 前端展示属性（优先中文，无则英文）==========

    @staticmethod
    def _strip_html_tags(text: str) -> str:
        """移除HTML标签"""
        import re
        if not text:
            return text
        # 移除HTML标签如 <em>, </em>, <strong> 等
        return re.sub(r'<[^>]+>', '', text)

    @property
    def name(self) -> str:
        """遗产名称（优先中文，移除HTML标签）"""
        if self.name_zh and self.name_zh.strip():
            return self._strip_html_tags(self.name_zh.strip())
        return self._strip_html_tags(self.name_en)

    @property
    def country(self) -> str:
        """国家名称（优先中文）"""
        return self.country_zh.strip() if self.country_zh and self.country_zh.strip() else self.country_en

    @property
    def description(self) -> str:
        """简介（优先中文，移除HTML标签）"""
        if self.short_description_zh and self.short_description_zh.strip():
            return self._strip_html_tags(self.short_description_zh.strip())
        return self._strip_html_tags(self.short_description_en)

    def to_dict(self) -> dict:
        """转换为字典（只包含数据库字段）"""
        return {
            'unique_number': self.unique_number,
            'name_en': self.name_en,
            'name_zh': self.name_zh,
            'short_description_en': self.short_description_en,
            'short_description_zh': self.short_description_zh,
            'country_en': self.country_en,
            'country_zh': self.country_zh,
            'category': self.category,
            'date_inscribed': self.date_inscribed,
            'longitude': self.longitude,
            'latitude': self.latitude,
            'area_hectares': self.area_hectares,
            'criteria_txt': self.criteria_txt,
            'danger': self.danger,
            'transboundary': self.transboundary,
            'secondary_dates': self.secondary_dates,
            'date_end': self.date_end,
            'danger_list': self.danger_list,
        }

    def to_display_dict(self) -> dict:
        """转换为字典（包含前端展示字段）"""
        data = self.to_dict()
        data['name'] = self.name
        data['country'] = self.country
        data['description'] = self.description
        return data

    @staticmethod
    def _safe_int(value, default=0):
        """安全转换为整数，处理浮点数字符串如 '2023.0'"""
        if value is None:
            return default
        try:
            return int(float(value))
        except (ValueError, TypeError):
            return default

    @staticmethod
    def _safe_float(value, default=0.0):
        """安全转换为浮点数"""
        if value is None:
            return default
        try:
            return float(value)
        except (ValueError, TypeError):
            return default

    @classmethod
    def from_dict(cls, data: dict) -> 'WorldHeritage':
        """从字典创建实例"""
        return cls(
            unique_number=cls._safe_int(data.get('unique_number'), 0),
            name_en=data.get('name_en') or '',
            name_zh=data.get('name_zh') or '',
            short_description_en=data.get('short_description_en') or '',
            short_description_zh=data.get('short_description_zh') or '',
            country_en=data.get('country_en') or '',
            country_zh=data.get('country_zh') or '',
            category=data.get('category') or '',
            date_inscribed=cls._safe_int(data.get('date_inscribed'), 0),
            longitude=cls._safe_float(data.get('longitude'), 0.0),
            latitude=cls._safe_float(data.get('latitude'), 0.0),
            area_hectares=cls._safe_float(data.get('area_hectares'), 0.0),
            criteria_txt=data.get('criteria_txt') or '',
            danger=cls._safe_int(data.get('danger'), 0),
            transboundary=cls._safe_int(data.get('transboundary'), 0),
            secondary_dates=data.get('secondary_dates') or '',
            date_end=cls._safe_int(data.get('date_end')) if data.get('date_end') else None,
            danger_list=data.get('danger_list') or '',
        )


@dataclass
class HeritageVisit:
    """访问记录业务模型（与数据库heritage_visits表字段一致）"""
    unique_number: int
    visit_date: str = ''  # ISO格式日期字符串

    # 关联字段（非数据库字段，从遗产表获取）
    heritage: Optional[WorldHeritage] = None

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'unique_number': self.unique_number,
            'visit_date': self.visit_date,
            'heritage': self.heritage.to_dict() if self.heritage else None,
        }

    @classmethod
    def from_dict(cls, data: dict, heritage: Optional[WorldHeritage] = None) -> 'HeritageVisit':
        """从字典创建实例"""
        return cls(
            unique_number=data.get('unique_number', 0),
            visit_date=data.get('visit_date', ''),
            heritage=heritage,
        )
