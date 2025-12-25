# app.py

from flask import Flask, jsonify, request, render_template, abort
import config
from data_loader import load_hero_database_from_db
from bp_logic import BPSimulator
import os


app = Flask(__name__, template_folder='templates')

try:
    # --- 2. 直接调用新的函数，不再需要文件路径 ---
    hero_db, alias_map = load_hero_database_from_db()
    
    if not hero_db:
        # 给出更明确的指示
        print("FATAL: 无法从数据库加载英雄数据。请先运行 'python import_all_data.py' 来创建和填充数据库。")
        raise Exception("Failed to load hero database from SQLite.")
        
    simulator = BPSimulator(hero_db, vars(config))
    bp_iterator = iter(config.BP_ORDER)
    current_action = next(bp_iterator)
except Exception as e:
    print(f"FATAL: Could not start application. {e}")
    hero_db, simulator, bp_iterator, current_action = [None] * 4

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/all_data', methods=['GET'])
def get_all_data():
    """【API更新】现在为蓝红双方都提供建议。"""
    if not simulator: abort(500, description="Simulator not initialized.")
    
    state = simulator.get_current_state()
    
    # --- NEW: 为双方都计算建议 ---
    suggestions = {
        "blue": simulator.suggest('blue'),
        "red": simulator.suggest('red')
    }

    response = {
        "heroes": list(hero_db.values()),
        "bp_state": state,
        "current_action": { "team": current_action[0], "action": current_action[1], "num": current_action[2] },
        "suggestions": suggestions # 返回包含双方建议的对象
    }
    return jsonify(response)

# ... (perform_action 和 reset_simulator 保持不变, 为简洁省略) ...
@app.route('/api/action', methods=['POST'])
def perform_action():
    global current_action, bp_iterator
    if not simulator or current_action[0] == 'end':
        return jsonify({"success": False, "message": "Simulator not ready or BP has ended."}), 400
    data = request.json
    hero_name = data.get('hero_name')
    if not hero_name:
        return jsonify({"success": False, "message": "Hero name not provided."}), 400
    team, action_type, _ = current_action
    if action_type == 'pick':
        suggestions = simulator.suggest(team)
        best_suggestion = next((s for s in suggestions if s['name'] == hero_name), None)
        role = best_suggestion['role'] if best_suggestion else hero_db[hero_name]['roles'][0]
        success, message = simulator.pick(team, hero_name, role)
    else: # Ban
        success, message = simulator.ban(team, hero_name)
    if not success:
        return jsonify({"success": False, "message": message}), 400
    try:
        current_action = next(bp_iterator)
    except StopIteration:
        current_action = ("end", "end", 0)
    return jsonify({"success": True, "message": message})
@app.route('/api/reset', methods=['POST'])
def reset_simulator():
    global simulator, bp_iterator, current_action
    if not hero_db:
        return jsonify({"success": False, "message": "Cannot reset, database not loaded."}), 500
    simulator = BPSimulator(hero_db, vars(config))
    bp_iterator = iter(config.BP_ORDER)
    current_action = next(bp_iterator)
    return jsonify({"success": True, "message": "Simulator has been reset."})

if __name__ == '__main__':
    print("Backend server starting... Open http://127.0.0.1:5000 in your browser.")
    app.run(debug=False, port=5000)
