"""
路由模块
"""
from .fund_router import router as fund_router
from .heritage_router import router as heritage_router

__all__ = ["heritage_router", "fund_router"]
