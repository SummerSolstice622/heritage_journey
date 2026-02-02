"""
持有基金 SQLite 数据库实现
"""

import os
import sqlite3
from datetime import datetime
from typing import List, Optional

# 加载 .env 文件
from dotenv import load_dotenv  # noqa: E402

load_dotenv(
    os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), ".env")
)  # noqa: E402

from .base import FundHolding  # noqa: E402
from .base import BaseHoldingDB, BaseSnapshotDB, HoldingSnapshot

# 从环境变量获取数据库路径
DB_PATH = os.getenv("DB_PATH", "life_track.db")


def init_fund_tables(db_path: str = ""):
    """初始化持有基金相关数据表"""
    path = db_path or DB_PATH
    conn = sqlite3.connect(path)
    cursor = conn.cursor()

    # 持有基金表 - fund_code 为主键
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS fund_holdings (
            fund_code TEXT NOT NULL PRIMARY KEY,
            fund_name TEXT NOT NULL,
            shares REAL NOT NULL DEFAULT 0,
            cost_price REAL NOT NULL DEFAULT 0,
            purchase_date TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """
    )

    # 持仓快照表（用于折线图）- 以日期为主键
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS fund_snapshots (
            date DATE PRIMARY KEY,
            total_value REAL NOT NULL DEFAULT 0,
            total_cost REAL NOT NULL DEFAULT 0,
            profit REAL NOT NULL DEFAULT 0,
            profit_rate REAL NOT NULL DEFAULT 0
        )
    """
    )

    conn.commit()
    conn.close()
    print(f"Fund holding tables initialized in {path}")


class SQLiteHoldingDB(BaseHoldingDB):
    """持有基金 SQLite 数据库实现"""

    def __init__(self, db_path: str = ""):
        self.db_path = db_path or DB_PATH
        # 确保表存在
        init_fund_tables(self.db_path)

    def _get_connection(self) -> sqlite3.Connection:
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _row_to_holding(self, row: sqlite3.Row) -> FundHolding:
        """将数据库行转换为 FundHolding 实例"""
        return FundHolding(
            fund_code=row["fund_code"],
            fund_name=row["fund_name"],
            shares=row["shares"],
            cost_price=row["cost_price"],
            purchase_date=row["purchase_date"] or "",
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def get_all_holdings(self) -> List[FundHolding]:
        """获取所有持有基金记录"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM fund_holdings ORDER BY created_at DESC")
            return [self._row_to_holding(row) for row in cursor.fetchall()]

    def add_holding(self, holding: FundHolding) -> int:
        """新增持有记录"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            now = datetime.now().isoformat()
            cursor.execute(
                """
                INSERT INTO fund_holdings (fund_code, fund_name, shares, cost_price, purchase_date, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    holding.fund_code,
                    holding.fund_name,
                    holding.shares,
                    holding.cost_price,
                    holding.purchase_date,
                    now,
                    now,
                ),
            )
            conn.commit()
            return cursor.lastrowid

    def update_holding(self, holding: FundHolding) -> bool:
        """更新持有记录"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            now = datetime.now().isoformat()
            cursor.execute(
                """
                UPDATE fund_holdings SET
                    fund_name = ?,
                    shares = ?,
                    cost_price = ?,
                    purchase_date = ?,
                    updated_at = ?
                WHERE fund_code = ?
            """,
                (
                    holding.fund_name,
                    holding.shares,
                    holding.cost_price,
                    holding.purchase_date,
                    now,
                    holding.fund_code,
                ),
            )
            conn.commit()
            return cursor.rowcount > 0

    def delete_holding(self, fund_code: str) -> bool:
        """删除持有记录"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM fund_holdings WHERE fund_code = ?", (fund_code,)
            )
            conn.commit()
            return cursor.rowcount > 0

    def get_holding_by_code(self, fund_code: str) -> Optional[FundHolding]:
        """按基金代码查询持有记录"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM fund_holdings WHERE fund_code = ?", (fund_code,)
            )
            row = cursor.fetchone()
            return self._row_to_holding(row) if row else None


class SQLiteSnapshotDB(BaseSnapshotDB):
    """持仓快照 SQLite 数据库实现"""

    def __init__(self, db_path: str = ""):
        self.db_path = db_path or DB_PATH

    def _get_connection(self) -> sqlite3.Connection:
        """获取数据库连接"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _row_to_snapshot(self, row: sqlite3.Row) -> HoldingSnapshot:
        """将数据库行转换为 HoldingSnapshot 实例"""
        return HoldingSnapshot(
            date=row["date"],
            total_value=row["total_value"],
            total_cost=row["total_cost"],
            profit=row["profit"],
            profit_rate=row["profit_rate"],
        )

    def save_snapshot(self, snapshot: HoldingSnapshot) -> bool:
        """保存每日快照"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT OR REPLACE INTO fund_snapshots (date, total_value, total_cost, profit, profit_rate)
                VALUES (?, ?, ?, ?, ?)
            """,
                (
                    snapshot.date,
                    snapshot.total_value,
                    snapshot.total_cost,
                    snapshot.profit,
                    snapshot.profit_rate,
                ),
            )
            conn.commit()
            return True

    def get_snapshots(
        self, start_date: str = "", end_date: str = ""
    ) -> List[HoldingSnapshot]:
        """获取快照列表"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            query = "SELECT * FROM fund_snapshots"
            params = []

            conditions = []
            if start_date:
                conditions.append("date >= ?")
                params.append(start_date)
            if end_date:
                conditions.append("date <= ?")
                params.append(end_date)

            if conditions:
                query += " WHERE " + " AND ".join(conditions)

            query += " ORDER BY date ASC"

            cursor.execute(query, params)
            return [self._row_to_snapshot(row) for row in cursor.fetchall()]


# ========== 数据库工厂函数 ==========


def get_holding_db(db_type: str = "") -> BaseHoldingDB:
    """
    获取持有基金数据库实例

    Args:
        db_type: 数据库类型，'sqlite' 或 'supabase'，默认为环境变量 DB_TYPE

    Returns:
        BaseHoldingDB 实例
    """
    db_type = db_type or os.getenv("DB_TYPE", "sqlite")

    if db_type == "supabase":
        from .supabase_db import SupabaseHoldingDB

        return SupabaseHoldingDB()
    else:
        return SQLiteHoldingDB()


def get_snapshot_db(db_type: str = "") -> BaseSnapshotDB:
    """
    获取持仓快照数据库实例

    Args:
        db_type: 数据库类型，'sqlite' 或 'supabase'，默认为环境变量 DB_TYPE

    Returns:
        BaseSnapshotDB 实例
    """
    db_type = db_type or os.getenv("DB_TYPE", "sqlite")

    if db_type == "supabase":
        from .supabase_db import SupabaseSnapshotDB

        return SupabaseSnapshotDB()
    else:
        return SQLiteSnapshotDB()
