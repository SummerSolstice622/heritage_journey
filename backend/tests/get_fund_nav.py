#!/usr/bin/env python3
"""
获取基金每日净值
使用东方财富接口
"""

import json
import re
from datetime import datetime, timedelta
from typing import Optional, Union

import pandas as pd
import requests


def get_fund_nav(fund_code: str, start_date: str = None, end_date: str = None) -> Optional[pd.DataFrame]:
    """
    获取基金每日净值

    Args:
        fund_code: 基金代码，如 '019736'
        start_date: 开始日期，格式 'YYYY-MM-DD'
        end_date: 结束日期，格式 'YYYY-MM-DD'
    """
    url = f"http://fund.eastmoney.com/pingzhongdata/{fund_code}.js"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.encoding = 'utf-8'
        text = response.text

        # 提取净值数据
        match = re.search(r'Data_netWorthTrend\s*=\s*(\[.*?\]);', text, re.DOTALL)
        if not match:
            print("未找到净值数据")
            return None

        data = json.loads(match.group(1))

        # 解析数据
        nav_data = []
        for item in data:
            nav_data.append({
                'date': datetime.fromtimestamp(item['x'] / 1000).strftime('%Y-%m-%d'),
                'nav': item['y'],
                'change_pct': item.get('equityReturn', 0),
                'fund_code': fund_code
            })

        df = pd.DataFrame(nav_data)

        if df.empty:
            return None

        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')

        # 按日期过滤
        if start_date:
            df = df[df['date'] >= pd.to_datetime(start_date)]
        if end_date:
            df = df[df['date'] <= pd.to_datetime(end_date)]

        return df

    except Exception as e:
        print(f"获取失败: {e}")
        return None


def get_fund_nav_v2(fund_code: str, start_date: str = None, end_date: str = None):
    """
    获取基金每日净值 - 使用东方财富新接口
    """
    return get_fund_nav(fund_code, start_date, end_date)


def list_nasdaq_funds() -> pd.DataFrame:
    """
    获取所有跟踪纳斯达克100指数的基金列表

    Returns:
        DataFrame: 包含基金代码、名称、类型
    """
    print("正在获取所有纳斯达克相关基金...")

    try:
        response = requests.get(
            'http://fund.eastmoney.com/js/fundcode_search.js',
            timeout=30
        )
        text = response.text.replace('var r = ', '')

        # 使用正则提取基金信息
        pattern = r'"(\d{6})","([^"]+)","([^"]+)","([^"]+)","([^"]+)"'
        matches = re.findall(pattern, text)

        # 筛选纳斯达克相关基金
        nasdaq_funds = []
        for code, py_code, name, type_, _ in matches:
            if '纳斯达克' in name or 'nasdaq' in py_code.lower() or 'NASDAQ' in py_code.upper():
                nasdaq_funds.append({
                    'code': code,
                    'name': name,
                    'type': type_
                })

        df = pd.DataFrame(nasdaq_funds)
        df = df.sort_values('code').reset_index(drop=True)

        return df

    except Exception as e:
        print(f"获取基金列表失败: {e}")
        return None


def list_etf_funds() -> Optional[pd.DataFrame]:
    """
    获取所有纳斯达克100 ETF基金（场内ETF）

    Returns:
        DataFrame: 包含基金代码、名称
    """
    df = list_nasdaq_funds()
    if df is not None and len(df) > 0:
        # ETF代码通常为6位数字，且在交易所上市
        # 筛选场内ETF（通常代码在159xxx, 513xxx区间）
        mask = df['code'].str.startswith(('159', '513'))
        etf_df = pd.DataFrame(df[mask])
        return etf_df if len(etf_df) > 0 else None
    return None


def list_etf_link_funds() -> Optional[pd.DataFrame]:
    """
    获取所有纳斯达克100 ETF联接基金（场外基金）

    Returns:
        DataFrame: 包含基金代码、名称
    """
    df = list_nasdaq_funds()
    if df is not None and len(df) > 0:
        # ETF联接基金通常是6位数字，可能有后缀如A/C/人民币/美元等
        # 排除场内ETF
        etf_df = list_etf_funds()
        if etf_df is not None and len(etf_df) > 0:
            mask = ~df['code'].isin(etf_df['code'])
            link_df = pd.DataFrame(df[mask])
            return link_df if len(link_df) > 0 else None
    return None


