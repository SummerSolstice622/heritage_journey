"""
遗产 CRUD 服务
职责：封装遗产的增删改操作
"""
from typing import List

from ..cache import HeritageCache
from ..db.base import BaseHeritageDB
from ..models import WorldHeritage


class HeritageCRUDService:
    """
    遗产 CRUD 服务

    职责：
    - 新增遗产
    - 更新遗产
    - 删除遗产
    - 批量导入
    """

    def __init__(
        self,
        heritage_db: BaseHeritageDB,
        cache: HeritageCache,
        init_cache_func
    ):
        self._heritage_db = heritage_db
        self._cache = cache
        self._init_cache = init_cache_func

    def add(self, heritage: WorldHeritage) -> None:
        """新增遗产"""
        # 使用bulk_insert单条插入
        self._heritage_db.bulk_insert([heritage])
        # 同步Cache
        self._cache.add(heritage)

    def update(self, heritage: WorldHeritage) -> bool:
        """更新遗产"""
        # 1. 操作DB
        self._heritage_db.update(heritage)
        # 2. 同步Cache
        return self._cache.update(heritage)

    def delete(self, unique_number: int) -> bool:
        """删除遗产"""
        # 1. 操作DB
        result = self._heritage_db.delete(unique_number)
        # 2. 同步Cache
        if result:
            self._cache.delete(unique_number)
        return result

    def bulk_insert(self, heritages: List[WorldHeritage]) -> None:
        """批量新增（Excel导入用）"""
        # 1. 操作DB
        self._heritage_db.bulk_insert(heritages)
        # 2. 全量刷新Cache
        self._init_cache()
