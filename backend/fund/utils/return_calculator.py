"""
基金收益率计算服务
支持自定义时间段收益率统计
"""
import json
import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from ..api.client import get_client


async def get_fund_nav_history(fund_code: str) -> List[Dict[str, Any]]:
    """
    获取基金净值历史数据
    
    Args:
        fund_code: 基金代码
        
    Returns:
        List[Dict]: 净值列表 [{ date: 'YYYY-MM-DD', nav: 1.234 }, ...]
    """
    client = await get_client()
    text = await client.get_fund_detail_raw(fund_code)
    
    if not text:
        return []
    
    # 提取净值数据
    nav_match = re.search(r'Data_netWorthTrend\s*=\s*(\[.*?\]);', text, re.DOTALL)
    if not nav_match:
        return []
    
    try:
        nav_data = json.loads(nav_match.group(1))
        result = []
        for item in nav_data:
            date_str = datetime.fromtimestamp(item['x'] / 1000).strftime('%Y-%m-%d')
            result.append({
                'date': date_str,
                'nav': item.get('y', 0)
            })
        return result
    except (json.JSONDecodeError, KeyError, TypeError):
        return []


def calculate_return(nav_start: float, nav_end: float) -> Optional[float]:
    """
    计算收益率
    
    Args:
        nav_start: 起始净值
        nav_end: 结束净值
        
    Returns:
        收益率百分比，如 12.34 表示 12.34%
    """
    if not nav_start or nav_start <= 0:
        return None
    return round((nav_end - nav_start) / nav_start * 100, 2)


def find_nav_by_date(nav_history: List[Dict], target_date: str) -> Optional[float]:
    """
    查找指定日期的净值（如果当天没有，查找最近的前一个交易日）
    
    Args:
        nav_history: 净值历史列表
        target_date: 目标日期 YYYY-MM-DD
        
    Returns:
        净值，未找到返回 None
    """
    # 按日期排序
    sorted_nav = sorted(nav_history, key=lambda x: x['date'])
    
    result_nav = None
    for item in sorted_nav:
        if item['date'] <= target_date:
            result_nav = item['nav']
        else:
            break
    
    return result_nav


async def calculate_period_return(
    fund_code: str,
    start_date: str,
    end_date: str
) -> Dict[str, Any]:
    """
    计算指定时间段的收益率
    
    Args:
        fund_code: 基金代码
        start_date: 开始日期 YYYY-MM-DD
        end_date: 结束日期 YYYY-MM-DD
        
    Returns:
        {
            'success': True,
            'fund_code': '000001',
            'start_date': '2024-01-01',
            'end_date': '2024-12-31',
            'start_nav': 1.234,
            'end_nav': 1.567,
            'return_rate': 26.99
        }
    """
    nav_history = await get_fund_nav_history(fund_code)
    
    if not nav_history:
        return {
            'success': False,
            'fund_code': fund_code,
            'error': '无法获取净值数据'
        }
    
    start_nav = find_nav_by_date(nav_history, start_date)
    end_nav = find_nav_by_date(nav_history, end_date)
    
    if start_nav is None:
        return {
            'success': False,
            'fund_code': fund_code,
            'error': f'无法获取 {start_date} 的净值'
        }
    
    if end_nav is None:
        return {
            'success': False,
            'fund_code': fund_code,
            'error': f'无法获取 {end_date} 的净值'
        }
    
    return_rate = calculate_return(start_nav, end_nav)
    
    return {
        'success': True,
        'fund_code': fund_code,
        'start_date': start_date,
        'end_date': end_date,
        'start_nav': start_nav,
        'end_nav': end_nav,
        'return_rate': return_rate
    }


async def calculate_multiple_funds_return(
    fund_codes: List[str],
    start_date: str,
    end_date: str
) -> Dict[str, Dict[str, Any]]:
    """
    批量计算多个基金的时间段收益率
    
    Args:
        fund_codes: 基金代码列表
        start_date: 开始日期
        end_date: 结束日期
        
    Returns:
        Dict[fund_code, result]
    """
    import asyncio
    
    async def calc_one(code):
        return code, await calculate_period_return(code, start_date, end_date)
    
    results = await asyncio.gather(*[calc_one(code) for code in fund_codes])
    
    return {code: result for code, result in results}


def get_year_date_range(year: int) -> Tuple[str, str]:
    """获取年份的日期范围"""
    return f'{year}-01-01', f'{year}-12-31'


def get_month_date_range(year: int, month: int) -> Tuple[str, str]:
    """获取月份的日期范围"""
    from calendar import monthrange
    last_day = monthrange(year, month)[1]
    return f'{year}-{month:02d}-01', f'{year}-{month:02d}-{last_day:02d}'
