"""
依赖注入容器
管理应用层级的依赖关系
"""
import os

from .cache import HeritageCache, VisitCache
from .db.sqlite_db import SQLiteHeritageDB, SQLiteVisitDB
from .db.supabase_db import SupabaseHeritageDB, SupabaseVisitDB
from .manager import HeritageManager


class AppContainer:
    """应用依赖注入容器"""

    def __init__(self):
        self._initialized = False

    async def initialize(self):
        """异步初始化所有依赖"""
        if self._initialized:
            return

        # 选择数据库类型
        db_type = os.getenv("DB_TYPE", "sqlite")

        # 实例化数据库层
        if db_type == "supabase":
            self.heritage_db = SupabaseHeritageDB()
            self.visit_db = SupabaseVisitDB()
        else:
            self.heritage_db = SQLiteHeritageDB()
            self.visit_db = SQLiteVisitDB()

        # 实例化缓存层
        self.cache = HeritageCache()
        self.visit_cache = VisitCache()

        # 实例化业务层
        self.heritage_manager = HeritageManager(
            heritage_db=self.heritage_db,
            visit_db=self.visit_db,
            cache=self.cache,
            visit_cache=self.visit_cache
        )

        # 初始化缓存
        self.heritage_manager.init_cache()

        self._initialized = True

    async def close(self):
        """关闭容器"""
        self._initialized = False


# 全局容器实例
container = AppContainer()
