"""
Fund 模块异常定义
定义基金业务相关的异常类
"""


class FundException(Exception):
    """基金模块基础异常"""
    def __init__(self, message: str = "基金业务异常"):
        self.message = message
        super().__init__(self.message)


class FundNotFoundError(FundException):
    """基金未找到异常"""
    def __init__(self, code: str):
        self.code = code
        super().__init__(f"基金 {code} 不存在")


class FundAPIError(FundException):
    """基金 API 调用异常"""
    def __init__(self, message: str = "API 调用失败"):
        super().__init__(message)


class FundCacheError(FundException):
    """基金缓存异常"""
    def __init__(self, message: str = "缓存操作失败"):
        super().__init__(message)


class FundDataError(FundException):
    """基金数据异常"""
    def __init__(self, message: str = "数据格式错误"):
        super().__init__(message)


class FundExportError(FundException):
    """基金导出异常"""
    def __init__(self, message: str = "导出失败"):
        super().__init__(message)
