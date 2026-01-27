"""
基金收益率计算服务
支持自定义时间段收益率统计
"""
import json
import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from ..api.client import get_client
from ..east_money import get_client as get_east_money_client


async def get_fund_dividends(fund_code: str) -> List[Dict[str, Any]]:
    """
    获取基金分红历史数据

    Args:
        fund_code: 基金代码

    Returns:
        List[Dict]: 分红列表 [{ 'date': 'YYYY-MM-DD', 'dividend': 0.59 }, ...]
        date 为除息日
    """
    client = await get_east_money_client()
    raw_dividends = await client.get_fund_dividends(fund_code)
    
    return [{'date': d[0], 'dividend': d[1]} for d in raw_dividends]


async def get_fund_nav_history(fund_code: str) -> List[Dict[str, Any]]:
    """
    获取基金净值历史数据

    Args:
        fund_code: 基金代码

    Returns:
        List[Dict]: 净值列表 [{ date: 'YYYY-MM-DD', nav: 1.234, ac_nav: 1.456 }, ...]
    """
    client = await get_client()
    text = await client.get_fund_detail_raw(fund_code)

    if not text:
        return []

    # 检查是否返回了错误页面
    if '<title>页面未找到</title>' in text or '<!doctype html>' in text[:100]:
        # 尝试使用 fundgz 接口（适用于 QDII 基金等）
        return await _get_nav_history_qdii(fund_code)

    # 提取单位净值数据
    nav_match = re.search(r'Data_netWorthTrend\s*=\s*(\[.*?\]);', text, re.DOTALL)
    if not nav_match:
        return []

    # 提取累计净值数据
    ac_nav_match = re.search(r'Data_ACWorthTrend\s*=\s*(\[.*?\]);', text, re.DOTALL)

    try:
        nav_data = json.loads(nav_match.group(1))
        ac_data = []
        if ac_nav_match:
            ac_data_raw = json.loads(ac_nav_match.group(1))
            # 转换为字典格式 {时间戳: 累计净值}
            ac_data = {item[0]: item[1] for item in ac_data_raw if len(item) >= 2}

        result = []
        for item in nav_data:
            # 验证数据：必须有有效的时间戳和净值
            if 'x' not in item or 'y' not in item:
                continue
            try:
                date_str = datetime.fromtimestamp(item['x'] / 1000).strftime('%Y-%m-%d')
                nav = float(item['y']) if item['y'] else None
                if nav and nav > 0:
                    # 获取累计净值
                    ac_nav = ac_data.get(item['x']) if ac_data else None
                    result.append({
                        'date': date_str,
                        'nav': nav,
                        'ac_nav': ac_nav
                    })
            except (ValueError, TypeError):
                continue
        return result
    except (json.JSONDecodeError, KeyError, TypeError):
        return []


async def _get_nav_history_qdii(fund_code: str) -> List[Dict[str, Any]]:
    """
    获取 QDII 基金的净值历史数据
    使用 fundgz.1234567.com.cn 接口
    注意：这个接口只提供历史数据的一个月缓存，需要其他方式获取完整历史

    Args:
        fund_code: 基金代码

    Returns:
        List[Dict]: 净值列表
    """
    import aiohttp

    # 尝试使用 fundgz 接口（这个接口返回的数据格式不同）
    session = aiohttp.ClientSession(
        connector=aiohttp.TCPConnector(ssl=False),
        headers={'User-Agent': 'Mozilla/5.0'}
    )

    try:
        url = f'http://fundgz.1234567.com.cn/js/{fund_code}.js'
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
            if resp.status == 200:
                text = await resp.text()
                # 解析 JSONP 格式: jsonpgz({...})
                match = re.search(r'jsonpgz\((.*)\)', text)
                if match:
                    data = json.loads(match.group(1))
                    # fundgz 只返回当前净值和估算净值，不返回历史数据
                    # 这里返回空列表，调用方需要处理
                    return []
    except Exception as e:
        pass
    finally:
        await session.close()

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


