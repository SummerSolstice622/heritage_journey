"""
LLM 模块配置
"""

import os

from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# MiniMax API 配置
MINIMAX_API_URL = "https://api.minimax.chat/v1/text/chatcompletion_v2"

# 模型配置
DEFAULT_MODEL_NAME = os.getenv("LLM_MODEL_NAME", "MiniMax-M2.1")
DEFAULT_API_KEY = os.getenv("LLM_API_KEY", "")
DEFAULT_TEMPERATURE = 0.7
DEFAULT_MAX_TOKENS = 2048
DEFAULT_TIMEOUT = 60.0
STREAM_TIMEOUT = 120.0
