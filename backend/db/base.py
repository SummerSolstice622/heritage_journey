"""
数据访问层抽象基类
定义统一接口，所有数据库实现类需继承
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from ..models import HeritageVisit, WorldHeritage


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
    def get_by_id(self, unique_number: int) -> Optional[WorldHeritage]:
        """
        按ID查询单条遗产

        Args:
            unique_number: 遗产唯一编号

        Returns:
            WorldHeritage实例，未找到返回None
        """
        pass

    @abstractmethod
    def insert(self, heritage: WorldHeritage) -> None:
        """
        单条新增遗产

        Args:
            heritage: WorldHeritage实例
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

    @abstractmethod
    def get_all_with_visits(self) -> List[WorldHeritage]:
        """
        查询全量遗产（含访问日期，用于Manager层获取访问状态）

        Returns:
            WorldHeritage实例列表（含visit_date）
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

    @abstractmethod
    def is_visited(self, unique_number: int) -> bool:
        """
        判断遗产是否已访问

        Args:
            unique_number: 遗产唯一编号

        Returns:
            True表示已访问
        """
        pass

    @abstractmethod
    def get_visit_date(self, unique_number: int) -> Optional[str]:
        """
        获取访问日期

        Args:
            unique_number: 遗产唯一编号

        Returns:
            访问日期字符串，未访问返回None
        """
        pass
