"""
指数配置管理
从 JSON 配置文件加载指数关键词映射
"""
import json
import os
from typing import Dict, List, Optional

# 配置文件路径
CONFIG_PATH = os.path.join(os.path.dirname(__file__), 'config', 'index_config.json')

# 缓存
_index_config: Optional[List[Dict]] = None


def load_index_config() -> List[Dict]:
    """加载指数配置"""
    global _index_config
    if _index_config is not None:
        return _index_config
    
    try:
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
            _index_config = data.get('indices', [])
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"警告: 无法加载指数配置文件: {e}")
        _index_config = []
    
    return _index_config


def detect_index_name(fund_name: str) -> str:
    """
    根据基金名称检测跟踪指数名称
    优先匹配更长的关键词

    Args:
        fund_name: 基金名称

    Returns:
        指数名称，未匹配返回空字符串
    """
    config = load_index_config()
    name_lower = fund_name.lower()

    # 收集所有匹配，按关键词长度降序排序
    matches = []
    for index_info in config:
        index_name = index_info.get('name', '')
        keywords = index_info.get('keywords', [])

        for keyword in keywords:
            keyword_lower = keyword.lower()
            if keyword_lower in name_lower:
                matches.append((len(keyword), keyword, index_name))

    # 按关键词长度降序排序，优先匹配更长的
    matches.sort(key=lambda x: -x[0])

    if matches:
        return matches[0][2]

    return ""


def get_all_index_names() -> List[str]:
    """获取所有指数名称列表"""
    config = load_index_config()
    return [item.get('name', '') for item in config if item.get('name')]
