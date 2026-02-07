"""
YFinance 客户端 - 获取指数数据
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

# 检查yfinance是否可用
try:
    import pandas as pd
    import yfinance as yf

    YFINANCE_AVAILABLE = True
except ImportError:
    YFINANCE_AVAILABLE = False
    logger.warning("yfinance 未安装，指数统计功能不可用。请运行: pip install yfinance")

# 支持的指数列表
SUPPORTED_INDICES = {
    "^GSPC": {
        "name": "标普500",
        "display": "S&P 500",
        "description": "美国大型上市公司",
    },
    "^IXIC": {
        "name": "纳斯达克100",
        "display": "NASDAQ-100",
        "description": "纳斯达克非金融100强",
    },
    "XLK": {
        "name": "信息科技ETF",
        "display": "Technology ETF (XLK)",
        "description": "标普500信息科技板块",
    },
}


class YFinanceClient:
    """YFinance数据客户端"""

    def __init__(self):
        self.cache = {}
        self.cache_ttl = 3600  # 1小时缓存
        if not YFINANCE_AVAILABLE:
            logger.warning("yfinance 客户端初始化失败：yfinance 未安装")

    def get_supported_indices(self) -> Dict:
        """获取支持的指数列表"""
        if not YFINANCE_AVAILABLE:
            return {
                "success": False,
                "error": "yfinance 未安装，请运行: pip install yfinance",
            }
        return SUPPORTED_INDICES

    async def get_index_data(
        self,
        symbol: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> Dict:
        """
        获取指数历史数据

        Args:
            symbol: 指数代码 (^GSPC, ^IXIC, XLK等)
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)

        Returns:
            包含历史数据的字典
        """
        try:
            if not YFINANCE_AVAILABLE:
                return {
                    "success": False,
                    "error": "yfinance 未安装，请运行: pip install yfinance",
                }

            if symbol not in SUPPORTED_INDICES:
                return {"success": False, "error": f"不支持的指数: {symbol}"}

            # 设置日期范围
            if not end_date:
                end_date = datetime.now().strftime("%Y-%m-%d")
            if not start_date:
                # 默认获取最近5年的数据
                start_date = (datetime.now() - timedelta(days=5 * 365)).strftime(
                    "%Y-%m-%d"
                )

            # 获取数据
            ticker = yf.Ticker(symbol)
            df = ticker.history(start=start_date, end=end_date)

            if df.empty:
                return {"success": False, "error": f"无法获取{symbol}的数据"}

            # 提取收盘价
            df = df[["Close"]].rename(columns={"Close": "price"})
            df = df.reset_index()
            df["date"] = pd.to_datetime(df["Date"]).dt.strftime("%Y-%m-%d")

            # 计算基本统计
            prices = df["price"].values
            current_price = prices[-1]
            max_price = prices.max()
            min_price = prices.min()

            # 计算最大回撤
            max_drawdown = self._calculate_max_drawdown(prices)

            # 当前距离最高点的回撤幅度
            current_drawdown = (
                ((max_price - current_price) / max_price) * 100 if max_price > 0 else 0
            )

            return {
                "success": True,
                "symbol": symbol,
                "index_name": SUPPORTED_INDICES[symbol]["name"],
                "index_display": SUPPORTED_INDICES[symbol]["display"],
                "current_price": float(current_price),
                "max_price": float(max_price),
                "min_price": float(min_price),
                "max_drawdown": float(max_drawdown),
                "current_drawdown": float(current_drawdown),
                "price_change": float(prices[-1] - prices[0]),
                "price_change_pct": (
                    float((prices[-1] - prices[0]) / prices[0] * 100)
                    if prices[0] > 0
                    else 0
                ),
                "data": [
                    {"date": row["date"], "price": float(row["price"])}
                    for _, row in df.iterrows()
                ],
            }

        except Exception as e:
            logger.error(f"获取指数数据失败: {e}")
            return {"success": False, "error": str(e)}

    async def get_index_stats(
        self,
        symbol: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> Dict:
        """
        获取指数统计信息（年度、月度收益率等）

        Args:
            symbol: 指数代码
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            包含统计数据的字典
        """
        try:
            if not YFINANCE_AVAILABLE:
                return {
                    "success": False,
                    "error": "yfinance 未安装，请运行: pip install yfinance",
                }

            # 首先获取原始数据
            result = await self.get_index_data(symbol, start_date, end_date)

            if not result.get("success"):
                return result

            # 构建数据帧进行统计
            data = result["data"]
            df = pd.DataFrame(data)
            df["date"] = pd.to_datetime(df["date"])
            df["year"] = df["date"].dt.year
            df["month"] = df["date"].dt.month
            df["year_month"] = df["date"].dt.strftime("%Y-%m")

            # 按年统计
            yearly_stats = []
            for year in sorted(df["year"].unique()):
                year_data = df[df["year"] == year]
                if len(year_data) > 0:
                    start_price = year_data["price"].iloc[0]
                    end_price = year_data["price"].iloc[-1]
                    yearly_return = (
                        ((end_price - start_price) / start_price * 100)
                        if start_price > 0
                        else 0
                    )
                    yearly_stats.append(
                        {
                            "year": int(year),
                            "start_price": float(start_price),
                            "end_price": float(end_price),
                            "return_pct": float(yearly_return),
                            "high": float(year_data["price"].max()),
                            "low": float(year_data["price"].min()),
                        }
                    )

            # 按月统计（只返回有数据的月份）
            monthly_stats = []
            for year_month in sorted(df["year_month"].unique()):
                month_data = df[df["year_month"] == year_month]
                if len(month_data) > 0:
                    start_price = month_data["price"].iloc[0]
                    end_price = month_data["price"].iloc[-1]
                    monthly_return = (
                        ((end_price - start_price) / start_price * 100)
                        if start_price > 0
                        else 0
                    )
                    monthly_stats.append(
                        {
                            "year_month": year_month,
                            "start_price": float(start_price),
                            "end_price": float(end_price),
                            "return_pct": float(monthly_return),
                            "high": float(month_data["price"].max()),
                            "low": float(month_data["price"].min()),
                        }
                    )

            result["yearly_stats"] = yearly_stats
            result["monthly_stats"] = monthly_stats

            return result

        except Exception as e:
            logger.error(f"产生统计数据失败: {e}")
            return {"success": False, "error": str(e)}

    @staticmethod
    def _calculate_max_drawdown(prices: List[float]) -> float:
        """
        计算最大回撤

        Args:
            prices: 价格列表

        Returns:
            最大回撤百分比
        """
        if len(prices) < 2:
            return 0.0

        max_price = prices[0]
        max_drawdown = 0.0

        for price in prices:
            if price > max_price:
                max_price = price
            drawdown = (max_price - price) / max_price
            if drawdown > max_drawdown:
                max_drawdown = drawdown

        return max_drawdown * 100


# 全局客户端实例
_yfinance_client = None


def get_yfinance_client() -> YFinanceClient:
    """获取YFinance客户端单例"""
    global _yfinance_client
    if _yfinance_client is None:
        _yfinance_client = YFinanceClient()
    return _yfinance_client