def find_nav_by_date(
    nav_history: List[Dict],
    target_date: str,
    use_ac_nav: bool = True
) -> Dict[str, Optional[float]]:
    """
    查找指定日期的净值（如果当天没有，查找最近的前一个交易日）
    如果目标日期早于基金成立日期，返回基金最早的净值

    Args:
        nav_history: 净值历史列表
        target_date: 目标日期 YYYY-MM-DD
        use_ac_nav: 是否优先使用累计净值

    Returns:
        {'nav': xxx, 'ac_nav': xxx, 'date': 'YYYY-MM-DD'}，未找到返回 {'nav': None, 'ac_nav': None, 'date': None}
    """
    # 按日期排序
    sorted_nav = sorted(nav_history, key=lambda x: x['date'])

    if not sorted_nav:
        return {'nav': None, 'ac_nav': None, 'date': None}

    result = {'nav': None, 'ac_nav': None, 'date': None}
    last_valid_ac_nav = None  # 记录最后一个有效的累计净值
    last_valid_ac_nav_date = None
    
    for item in sorted_nav:
        # 更新最后有效的累计净值
        if use_ac_nav and item.get('ac_nav') and item['ac_nav'] > 0:
            last_valid_ac_nav = item['ac_nav']
            last_valid_ac_nav_date = item['date']
        
        if item['date'] <= target_date:
            result['nav'] = item['nav']
            result['date'] = item['date']
            # 如果当天有累计净值，使用当天的；否则使用最后一个有效的
            if use_ac_nav and item.get('ac_nav') and item['ac_nav'] > 0:
                result['ac_nav'] = item['ac_nav']
            elif use_ac_nav and last_valid_ac_nav:
                result['ac_nav'] = last_valid_ac_nav
            elif not use_ac_nav:
                result['ac_nav'] = None
        else:
            break

    # 如果目标日期早于基金最早净值，返回基金最早的净值
    if result['nav'] is None and sorted_nav:
        first_item = sorted_nav[0]
        result['nav'] = first_item['nav']
        result['date'] = first_item['date']
        if use_ac_nav and first_item.get('ac_nav') and first_item['ac_nav'] > 0:
            result['ac_nav'] = first_item['ac_nav']

    return result


async def calculate_period_return(
    fund_code: str,
    start_date: str,
    end_date: str,
    use_ac_nav: bool = True
) -> Dict[str, Any]:
    """
    计算指定时间段的收益率

    Args:
        fund_code: 基金代码
        start_date: 开始日期 YYYY-MM-DD
        end_date: 结束日期 YYYY-MM-DD
        use_ac_nav: 是否使用累计净值计算收益率（默认True）

    Returns:
        {
            'success': True,
            'fund_code': '000001',
            'start_date': '2024-01-01',
            'end_date': '2024-12-31',
            'start_nav': 1.234,
            'end_nav': 1.567,
            'return_rate': 26.99,
            'ac_nav_return_rate': 28.50  # 累计净值收益率（如果可用）
        }
    """
    nav_history = await get_fund_nav_history(fund_code)

    if not nav_history:
        return {
            'success': False,
            'fund_code': fund_code,
            'error': '无法获取净值数据'
        }

    # 按日期排序
    sorted_nav = sorted(nav_history, key=lambda x: x['date'])
    earliest_date = sorted_nav[0]['date'] if sorted_nav else None

    start_data = find_nav_by_date(nav_history, start_date, use_ac_nav=use_ac_nav)
    end_data = find_nav_by_date(nav_history, end_date, use_ac_nav=use_ac_nav)

    # 结束日期必须在基金成立日期之后
    if earliest_date and end_date < earliest_date:
        return {
            'success': False,
            'fund_code': fund_code,
            'error': f'基金 {fund_code} 于 {earliest_date} 成立，结束日期 {end_date} 早于基金成立日期'
        }

    # 如果起始日期在基金成立之前，使用基金成立日期
    actual_start_date = start_date
    if earliest_date and start_date < earliest_date:
        actual_start_date = earliest_date

    if end_data['nav'] is None:
        return {
            'success': False,
            'fund_code': fund_code,
            'error': f'无法获取 {end_date} 的净值'
        }

    # 使用单位净值计算收益率
    return_rate = calculate_return(start_data['nav'], end_data['nav'])

    # 获取分红数据，判断期间是否有分红
    dividends = await get_fund_dividends(fund_code)
    period_dividends = [
        d for d in dividends 
        if actual_start_date < d['date'] <= end_date
    ]
    has_dividends = len(period_dividends) > 0

    # 如果有累计净值数据，计算累计净值收益率
    ac_nav_return_rate = None
    if use_ac_nav and start_data['ac_nav'] and end_data['ac_nav']:
        ac_nav_return_rate = calculate_return(start_data['ac_nav'], end_data['ac_nav'])

    # 计算分红再投资收益率（官网方式）
    reinvest_return_rate = None
    if has_dividends:
        reinvest_return_rate = _calculate_reinvest_return_sync(
            nav_history, actual_start_date, end_date, start_data, end_data, period_dividends
        )

    # 确定最终显示的收益率：优先分红再投资，否则单位净值
    display_return_rate = reinvest_return_rate if reinvest_return_rate is not None else return_rate

    result = {
        'success': True,
        'fund_code': fund_code,
        'start_date': actual_start_date,
        'end_date': end_date,
        'start_nav': start_data['nav'],
        'end_nav': end_data['nav'],
        'return_rate': return_rate,
        'has_dividends': has_dividends,
        'display_return_rate': display_return_rate,  # 最终显示的收益率
    }

    # 如果有累计净值数据，添加累计净值收益率
    if ac_nav_return_rate is not None:
        result['ac_nav_return_rate'] = ac_nav_return_rate

    # 如果有分红再投资收益率，添加到结果中（这是官网的计算方式）
    if reinvest_return_rate is not None:
        result['reinvest_return_rate'] = reinvest_return_rate

    return result