def get_fund_returns(fund_code: str) -> Optional[dict]:
    """
    获取基金各时间段收益率 - 从东方财富接口直接获取

    Returns:
        dict: 包含近1月、近3月、近6月、近1年收益率
    """
    url = f"http://fund.eastmoney.com/pingzhongdata/{fund_code}.js"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.encoding = 'utf-8'
        text = response.text

        # 提取基金名称
        name_match = re.search(r'fS_name\s*=\s*"([^"]+)"', text)
        fund_name = name_match.group(1) if name_match else ""

        # 提取各时间段收益率
        patterns = [
            ('syl_1y', '近1月'),
            ('syl_3y', '近3月'),
            ('syl_6y', '近6月'),
            ('syl_1n', '近1年'),
        ]

        returns = {'fund_name': fund_name, 'fund_code': fund_code}
        for pattern, name in patterns:
            match = re.search(rf'{pattern}\s*=\s*"([^"]+)"', text)
            returns[name] = float(match.group(1)) if match else None

        return returns

    except Exception as e:
        print(f"获取收益率失败: {e}")
        return None


def calculate_annual_return(df: Union[pd.DataFrame, pd.Series]) -> Optional[dict]:
    """
    计算年化收益率

    Args:
        df: 包含净值数据的 DataFrame，需有 'date' 和 'nav' 列

    Returns:
        dict: 包含不同时间段的年化收益率
    """
    if df is None or df.empty or len(df) < 2:
        return None

    df = df.sort_values('date')
    start_nav = df['nav'].iloc[0]
    end_nav = df['nav'].iloc[-1]
    start_date = df['date'].iloc[0]
    end_date = df['date'].iloc[-1]

    # 计算持有天数和年数
    days = (end_date - start_date).days
    years = days / 365.0

    # 总收益率
    total_return = (end_nav / start_nav - 1) * 100

    # 复合年化收益率 (CAGR)
    if years > 0:
        cagr = ((end_nav / start_nav) ** (1 / years) - 1) * 100
    else:
        cagr = 0

    # 简单年化
    simple_annual = total_return / years if years > 0 else 0

    return {
        'start_date': start_date.strftime('%Y-%m-%d'),
        'end_date': end_date.strftime('%Y-%m-%d'),
        'start_nav': start_nav,
        'end_nav': end_nav,
        'days': days,
        'years': round(years, 2),
        'total_return': round(total_return, 2),
        'cagr': round(cagr, 2),  # 复合年化收益率
        'simple_annual': round(simple_annual, 2)  # 简单年化收益率
    }


