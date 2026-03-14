"""
缓存层 - HeritageCache, VisitCache
职责：世界遗产数据和访问记录的内存缓存管理
"""
from typing import Dict, List, Optional

from .models import WorldHeritage


class HeritageCache:
    """
    世界遗产缓存类

    职责：
    - 全量缓存世界遗产数据
    - 提供按ID查询方法（使用索引优化为O(1)）
    - 不涉及DB交互，不处理业务逻辑
    """

    def __init__(self):
        self._cache: List[WorldHeritage] = []  # 私有缓存载体
        self._index: Dict[int, WorldHeritage] = {}  # 索引：unique_number -> WorldHeritage

    def refresh(self, data: List[WorldHeritage]) -> None:
        """
        全量刷新缓存（接收WorldHeritage列表）

        Args:
            data: WorldHeritage实例列表
        """
        self._cache = data.copy()
        self._index = {h.unique_number: h for h in data}  # 构建索引

    def get_all(self) -> List[WorldHeritage]:
        """
        获取全量缓存（返回副本，避免外部修改）

        Returns:
            WorldHeritage实例列表副本
        """
        return self._cache.copy()

    def get_by_id(self, heritage_id: int) -> Optional[WorldHeritage]:
        """
        按ID查询缓存（O(1)复杂度）

        Args:
            heritage_id: 遗产ID

        Returns:
            找到的WorldHeritage实例，未找到返回None
        """
        return self._index.get(heritage_id)

    def add(self, heritage: WorldHeritage) -> bool:
        """
        新增缓存（去重）

        Args:
            heritage: WorldHeritage实例

        Returns:
            True表示新增成功，False表示已存在
        """
        if heritage.unique_number in self._index:
            return False
        self._cache.append(heritage)
        self._index[heritage.unique_number] = heritage
        return True

    def update(self, heritage: WorldHeritage) -> bool:
        """
        更新缓存

        Args:
            heritage: WorldHeritage实例

        Returns:
            True表示更新成功，False表示不存在
        """
        if heritage.unique_number not in self._index:
            return False
        # 更新列表中的实例
        for i, item in enumerate(self._cache):
            if item.unique_number == heritage.unique_number:
                self._cache[i] = heritage
                break
        # 更新索引
        self._index[heritage.unique_number] = heritage
        return True

    def delete(self, heritage_id: int) -> bool:
        """
        按ID删除缓存

        Args:
            heritage_id: 遗产ID

        Returns:
            True表示删除成功，False表示不存在
        """
        if heritage_id not in self._index:
            return False
        # 从列表中删除
        self._cache = [item for item in self._cache if item.unique_number != heritage_id]
        # 从索引中删除
        del self._index[heritage_id]
        return True

    def clear(self) -> None:
        """清空缓存"""
        self._cache = []

    def count(self) -> int:
        """获取缓存数量"""
        return len(self._cache)

    def exists(self, heritage_id: int) -> bool:
        """
        检查缓存是否存在

        Args:
            heritage_id: 遗产ID

        Returns:
            True表示存在
        """
        return self.get_by_id(heritage_id) is not None


class VisitCache:
    """
    访问记录缓存类

    职责：
    - 缓存访问日期映射 {unique_number: visit_date}
    - 提供按ID查询和批量更新方法
    """

    def __init__(self):
        self._cache: Dict[int, Optional[str]] = {}  # {unique_number: visit_date}

    def refresh(self, data: Dict[int, Optional[str]]) -> None:
        """
        全量刷新缓存

        Args:
            data: {unique_number: visit_date, ...}
        """
        self._cache = data.copy()

    def get_all(self) -> Dict[int, Optional[str]]:
        """获取全量缓存"""
        return self._cache.copy()

    def get(self, unique_number: int) -> Optional[str]:
        """
        获取访问日期

        Args:
            unique_number: 遗产ID

        Returns:
            访问日期，未访问返回None
        """
        return self._cache.get(unique_number)

    def set(self, unique_number: int, visit_date: str) -> None:
        """
        设置访问日期

        Args:
            unique_number: 遗产ID
            visit_date: 访问日期
        """
        self._cache[unique_number] = visit_date

    def delete(self, unique_number: int) -> bool:
        """
        删除访问日期

        Args:
            unique_number: 遗产ID

        Returns:
            True表示存在并删除，False表示不存在
        """
        if unique_number in self._cache:
            del self._cache[unique_number]
            return True
        return False

    def clear(self) -> None:
        """清空缓存"""
        self._cache = {}

    def count(self) -> int:
        """获取缓存数量"""
        return len(self._cache)
