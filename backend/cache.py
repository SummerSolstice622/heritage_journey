"""
缓存层 - HeritageCache
职责：世界遗产数据内存缓存管理，仅处理缓存操作
"""
from typing import List, Optional

from .models import WorldHeritage


class HeritageCache:
    """
    世界遗产缓存类

    职责：
    - 全量缓存世界遗产数据
    - 提供按ID查询方法
    - 不涉及DB交互，不处理业务逻辑
    """

    def __init__(self):
        self._cache: List[WorldHeritage] = []  # 私有缓存载体

    def refresh(self, data: List[WorldHeritage]) -> None:
        """
        全量刷新缓存（接收WorldHeritage列表）

        Args:
            data: WorldHeritage实例列表
        """
        self._cache = data.copy()

    def get_all(self) -> List[WorldHeritage]:
        """
        获取全量缓存（返回副本，避免外部修改）

        Returns:
            WorldHeritage实例列表副本
        """
        return self._cache.copy()

    def get_by_id(self, heritage_id: int) -> Optional[WorldHeritage]:
        """
        按ID查询缓存

        Args:
            heritage_id: 遗产ID

        Returns:
            找到的WorldHeritage实例，未找到返回None
        """
        for item in self._cache:
            if item.unique_number == heritage_id:
                return item
        return None

    def add(self, heritage: WorldHeritage) -> bool:
        """
        新增缓存（去重）

        Args:
            heritage: WorldHeritage实例

        Returns:
            True表示新增成功，False表示已存在
        """
        if self.get_by_id(heritage.unique_number):
            return False
        self._cache.append(heritage)
        return True

    def update(self, heritage: WorldHeritage) -> bool:
        """
        更新缓存

        Args:
            heritage: WorldHeritage实例

        Returns:
            True表示更新成功，False表示不存在
        """
        for i, item in enumerate(self._cache):
            if item.unique_number == heritage.unique_number:
                self._cache[i] = heritage
                return True
        return False

    def delete(self, heritage_id: int) -> bool:
        """
        按ID删除缓存

        Args:
            heritage_id: 遗产ID

        Returns:
            True表示删除成功，False表示不存在
        """
        original_len = len(self._cache)
        self._cache = [item for item in self._cache if item.unique_number != heritage_id]
        return len(self._cache) < original_len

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
