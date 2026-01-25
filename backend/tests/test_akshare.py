"""
测试 akshare 获取基金净值
基金代码: 019736
"""
import akshare as ak
import pandas as pd

# 测试基金代码
fund_code = "019736"

print(f"测试基金代码: {fund_code}")
print("=" * 50)

try:
    # 方法1: fund_etf_hist_sina - 新浪ETF历史数据
    print("\n1. 测试 fund_etf_hist_sina:")
    df = ak.fund_etf_hist_sina(symbol=fund_code)
    print(df.head())
except Exception as e:
    print(f"  fund_etf_hist_sina 失败: {e}")

try:
    # 方法2: fund_nav - 基金净值
    print("\n2. 测试 fund_nav:")
    df = ak.fund_nav(code=f"TF{fund_code}")
    print(df.head())
except Exception as e:
    print(f"  fund_nav 失败: {e}")

try:
    # 方法3: fund_ggjj - 天天基金
    print("\n3. 测试 fund_ggjj:")
    df = ak.fund_ggjj(fund=f"{fund_code}")
    print(df.head())
except Exception as e:
    print(f"  fund_ggjj 失败: {e}")

try:
    # 方法4: fund_em_hs - 沪深ETF
    print("\n4. 测试 fund_em_hs:")
    df = ak.fund_em_hs()
    print(df.head())
    # 查找目标基金
    if fund_code in df['代码'].values:
        print(f"\n找到基金 {fund_code}:")
        print(df[df['代码'] == fund_code])
except Exception as e:
    print(f"  fund_em_hs 失败: {e}")

try:
    # 方法5: fund_em_pof - 基金行情
    print("\n5. 测试 fund_em_pof:")
    df = ak.fund_em_pof()
    print(df.head())
except Exception as e:
    print(f"  fund_em_pof 失败: {e}")

print("\n" + "=" * 50)
print("测试完成")
