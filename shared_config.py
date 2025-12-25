# shared_config.py

import os

# --- 共享配置 ---

# 定义项目的绝对根目录
# D:\wrasul\vscode\lol-bp-assistant
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# 定义数据库文件夹路径
# D:\wrasul\vscode\lol-bp-assistant\database
DATABASE_DIR = os.path.join(PROJECT_ROOT, 'database')

# 定义数据库文件的最终、唯一路径
# D:\wrasul\vscode\lol-bp-assistant\database\lol_bp.db
DB_FILE_PATH = os.path.join(DATABASE_DIR, 'lol_bp.db')

# 确保数据库所在的文件夹存在
os.makedirs(DATABASE_DIR, exist_ok=True)

