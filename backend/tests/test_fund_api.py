"""
测试获取基金净值 - 使用东方财富 API
基金代码: 019736
"""
import json
import re
from datetime import datetime

import requests

fund_code = "019736"
print(f"测试基金代码: {fund_code}")
print("=" * 50)

# 方法1: 从 pingzhongdata 获取数据
url = f"http://fund.eastmoney.com/pingzhongdata/{fund_code}.js"
headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    "Referer": "http://fund.eastmoney.com/"
}

try:
    print(f"\n1. 请求: {url}")
    response = requests.get(url, headers=headers, timeout=10)
    print(f"   状态码: {response.status_code}")

    if response.status_code == 200:
        text = response.text

        # 提取基金名称
        name_match = re.search(r'fS_name\s*=\s*"([^"]+)"', text)
        fund_name = name_match.group(1) if name_match else "未知"
        print(f"   基金名称: {fund_name}")

        # 提取收益率
        returns = {}
        for period, label in [("syl_1y", "近1月"), ("syl_3y", "近3月"), ("syl_6y", "近6月"), ("syl_1n", "近1年")]:
            match = re.search(rf'{period}\s*=\s*"([^"]*)"', text)
            if match and match.group(1):
                returns[label] = float(match.group(1))
            else:
                returns[label] = None

        print(f"\n   收益率:")
        for label, value in returns.items():
            if value is not None:
                print(f"   {label}: {value:.2f}%")
            else:
                print(f"   {label}: 无数据")

        # 提取净值数据
        nav_match = re.search(r'Data_netWorthTrend\s*=\s*(\[.*?\]);', text, re.DOTALL)
        if nav_match:
            nav_data = json.loads(nav_match.group(1))
            print(f"\n   净值数据 (共 {len(nav_data)} 条):")
            if nav_data:
                latest = nav_data[-1]
                latest_date = datetime.fromtimestamp(latest['x'] / 1000).strftime('%Y-%m-%d')
                print(f"   最新净值日期: {latest_date}")
                print(f"   最新净值: {latest['y']:.4f}")
                print(f"   日增长率: {latest.get('equityReturn', 0):.2f}%")

                # 显示最近5天净值
                print(f"\n   最近5天净值:")
                for item in nav_data[-5:]:
                    date = datetime.fromtimestamp(item['x'] / 1000).strftime('%Y-%m-%d')
                    print(f"   {date}: {item['y']:.4f} ({item.get('equityReturn', 0):.2f}%)")

except Exception as e:
    print(f"   错误: {e}")

# 方法2: 获取基金列表
print("\n" + "=" * 50)
print("\n2. 获取纳斯达克相关基金:")

list_url = "http://fund.eastmoney.com/js/fundcode_search.js"
try:
    response = requests.get(list_url, timeout=10)
    if response.status_code == 200:
        text = response.text.replace('var r = ', '')
        pattern = r'"(\d{6})","([^"]+)","([^"]+)","([^"]+)","([^"]+)"'
        matches = re.findall(pattern, text)

        # 筛选纳斯达克相关
        nasdaq_funds = []
        for code, py_code, name, type_, _ in matches:
            if '纳斯达克' in name or 'nasdaq' in py_code.lower():
                nasdaq_funds.append({
                    'code': code,
                    'name': name,
                    'type': type_
                })

        print(f"   找到 {len(nasdaq_funds)} 只纳斯达克相关基金:")
        for f in nasdaq_funds[:10]:  # 只显示前10只
            print(f"   {f['code']} - {f['name']} ({f['type']})")
        if len(nasdaq_funds) > 10:
            print(f"   ... 还有 {len(nasdaq_funds) - 10} 只")

except Exception as e:
    print(f"   错误: {e}")

print("\n" + "=" * 50)
print("测试完成")
