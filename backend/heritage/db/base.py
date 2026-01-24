"""
数据访问层抽象基类
定义统一接口，所有数据库实现类需继承
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from ..models import WorldHeritage


class BaseHeritageDB(ABC):
    """世界遗产数据库操作基类"""

    @abstractmethod
    def get_all(self) -> List[WorldHeritage]:
        """
        查询全量遗产（用于缓存初始化）

        Returns:
            WorldHeritage实例列表
        """
        pass

    @abstractmethod
    def bulk_insert(self, heritages: List[WorldHeritage]) -> None:
        """
        批量新增遗产（Excel导入用）

        Args:
            heritages: WorldHeritage实例列表
        """
        pass

    @abstractmethod
    def update(self, heritage: WorldHeritage) -> None:
        """
        单条更新遗产

        Args:
            heritage: WorldHeritage实例
        """
        pass

    @abstractmethod
    def delete(self, unique_number: int) -> bool:
        """
        按ID删除遗产

        Args:
            unique_number: 遗产唯一编号

        Returns:
            True表示删除成功，False表示不存在
        """
        pass


class BaseVisitDB(ABC):
    """访问记录数据库操作基类"""

    @abstractmethod
    def add_visit(self, unique_number: int, visit_date: str) -> bool:
        """
        新增或更新访问记录

        Args:
            unique_number: 遗产唯一编号
            visit_date: 访问日期

        Returns:
            True表示操作成功
        """
        pass

    @abstractmethod
    def get_all_visits(self) -> List[Dict[str, Any]]:
        """
        查询所有访问记录

        Returns:
            [{'unique_number': x, 'visit_date': y}, ...]
        """
        pass

    @abstractmethod
    def delete_visit(self, unique_number: int) -> bool:
        """
        按遗产ID删除访问记录（取消访问）

        Args:
            unique_number: 遗产唯一编号

        Returns:
            True表示删除成功，False表示不存在
        """
        pass
