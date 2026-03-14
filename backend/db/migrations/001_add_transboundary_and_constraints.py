"""
数据库迁移脚本 001
添加 transboundary 字段和约束

变更内容：
1. heritage_sites 表添加 transboundary 列
2. heritage_sites 表添加 unique_number 唯一性约束
3. heritage_visits 表添加 id 主键列
4. heritage_visits 表添加 unique_number 唯一性约束
5. heritage_visits 表添加外键约束
"""

import os
import sqlite3
from datetime import datetime


def get_db_path():
    """获取数据库路径"""
    return os.getenv("DB_PATH", "life_track.db")


def migrate(db_path: str = None):
    """执行迁移"""
    db_path = db_path or get_db_path()

    print(f"开始迁移数据库: {db_path}")
    print(f"时间: {datetime.now().isoformat()}")
    print("-" * 50)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # 开启外键约束
        cursor.execute("PRAGMA foreign_keys = ON")

        # 1. 检查 transboundary 列是否存在
        cursor.execute("PRAGMA table_info(heritage_sites)")
        columns = [col[1] for col in cursor.fetchall()]

        if "transboundary" not in columns:
            print("1. 添加 transboundary 列到 heritage_sites...")
            cursor.execute(
                "ALTER TABLE heritage_sites ADD COLUMN transboundary INTEGER DEFAULT 0"
            )

            # 根据 country_zh 包含逗号来设置 transboundary 初始值
            cursor.execute(
                """
                UPDATE heritage_sites
                SET transboundary = CASE
                    WHEN country_zh LIKE '%,%' THEN 1
                    ELSE 0
                END
            """
            )
            print("   已更新 transboundary 值")
        else:
            print("1. transboundary 列已存在，跳过")

        # 2. 重建 heritage_sites 表以添加 unique_number 唯一约束
        print("2. 重建 heritage_sites 表（添加 unique_number 唯一约束）...")

        # 创建新表
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS heritage_sites_new (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                unique_number INTEGER NOT NULL UNIQUE,
                name_en TEXT NOT NULL,
                name_zh TEXT,
                short_description_en TEXT,
                short_description_zh TEXT,
                country_en TEXT,
                country_zh TEXT,
                category TEXT,
                date_inscribed INTEGER,
                longitude REAL,
                latitude REAL,
                area_hectares REAL,
                criteria_txt TEXT,
                danger INTEGER DEFAULT 0,
                transboundary INTEGER DEFAULT 0,
                secondary_dates TEXT,
                date_end INTEGER,
                danger_list TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        # 复制数据
        cursor.execute(
            """
            INSERT INTO heritage_sites_new (
                id, unique_number, name_en, name_zh, short_description_en,
                short_description_zh, country_en, country_zh, category,
                date_inscribed, longitude, latitude, area_hectares,
                criteria_txt, danger, transboundary, secondary_dates, date_end, danger_list, created_at
            )
            SELECT
                id, unique_number, name_en, name_zh, short_description_en,
                short_description_zh, country_en, country_zh, category,
                date_inscribed, longitude, latitude, area_hectares,
                criteria_txt, danger,
                CASE WHEN country_zh LIKE '%,%' THEN 1 ELSE 0 END as transboundary,
                secondary_dates, date_end, danger_list, created_at
            FROM heritage_sites
        """
        )

        # 删除旧表，重命名新表
        cursor.execute("DROP TABLE heritage_sites")
        cursor.execute("ALTER TABLE heritage_sites_new RENAME TO heritage_sites")
        print("   heritage_sites 表重建完成")

        # 3. 重建 heritage_visits 表
        print(
            "3. 重建 heritage_visits 表（添加 id 主键、unique_number 唯一约束、外键）..."
        )

        # 备份现有数据
        cursor.execute("SELECT unique_number, visit_date FROM heritage_visits")
        visits_data = cursor.fetchall()

        # 删除旧表
        cursor.execute("DROP TABLE IF EXISTS heritage_visits")

        # 创建新表
        cursor.execute(
            """
            CREATE TABLE heritage_visits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                unique_number INTEGER NOT NULL UNIQUE,
                visit_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (unique_number) REFERENCES heritage_sites(unique_number) ON DELETE CASCADE
            )
        """
        )

        # 恢复数据
        for unique_number, visit_date in visits_data:
            cursor.execute(
                "INSERT INTO heritage_visits (unique_number, visit_date) VALUES (?, ?)",
                (unique_number, visit_date),
            )
        print(f"   已恢复 {len(visits_data)} 条访问记录")

        # 4. 创建索引
        print("4. 创建索引...")
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_heritage_sites_unique_number ON heritage_sites(unique_number)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_heritage_sites_category ON heritage_sites(category)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_heritage_sites_country_zh ON heritage_sites(country_zh)"
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_heritage_visits_unique_number ON heritage_visits(unique_number)"
        )
        print("   索引创建完成")

        conn.commit()
        print("-" * 50)
        print("✅ 迁移完成!")

        # 验证
        cursor.execute("SELECT COUNT(*) FROM heritage_sites")
        sites_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM heritage_visits")
        visits_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM heritage_sites WHERE transboundary = 1")
        transboundary_count = cursor.fetchone()[0]

        print(f"   遗产总数: {sites_count}")
        print(f"   访问记录: {visits_count}")
        print(f"   跨国遗产: {transboundary_count}")

    except Exception as e:
        conn.rollback()
        print(f"❌ 迁移失败: {e}")
        raise
    finally:
        conn.close()


def rollback(db_path: str = None):
    """回滚迁移（仅用于测试）"""
    print("警告：回滚功能未实现，请手动恢复数据库")


if __name__ == "__main__":
    migrate()
