# /database/db_setup.py
# --- V2 - Upgrade Version ---

import sqlite3
import os
import sys

# --- 路径配置 (不变) ---
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(PROJECT_ROOT)
from shared_config import DB_FILE_PATH

# --- 我们不再使用一个巨大的SCHEMA字符串，而是分步执行 ---

def check_and_upgrade_schema(conn):
    """
    检查并升级数据库结构，而不是完全重建。
    """
    cursor = conn.cursor()
    print("--- 开始检查并升级数据库结构 ---")

    # 1. 检查 champions, champion_aliases, champion_roles, professional_matches 是否存在
    #    (我们假设它们是存在的，这里只处理出问题的表)

    # 2. 核心：检查 match_picks_bans 表的结构
    print("[检查 match_picks_bans 表]")
    try:
        # PRAGMA table_info('table_name') 可以获取表的所有列信息
        cursor.execute("PRAGMA table_info(match_picks_bans)")
        columns_info = cursor.fetchall()
        column_names = [info[1] for info in columns_info] # info[1] 是列名

        # 如果 'champion_id' 不在列名中，但 'champion_name' 在，说明是旧结构
        if 'champion_id' not in column_names and 'champion_name' in column_names:
            print("  - 检测到旧的表结构 (包含 champion_name 列)。准备执行升级...")
            
            # --- 微创手术流程 ---
            # a. 将旧表重命名
            cursor.execute("ALTER TABLE match_picks_bans RENAME TO match_picks_bans_old;")
            print("  - 步骤 a: 旧表已重命名为 match_picks_bans_old。")
            
            # b. 创建一个结构正确的新表
            cursor.execute("""
                CREATE TABLE match_picks_bans (
                    match_id INTEGER,
                    champion_id INTEGER NOT NULL,
                    team TEXT NOT NULL,
                    type TEXT NOT NULL,
                    phase INTEGER,
                    order_in_phase INTEGER,
                    FOREIGN KEY (match_id) REFERENCES professional_matches (id),
                    FOREIGN KEY (champion_id) REFERENCES champions (id)
                );
            """)
            print("  - 步骤 b: 已按新结构创建 match_picks_bans 表。")
            
            # c. (可选) 如果旧表里有数据，可以尝试迁移，但我们这里直接删除旧表
            #    因为之前的运行没有成功插入BP数据，所以旧表是空的。
            cursor.execute("DROP TABLE match_picks_bans_old;")
            print("  - 步骤 c: 已删除临时的旧表。")
            
            print("  - 升级成功！")
        elif 'champion_id' in column_names:
            print("  - 表结构已是最新，无需升级。")
        else:
            # 如果连 champion_name 都没有，说明表结构异常，最好还是重建
            raise Exception("表结构异常，需要手动检查。")

    except sqlite3.OperationalError as e:
        # 如果连 PRAGMA 都失败，说明表可能根本不存在，直接创建
        if "no such table" in str(e):
             print(f"  - 表 'match_picks_bans' 不存在，将直接创建...")
             cursor.execute("""
                CREATE TABLE match_picks_bans (
                    match_id INTEGER, champion_id INTEGER NOT NULL, team TEXT NOT NULL, 
                    type TEXT NOT NULL, phase INTEGER, order_in_phase INTEGER,
                    FOREIGN KEY (match_id) REFERENCES professional_matches (id),
                    FOREIGN KEY (champion_id) REFERENCES champions (id)
                );
             """)
             print("  - 新表创建成功。")
        else:
            raise e


def upgrade_database():
    """
    连接到数据库并执行升级检查。
    """
    if not os.path.exists(DB_FILE_PATH):
        print(f"错误: 数据库文件 {DB_FILE_PATH} 不存在。请先运行 import_all_data.py 创建基础数据。")
        return

    print(f"准备检查并升级数据库: {DB_FILE_PATH}")
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE_PATH)
        check_and_upgrade_schema(conn)
        conn.commit()
    except Exception as e:
        print(f"操作数据库时发生错误: {e}")
        if conn: conn.rollback() # 如果出错，回滚所有操作
    finally:
        if conn:
            conn.close()
            print("数据库连接已关闭。")

if __name__ == '__main__':
    upgrade_database()

