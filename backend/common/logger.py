"""
公用日志模块
为 fund 和 heritage 模块提供统一的日志功能
"""
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional


def setup_logger(
    name: str,
    level: int = logging.INFO,
    log_file: Optional[str] = None,
    format_string: Optional[str] = None
) -> logging.Logger:
    """
    创建并配置日志记录器

    Args:
        name: 日志记录器名称
        level: 日志级别
        log_file: 日志文件路径（可选）
        format_string: 自定义格式字符串

    Returns:
        配置好的 Logger 对象
    """
    logger = logging.getLogger(name)

    # 避免重复添加 handler
    if logger.handlers:
        return logger

    logger.setLevel(level)

    # 默认格式
    if not format_string:
        format_string = '%(asctime)s | %(name)s | %(levelname)s | %(message)s'

    formatter = logging.Formatter(format_string, datefmt='%Y-%m-%d %H:%M:%S')

    # 控制台 handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # 文件 handler（如果指定）
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


# 预配置的日志记录器
def get_fund_logger() -> logging.Logger:
    """获取基金模块日志记录器"""
    return setup_logger('fund', log_file='logs/fund.log')


def get_heritage_logger() -> logging.Logger:
    """获取遗产模块日志记录器"""
    return setup_logger('heritage', log_file='logs/heritage.log')


def get_llm_logger() -> logging.Logger:
    """获取 LLM 模块日志记录器"""
    return setup_logger('llm', log_file='logs/llm.log')


def get_app_logger() -> logging.Logger:
    """获取应用主日志记录器"""
    return setup_logger('app', log_file='logs/app.log')


# 便捷方法
class LoggerMixin:
    """日志混入类，为服务类提供日志功能"""

    @property
    def logger(self) -> logging.Logger:
        """获取类对应的日志记录器"""
        if not hasattr(self, '_logger'):
            module = self.__class__.__module__
            if 'fund' in module:
                self._logger = get_fund_logger()
            elif 'heritage' in module:
                self._logger = get_heritage_logger()
            elif 'llm' in module:
                self._logger = get_llm_logger()
            else:
                self._logger = get_app_logger()
        return self._logger
