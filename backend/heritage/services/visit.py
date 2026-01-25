"""
访问记录服务
职责：封装访问记录的增删改查
"""
from .query import HeritageQueryService
from ..cache import VisitCache
from ..db.base import BaseVisitDB


class VisitService:
    """
    访问记录服务

    职责：
    - 新增/更新访问记录
    - 删除访问记录
    - 查询访问状态
    """

    def __init__(
        self,
        visit_db: BaseVisitDB,
        visit_cache: VisitCache,
        query_service: HeritageQueryService
    ):
        self._visit_db = visit_db
        self._visit_cache = visit_cache
        self._query = query_service

    def add_visit(self, unique_number: int, visit_date: str) -> bool:
        """
        新增或更新访问记录

        Args:
            unique_number: 遗产编号
            visit_date: 访问日期

        Returns:
            是否成功（遗产是否存在）
        """
        # 检查遗产是否存在
        if not self._query.get_by_id(unique_number):
            return False

        # 操作DB
        self._visit_db.add_visit(unique_number, visit_date)

        # 同步Cache
        self._visit_cache.set(unique_number, visit_date)

        return True

    def remove_visit(self, unique_number: int) -> bool:
        """
        删除访问记录（取消访问）

        Args:
            unique_number: 遗产编号

        Returns:
            是否成功
        """
        # 操作DB
        result = self._visit_db.delete_visit(unique_number)

        if result:
            # 同步Cache
            self._visit_cache.delete(unique_number)

        return result

    def is_visited(self, unique_number: int) -> bool:
        """判断是否已访问"""
        return self._visit_cache.get(unique_number) is not None

    def get_visit_date(self, unique_number: int) -> str | None:
        """获取访问日期"""
        return self._visit_cache.get(unique_number)
