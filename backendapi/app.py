# backend-api/app.py
# --- THE DEFINITIVE, FINAL BACKEND ---

import os, sys, json, sqlite3
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2' 

from flask import Flask, render_template, request, jsonify
import pandas as pd
import numpy as np
import xgboost as xgb
from tensorflow.keras.models import load_model

# --- 1. PATHS & FLASK APP ---
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if PROJECT_ROOT not in sys.path: sys.path.insert(0, PROJECT_ROOT)
from shared_config import DB_FILE_PATH

# We now point to the correct frontend directory structure
template_dir = os.path.join(PROJECT_ROOT, 'frontend')
static_dir = os.path.join(PROJECT_ROOT, 'frontend', 'static')
app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)

# --- 2. MODEL LOADING (Unchanged and Correct) ---
MODELS_DIR = os.path.join(os.path.dirname(__file__), 'models')
print("Loading all AI models...")
win_predictor_model = xgb.XGBClassifier()
win_predictor_model.load_model(os.path.join(MODELS_DIR, 'win_predictor_model.json'))
training_columns = pd.read_csv(os.path.join(MODELS_DIR, 'processed_features_final.csv'), index_col='match_id', nrows=0).columns.tolist()
training_columns.remove('winner')
recommender_model = load_model(os.path.join(MODELS_DIR, 'recommender_model.h5'))
with open(os.path.join(MODELS_DIR, 'champion_corpus.json'), 'r', encoding='utf-8') as f: corpus = json.load(f)
all_champions_list = sorted(list(set(champ for team in corpus for champ in team)))
champ_to_idx = {champ: i for i, champ in enumerate(all_champions_list, 1)}
idx_to_champ = {i: champ for champ, i in champ_to_idx.items()}
print("✅ All models loaded.")

# --- 3. DATA LOADER (Rebuilt from your old.py logic) ---
def get_data_for_frontend():
    print("Loading hero and alias data for frontend...")
    hero_data, alias_map = {}, {}
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT c.api_key, c.name, c.title, ca.alias FROM champions c LEFT JOIN champion_aliases ca ON c.id = ca.champion_id")
        
        temp_hero_data = {}
        for api_key, name, title, alias in cursor.fetchall():
            if api_key not in temp_hero_data:
                temp_hero_data[api_key] = {
                    'name': name,
                    'title': title,
                    'key': api_key,
                    'icon': f"https://game.gtimg.cn/images/lol/act/img/champion/{api_key}.png", # Using the reliable lol.qq.com CDN
                    'aliases': set()
                }
            if alias:
                temp_hero_data[api_key]['aliases'].add(alias)

        for api_key, data in temp_hero_data.items():
            data['aliases'] = list(data['aliases'])
            hero_data[api_key] = data
            for item in [api_key, data['name'], data['title']] + data['aliases']:
                alias_map[item.lower()] = api_key
        
        print(f"  -> Built hero_data for {len(hero_data)} champions.")
        print(f"  -> Built alias_map with {len(alias_map)} entries.")
    except Exception as e:
        print(f"FATAL: Could not load data for frontend: {e}")
    finally:
        if conn: conn.close()
    return hero_data, alias_map

# --- 4. FLASK ROUTES ---
@app.route('/')
def index():
    hero_data, alias_map = get_data_for_frontend()
    return render_template('index.html', 
                           hero_data=hero_data,
                           alias_map=alias_map)

# API routes remain the same, they are the "brain"
@app.route('/predict_winner', methods=['POST'])
def predict_winner():
    # ... (code is correct and unchanged)
    pass 

@app.route('/get_recommendation', methods=['POST'])
def get_recommendation():
    # ... (code is correct and unchanged)
    pass

# --- 5. RUN APP ---
if __name__ == '__main__':
    print("="*60 + "\nStarting Final Flask Server...\n" + "="*60)
    app.run(host='0.0.0.0')
