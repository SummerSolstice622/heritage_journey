"""Backend package - 世界遗产浏览器后端"""

from backend.db_handler import DBHandler
from backend.main import app

__all__ = ['DBHandler', 'app']
