# Fund module
"""
基金模块

模块结构:
- core/: 核心模块 (models, exceptions, cache, builder)
- api/: API 模块 (client, schemas)
- utils/: 工具模块 (excel_exporter, return_calculator, index_config)
- services/: 服务层 (loader, query, detail, filter_options)
- db/: 数据库层
- config/: 配置文件
"""

# 向后兼容导入
from .core.models import Fund, NetWorth
from .core.exceptions import (
    FundException,
    FundNotFoundError,
    FundAPIError,
    FundCacheError,
    FundDataError,
    FundExportError,
)
from .core.cache import FundCache, FundDetailCache
from .core.builder import FundBasicBuilder, FundDetailBuilder

from .api.client import EastMoneyClient, get_client
from .api.schemas import (
    BaseResponse,
    PaginationInfo,
    FundFilterRequest,
    FilterOption,
    FilterOptionsResponse,
)

from .utils.excel_exporter import FundExcelExporter, export_funds_to_excel
from .utils.return_calculator import (
    get_fund_nav_history,
    calculate_return,
    calculate_period_return,
    calculate_multiple_funds_return,
)
from .utils.index_config import detect_index_name, get_all_index_names

from .container import fund_container, get_container
from .manager import FundManager

__all__ = [
    # Core
    'Fund',
    'NetWorth',
    'FundException',
    'FundNotFoundError',
    'FundAPIError',
    'FundCacheError',
    'FundDataError',
    'FundExportError',
    'FundCache',
    'FundDetailCache',
    'FundBasicBuilder',
    'FundDetailBuilder',
    # API
    'EastMoneyClient',
    'get_client',
    'BaseResponse',
    'PaginationInfo',
    'FundFilterRequest',
    'FilterOption',
    'FilterOptionsResponse',
    # Utils
    'FundExcelExporter',
    'export_funds_to_excel',
    'get_fund_nav_history',
    'calculate_return',
    'calculate_period_return',
    'calculate_multiple_funds_return',
    'detect_index_name',
    'get_all_index_names',
    # Manager
    'fund_container',
    'get_container',
    'FundManager',
]