def main():
    fund_code = "019736"  # 改为你要查询的基金代码

    print(f"正在获取基金 {fund_code} 的净值数据...")

    # 获取 API 直接提供的收益率
    api_returns = get_fund_returns(fund_code)
    if api_returns:
        print(f"\n基金名称: {api_returns['fund_name']}")
        print("\n===== 东方财富API提供的收益率 =====")
        print(f"近1月: {api_returns['近1月']:+.2f}%" if api_returns['近1月'] else "近1月: N/A")
        print(f"近3月: {api_returns['近3月']:+.2f}%" if api_returns['近3月'] else "近3月: N/A")
        print(f"近6月: {api_returns['近6月']:+.2f}%" if api_returns['近6月'] else "近6月: N/A")
        print(f"近1年: {api_returns['近1年']:+.2f}%" if api_returns['近1年'] else "近1年: N/A")

    df = get_fund_nav(fund_code)

    if df is not None and not df.empty:
        print(f"\n成功获取 {len(df)} 条记录")
        print("\n最近10条数据:")
        print(df.tail(10).to_string(index=False))

        # 计算全部数据的年化收益率
        result_all = calculate_annual_return(df)
        if result_all:
            print(f"\n===== 所有数据年化收益率分析 =====")
            print(f"起始日期: {result_all['start_date']}")
            print(f"结束日期: {result_all['end_date']}")
            print(f"持有天数: {result_all['days']} 天 ({result_all['years']} 年)")
            print(f"总收益率: {result_all['total_return']:+.2f}%")
            print(f"复合年化收益率 (CAGR): {result_all['cagr']:+.2f}%")

        # 计算最近一年的年化收益率 (精确365天)
        one_year_ago = datetime.now() - timedelta(days=365)
        df_1y = df[df['date'] >= pd.to_datetime(one_year_ago)].copy()
        result_1y = calculate_annual_return(df_1y)
        if result_1y:
            print(f"\n===== 最近一年年化收益率分析 (计算值) =====")
            print(f"起始日期: {result_1y['start_date']}")
            print(f"结束日期: {result_1y['end_date']}")
            print(f"持有天数: {result_1y['days']} 天 ({result_1y['years']} 年)")
            print(f"总收益率: {result_1y['total_return']:+.2f}%")
            print(f"复合年化收益率 (CAGR): {result_1y['cagr']:+.2f}%")

        # 计算2025年收益率
        mask = (df['date'] >= pd.to_datetime('2025-01-01')) & (df['date'] <= pd.to_datetime('2025-12-31'))
        df_2025 = df.loc[mask].reset_index(drop=True)
        result_2025 = calculate_annual_return(df_2025)
        if result_2025:
            print(f"\n===== 2025年收益率 =====")
            print(f"起始日期: {result_2025['start_date']}")
            print(f"结束日期: {result_2025['end_date']}")
            print(f"持有天数: {result_2025['days']} 天")
            print(f"总收益率: {result_2025['total_return']:+.2f}%")
        elif df_2025 is not None and len(df_2025) > 0:
            print(f"\n===== 2025年收益率 =====")
            print(f"2025年数据不足，无法计算完整年度收益")
        else:
            print(f"\n===== 2025年收益率 =====")
            print(f"未获取到2025年数据")

        # 保存到 CSV
        filename = f"fund_{fund_code}_nav.csv"
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        print(f"\n数据已保存到 {filename}")
    else:
        print("获取数据失败")


if __name__ == "__main__":
    # main()

    start_date = "2024-03-22"  # 起始日期
    end_date = datetime.now().strftime('%Y-%m-%d')

    # 获取所有纳斯达克基金
    df = list_nasdaq_funds()
    if df is not None and len(df) > 0:
        print(f"正在获取 {len(df)} 只基金从 {start_date} 到 {end_date} 的收益率...")

        results = []
        for idx, row in df.iterrows():
            code = row['code']
            name = row['name']
            fund_type = row['type']

            # 获取净值数据
            fund_df = get_fund_nav(code, start_date=start_date, end_date=end_date)
            if fund_df is not None and len(fund_df) >= 2:
                result = calculate_annual_return(fund_df)
                if result:
                    results.append({
                        'code': code,
                        'name': name,
                        'type': fund_type,
                        '起始日期': result['start_date'],
                        '结束日期': result['end_date'],
                        '持有天数': result['days'],
                        '总收益率': result['total_return'],
                        '年化收益率': result['cagr']
                    })

            # 进度提示
            if (idx + 1) % 10 == 0:
                print(f"已处理 {idx + 1}/{len(df)} 只基金...")

        # 转换为DataFrame并排序
        result_df = pd.DataFrame(results)
        result_df = result_df.sort_values('总收益率', ascending=False).reset_index(drop=True)

        print(f"\n===== 纳斯达克100指数基金收益率排名 ({start_date} 至今) =====")
        print(f"共 {len(result_df)} 只基金有完整数据\n")
        print(result_df.to_string(index=False))

        # 保存到CSV
        result_df.to_csv('nasdaq_funds_return.csv', index=False, encoding='utf-8-sig')
        print(f"\n数据已保存到 nasdaq_funds_return.csv")