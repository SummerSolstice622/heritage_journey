"""
Heritage 数据构建器
将 Excel、数据库或其他数据源的原始数据转换为 WorldHeritage 对象
"""
from typing import Any, Dict, Optional

from .exceptions import HeritageDataError
from .models import WorldHeritage


class HeritageBuilder:
    """
    遗产数据构建器
    
    职责：
    - 从字典数据构建 WorldHeritage 对象
    - 数据验证和清洗
    - 字段类型转换
    - 默认值处理
    """

    def __init__(self, data: Dict[str, Any]):
        """
        初始化构建器
        
        Args:
            data: 原始数据字典
        """
        self.data = data

    def build(self) -> WorldHeritage:
        """
        构建 WorldHeritage 对象
        
        Returns:
            WorldHeritage 实例
            
        Raises:
            HeritageDataError: 数据验证失败
        """
        try:
            # 必填字段
            unique_number = self._get_int('unique_number')
            if unique_number is None:
                raise HeritageDataError("缺少必填字段: unique_number")
            
            date_inscribed = self._get_int('date_inscribed')
            if date_inscribed is None:
                raise HeritageDataError("缺少必填字段: date_inscribed")
            
            longitude = self._get_float('longitude')
            if longitude is None:
                raise HeritageDataError("缺少必填字段: longitude")
            
            latitude = self._get_float('latitude')
            if latitude is None:
                raise HeritageDataError("缺少必填字段: latitude")
            
            area_hectares = self._get_float('area_hectares')
            if area_hectares is None:
                raise HeritageDataError("缺少必填字段: area_hectares")
            
            danger = self._get_int('danger', default=0)
            if danger is None:
                danger = 0
            
            # date_end 是整数，但模型定义为 Optional[int]
            date_end = self._get_int('date_end')
            
            return WorldHeritage(
                unique_number=unique_number,
                name_en=self._get_str('name_en'),
                name_zh=self._get_str('name_zh', default=''),
                short_description_en=self._get_str('short_description_en'),
                short_description_zh=self._get_str('short_description_zh', default=''),
                country_en=self._get_str('country_en'),
                country_zh=self._get_str('country_zh', default=''),
                category=self._get_str('category'),
                date_inscribed=date_inscribed,
                longitude=longitude,
                latitude=latitude,
                area_hectares=area_hectares,
                criteria_txt=self._get_str('criteria_txt', default=''),
                danger=danger,
                secondary_dates=self._get_str('secondary_dates', default=''),
                date_end=date_end,
                danger_list=self._get_str('danger_list', default=''),
            )
        except Exception as e:
            raise HeritageDataError(f"构建遗产对象失败: {str(e)}")

    def _get_str(self, key: str, default: str = '') -> str:
        """获取字符串值，处理 None 和空值"""
        value = self.data.get(key, default)
        if value is None:
            return default
        return str(value).strip()

    def _get_int(self, key: str, default: Optional[int] = None) -> Optional[int]:
        """获取整数值，处理转换错误"""
        value = self.data.get(key, default)
        if value is None or value == '':
            return default
        try:
            if isinstance(value, (int, float)):
                return int(value)
            return int(str(value).strip())
        except (ValueError, TypeError):
            if default is None:
                raise HeritageDataError(f"字段 {key} 需要整数值，得到: {value}")
            return default

    def _get_float(self, key: str, default: Optional[float] = None) -> Optional[float]:
        """获取浮点数值，处理转换错误"""
        value = self.data.get(key, default)
        if value is None or value == '':
            return default
        try:
            if isinstance(value, (int, float)):
                return float(value)
            return float(str(value).strip())
        except (ValueError, TypeError):
            if default is None:
                raise HeritageDataError(f"字段 {key} 需要数值，得到: {value}")
            return default


class ExcelHeritageBuilder(HeritageBuilder):
    """
    从 Excel 行数据构建遗产对象
    
    处理 Excel 特有的数据格式和列映射
    """

    # Excel 列名到模型字段的映射
    COLUMN_MAP = {
        'unique_number': 'unique_number',
        'name_en': 'name_en',
        'name_zh': 'name_zh',
        'short_description_en': 'short_description_en',
        'short_description_zh': 'short_description_zh',
        'states_name_en': 'country_en',  # 注意：Excel 列名不同
        'states_name_zh': 'country_zh',
        'category_short': 'category',
        'date_inscribed': 'date_inscribed',
        'longitude': 'longitude',
        'latitude': 'latitude',
        'area_hectares': 'area_hectares',
        'criteria_txt': 'criteria_txt',
        'danger': 'danger',
        'secondary_dates': 'secondary_dates',
        'date_end': 'date_end',
        'danger_list': 'danger_list',
    }

    def __init__(self, row_data: Dict[str, Any]):
        """
        初始化 Excel 构建器
        
        Args:
            row_data: Excel 行数据，键为 Excel 列名
        """
        # 转换列名映射
        mapped_data = {}
        for excel_col, model_field in self.COLUMN_MAP.items():
            if excel_col in row_data:
                mapped_data[model_field] = row_data[excel_col]
        
        super().__init__(mapped_data)

    @classmethod
    def from_excel_row(cls, headers: Dict[str, int], row) -> 'ExcelHeritageBuilder':
        """
        从 openpyxl 行对象创建构建器
        
        Args:
            headers: 列名到列索引的映射 {'unique_number': 1, ...}
            row: openpyxl 行对象
            
        Returns:
            ExcelHeritageBuilder 实例
        """
        row_data = {}
        for col_name, col_idx in headers.items():
            cell_value = row[col_idx - 1].value  # openpyxl 从1开始，列表从0开始
            row_data[col_name] = cell_value
        
        return cls(row_data)


class DBHeritageBuilder(HeritageBuilder):
    """
    从数据库记录构建遗产对象
    
    处理数据库特有的数据格式（如日期、JSON 等）
    """

    def __init__(self, db_record: Dict[str, Any]):
        """
        初始化数据库构建器
        
        Args:
            db_record: 数据库记录（字典或行对象）
        """
        # 数据库字段通常已经是正确的类型
        super().__init__(db_record)

    @classmethod
    def from_db_row(cls, row: Any) -> 'DBHeritageBuilder':
        """
        从数据库行对象创建构建器
        
        Args:
            row: 数据库行对象（支持字典访问）
            
        Returns:
            DBHeritageBuilder 实例
        """
        if hasattr(row, '__dict__'):
            # ORM 对象
            data = {k: v for k, v in row.__dict__.items() if not k.startswith('_')}
        elif hasattr(row, 'keys'):
            # dict-like 对象（如 sqlite3.Row）
            data = dict(row)
        else:
            # 假设是字典
            data = dict(row)
        
        return cls(data)


def build_from_excel(row_data: Dict[str, Any]) -> WorldHeritage:
    """
    便捷函数：从 Excel 行数据构建遗产对象
    
    Args:
        row_data: Excel 行数据
        
    Returns:
        WorldHeritage 实例
    """
    builder = ExcelHeritageBuilder(row_data)
    return builder.build()


def build_from_db(db_record: Dict[str, Any]) -> WorldHeritage:
    """
    便捷函数：从数据库记录构建遗产对象
    
    Args:
        db_record: 数据库记录
        
    Returns:
        WorldHeritage 实例
    """
    builder = DBHeritageBuilder(db_record)
    return builder.build()
