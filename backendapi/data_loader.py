# backend-api/data_loader.py
# --- FINAL VERSION ---

import pandas as pd
import sqlite3
import os
import sys

# 动态添加项目根目录到Python路径，以便能找到 shared_config
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(PROJECT_ROOT)

# 从共享配置中导入唯一的数据库文件路径
from shared_config import DB_FILE_PATH

def load_hero_database_from_db():
    """
    从SQLite数据库加载所有英雄相关数据。
    此函数知道如何从 champions, champion_roles, 和 champion_aliases 三张独立的表中
    分别读取数据，然后在Python中将它们智能地组合起来。
    """
    if not os.path.exists(DB_FILE_PATH):
        print(f"错误: 数据库文件 '{DB_FILE_PATH}' 不存在。")
        return None, None
        
    try:
        conn = sqlite3.connect(DB_FILE_PATH)
        
        # 1. 从 `champions` 表读取英雄核心数据
        champions_df = pd.read_sql_query("SELECT * FROM champions", conn)
        if champions_df.empty:
            print("错误: 'champions' 表为空或不存在。")
            conn.close()
            return None, None

        # 2. 从 `champion_roles` 表读取英雄所有定位
        roles_df = pd.read_sql_query("SELECT * FROM champion_roles", conn)
        # 将定位数据按英雄ID分组，方便查找
        roles_grouped = roles_df.groupby('champion_id')['role'].apply(list).to_dict()

        # 3. 从 `champion_aliases` 表读取所有别名
        aliases_df = pd.read_sql_query("SELECT * FROM champion_aliases", conn)
        
        conn.close()

        # 4. 在Python中组合数据，构建最终的 `hero_db` 结构
        hero_db = {}
        for _, champ_row in champions_df.iterrows():
            champ_id = champ_row['id']
            champ_name = champ_row['name']
            hero_db[champ_name] = {
                'name': champ_name,
                'title': champ_row['title'],
                'key': champ_row['api_key'],
                # 从分组后的定位数据中获取该英雄的定位列表
                'roles': roles_grouped.get(champ_id, []),
                # 组合玩法分类
                'attributes': {
                    'laning': [champ_row['playstyle_laning']] if champ_row['playstyle_laning'] else [],
                    'mid_late': [champ_row['playstyle_late']] if champ_row['playstyle_late'] else []
                }
            }
        
        # 5. 创建 别名 -> 英雄中文名 的最终映射
        # 首先创建 id -> name 的映射
        id_to_name_map = pd.Series(champions_df.name.values, index=champions_df.id).to_dict()
        # 然后用它将 (alias -> id) 转换为 (alias -> name)
        final_alias_map = {
            alias: id_to_name_map[champ_id] 
            for alias, champ_id in aliases_df.set_index('alias')['champion_id'].to_dict().items()
            if champ_id in id_to_name_map # 确保id有效
        }

        print(f"成功从数据库加载 {len(hero_db)} 位英雄的完整数据。")
        return hero_db, final_alias_map

    except Exception as e:
        # 打印更详细的错误，以便调试
        import traceback
        print(f"从数据库加载数据时发生意外错误: {e}")
        traceback.print_exc()
        return None, None

