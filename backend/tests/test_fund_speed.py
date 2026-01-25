"""
测试东方财富 API 速度并优化
"""
import asyncio
import json
import re
import time

import aiohttp
import requests

fund_codes = ["019736", "513300", "159202", "006729", "159656"]

print(f"测试 {len(fund_codes)} 只基金")
print("=" * 60)

# 方法1: 同步请求 (当前实现)
def get_fund_sync(code):
    url = f"http://fund.eastmoney.com/pingzhongdata/{code}.js"
    response = requests.get(url, timeout=10)
    text = response.text

    name_match = re.search(r'fS_name\s*=\s*"([^"]+)"', text)
    returns = {}
    for pattern, key in [('syl_1y', '1m'), ('syl_3y', '3m'), ('syl_6y', '6m'), ('syl_1n', '1y')]:
        match = re.search(rf'{pattern}\s*=\s*"([^"]*)"', text)
        returns[key] = float(match.group(1)) if match and match.group(1) else None

    nav_match = re.search(r'Data_netWorthTrend\s*=\s*(\[.*?\]);', text, re.DOTALL)
    nav_data = json.loads(nav_match.group(1)) if nav_match else []

    return name_match.group(1) if name_match else "", returns, len(nav_data)

print("\n【方法1】同步请求 (requests)")
start = time.time()
results = []
for code in fund_codes:
    name, returns, nav_count = get_fund_sync(code)
    results.append((code, name, returns, nav_count))
elapsed = time.time() - start
print(f"  总耗时: {elapsed:.3f} 秒")
print(f"  平均每只: {elapsed/len(fund_codes):.3f} 秒")

# 方法2: 异步请求 (aiohttp)
async def get_fund_async(session, code):
    url = f"http://fund.eastmoney.com/pingzhongdata/{code}.js"
    async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
        text = await response.text()

    name_match = re.search(r'fS_name\s*=\s*"([^"]+)"', text)
    returns = {}
    for pattern, key in [('syl_1y', '1m'), ('syl_3y', '3m'), ('syl_6y', '6m'), ('syl_1n', '1y')]:
        match = re.search(rf'{pattern}\s*=\s*"([^"]*)"', text)
        returns[key] = float(match.group(1)) if match and match.group(1) else None

    nav_match = re.search(r'Data_netWorthTrend\s*=\s*(\[.*?\]);', text, re.DOTALL)
    nav_data = json.loads(nav_match.group(1)) if nav_match else []

    return name_match.group(1) if name_match else "", returns, len(nav_data)

async def fetch_all_async(codes):
    async with aiohttp.ClientSession(
        headers={"User-Agent": "Mozilla/5.0", "Referer": "http://fund.eastmoney.com/"}
    ) as session:
        tasks = [get_fund_async(session, code) for code in codes]
        return await asyncio.gather(*tasks)

print("\n【方法2】异步请求 (aiohttp)")
start = time.time()
results_async = asyncio.run(fetch_all_async(fund_codes))
elapsed = time.time() - start
print(f"  总耗时: {elapsed:.3f} 秒")
print(f"  平均每只: {elapsed/len(fund_codes):.3f} 秒")

print("\n" + "=" * 60)
print("速度对比:")
print(f"  同步请求: {time.time() - start:.3f} 秒 (对比用)")
print(f"  异步请求: {elapsed:.3f} 秒")

# 测试单只基金
print("\n" + "=" * 60)
print("【单只基金测试】019736")
start = time.time()
name, returns, nav_count = get_fund_sync("019736")
elapsed = time.time() - start
print(f"  基金名称: {name}")
print(f"  收益率: {returns}")
print(f"  净值数据: {nav_count} 条")
print(f"  耗时: {elapsed:.3f} 秒")

print("\n" + "=" * 60)