def _calculate_reinvest_return_sync(
    nav_history: List[Dict],
    start_date: str,
    end_date: str,
    start_data: Dict,
    end_data: Dict,
    period_dividends: List[Dict]
) -> Optional[float]:
    """
    计算分红再投资收益率（官网方式）- 同步版本
    
    假设初始持有1份基金，分红时按除息日净值再投资
    最终收益率 = (期末总份额 × 期末净值 - 期初净值) / 期初净值 × 100%
    
    Args:
        nav_history: 净值历史
        start_date: 开始日期
        end_date: 结束日期
        start_data: 起始日净值数据
        end_data: 结束日净值数据
        period_dividends: 期间分红列表
    
    Returns:
        分红再投资收益率（百分比），无分红或计算失败返回 None
    """
    if not start_data['nav'] or not end_data['nav']:
        return None
    
    if not period_dividends:
        return None
    
    # 计算分红再投资
    # 初始持有 1 份
    shares = 1.0
    
    for div in period_dividends:
        div_date = div['date']
        div_amount = div['dividend']
        
        # 查找除息日的净值（用于计算再投资份额）
        # 如果当天没有净值，使用前一天的
        div_nav = None
        for item in nav_history:
            if item['date'] <= div_date:
                div_nav = item['nav']
            else:
                break
        
        if div_nav and div_nav > 0:
            # 分红金额 = 持有份额 × 每份分红
            total_dividend = shares * div_amount
            # 再投资份额 = 分红金额 / 除息日净值
            reinvest_shares = total_dividend / div_nav
            shares += reinvest_shares
    
    # 期末总价值 = 总份额 × 期末净值
    end_value = shares * end_data['nav']
    # 期初价值 = 1 × 期初净值
    start_value = start_data['nav']
    
    # 收益率
    return_rate = (end_value - start_value) / start_value * 100
    return round(return_rate, 2)


async def calculate_multiple_funds_return(
    fund_codes: List[str],
    start_date: str,
    end_date: str
) -> Dict[str, Dict[str, Any]]:
    """
    批量计算多个基金的时间段收益率（串行执行，更稳定）

    Args:
        fund_codes: 基金代码列表
        start_date: 开始日期
        end_date: 结束日期

    Returns:
        Dict[fund_code, result]
    """
    result = {}
    for code in fund_codes:
        result[code] = await calculate_period_return(code, start_date, end_date)
    return result


def get_year_date_range(year: int) -> Tuple[str, str]:
    """获取年份的日期范围"""
    return f'{year}-01-01', f'{year}-12-31'


def get_month_date_range(year: int, month: int) -> Tuple[str, str]:
    """获取月份的日期范围"""
    from calendar import monthrange
    last_day = monthrange(year, month)[1]
    return f'{year}-{month:02d}-01', f'{year}-{month:02d}-{last_day:02d}'
