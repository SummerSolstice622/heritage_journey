"""
基金模块依赖注入容器
"""
import asyncio
from typing import Optional


class FundContainer:
    """基金模块依赖注入容器"""

    def __init__(self):
        self._manager = None
        self._initialized = False

    async def initialize(self):
        """异步初始化容器"""
        if self._initialized:
            return
        from .manager import FundManager
        self._manager = await FundManager().initialize()
        self._initialized = True

    async def close(self):
        """异步关闭容器"""
        from .manager import close_manager
        if self._manager:
            await close_manager()
            self._manager = None
            self._initialized = False

    @property
    def fund_manager(self):
        return self._manager


# 单例容器
_container: FundContainer = None


def get_container() -> FundContainer:
    """获取容器单例"""
    global _container
    if _container is None:
        _container = FundContainer()
    return _container


# 懒加载导出
fund_container = get_container()
