"""
Heritage 模块异常定义
定义遗产业务相关的异常类
"""


class HeritageException(Exception):
    """遗产模块基础异常"""
    def __init__(self, message: str = "遗产业务异常"):
        self.message = message
        super().__init__(self.message)


class HeritageNotFoundError(HeritageException):
    """遗产未找到异常"""
    def __init__(self, unique_number: int):
        self.unique_number = unique_number
        super().__init__(f"遗产 {unique_number} 不存在")


class HeritageDBError(HeritageException):
    """遗产数据库异常"""
    def __init__(self, message: str = "数据库操作失败"):
        super().__init__(message)


class HeritageCacheError(HeritageException):
    """遗产缓存异常"""
    def __init__(self, message: str = "缓存操作失败"):
        super().__init__(message)


class HeritageDataError(HeritageException):
    """遗产数据异常"""
    def __init__(self, message: str = "数据格式错误"):
        super().__init__(message)


class HeritageExportError(HeritageException):
    """遗产导出异常"""
    def __init__(self, message: str = "导出失败"):
        super().__init__(message)


class HeritageImportError(HeritageException):
    """遗产导入异常"""
    def __init__(self, message: str = "导入失败"):
        super().__init__(message)


class VisitError(HeritageException):
    """访问记录异常"""
    def __init__(self, message: str = "访问记录操作失败"):
        super().__init__(message)
