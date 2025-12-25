# main.py (v2.2 - 多线程修复版)

import tkinter as tk
from tkinter import ttk, font, messagebox
from PIL import Image, ImageTk
import urllib.request
from urllib.parse import quote
import io
import threading
import queue

from data_loader import load_hero_database
from bp_logic import BPSimulator
import config

class BP_GUI:
    def __init__(self, root):
        self.root = root
        self.root.title("英雄联盟BP智能模拟器 (v2.2 - 流畅版)")
        self.root.geometry("1200x800")
        
        # --- 【关键修正 1】: 初始化用于线程通信的队列 ---
        self.image_queue = queue.Queue()
        
        self.hero_images = {}
        self.latest_cdn_version = "14.4.1"

        try:
            self.hero_db, self.alias_map = load_hero_database('e.xlsx_Sheet1_e.csv')
            if not self.hero_db: raise Exception("英雄数据库加载失败。")
            self.simulator = BPSimulator(self.hero_db, vars(config))
        except Exception as e:
            messagebox.showerror("启动错误", str(e)); self.root.destroy(); return

        self.bp_iterator = iter(config.BP_ORDER)
        self.current_action = None
        self.setup_ui()
        
        # --- 【关键修正 2】: 启动队列处理器，定期检查下载结果 ---
        self.root.after(100, self.process_image_queue)
        
        self.process_next_action()
        
    def _image_worker(self, hero_name, size, img_label, name_label):
        """【新】这是在后台线程中运行的工作函数"""
        try:
            hero_key = self.get_hero_key(hero_name)
            safe_hero_key = quote(hero_key)
            # --- USE THE NEW URL BELOW ---
            url = f"https://game.gtimg.cn/images/lol/act/img/champion/{safe_hero_key}.png"
            with urllib.request.urlopen(url, timeout=5) as response:
                image_data = response.read()
            
            img = Image.open(io.BytesIO(image_data)).resize(size, Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            # 将成功的结果放入队列
            self.image_queue.put(('success', photo, img_label, name_label, hero_name))
        except Exception as e:
            # 将失败的结果放入队列
            self.image_queue.put(('failure', None, img_label, name_label, hero_name))
            
    def process_image_queue(self):
        """【新】UI主线程的队列处理器，安全地更新界面"""
        try:
            while not self.image_queue.empty():
                status, image, img_label, name_label, hero_name = self.image_queue.get_nowait()
                if status == 'success':
                    img_label.config(image=image)
                    name_label.config(text="") # 有图就清空文字
                else: # 'failure'
                    # 图片加载失败，显示占位符和英雄名字
                    placeholder_size = (64,64) if img_label.winfo_width() > 40 else (32,32)
                    img_label.config(image=self.get_placeholder_image(placeholder_size))
                    name_label.config(text=hero_name)

        except queue.Empty:
            pass
        finally:
            # 持续轮询
            self.root.after(100, self.process_image_queue)

    def load_image_threaded(self, hero_name, img_label, name_label, size):
        """【新】启动一个新线程来加载图片，UI不会卡顿"""
        # 立即显示加载中状态
        img_label.config(image=self.get_placeholder_image(size))
        name_label.config(text="...") # 显示加载中的点
        
        thread = threading.Thread(target=self._image_worker, args=(hero_name, size, img_label, name_label))
        thread.daemon = True # 确保关闭窗口时线程会退出
        thread.start()

    def update_ui_state(self):
        """【重大更新】此函数现在不再直接加载图片，而是分派任务"""
        state = self.simulator.get_current_state()
        for team_side in ['blue', 'red']:
            # 更新Picks
            pick_displays = getattr(self, f"{team_side}_pick_displays")
            for i, pick_info in enumerate(state[team_side]['picks']):
                self.load_image_threaded(pick_info['name'], pick_displays[i]['img'], pick_displays[i]['name'], (64, 64))
            
            # 更新Bans
            ban_displays = getattr(self, f"{team_side}_ban_displays")
            for i, hero_name in enumerate(state[team_side]['bans']):
                self.load_image_threaded(hero_name, ban_displays[i]['img'], ban_displays[i]['name'], (32, 32))

    # ... 其他函数(get_hero_key, get_placeholder_image, setup_ui, etc.)基本保持不变 ...
    def get_hero_key(self, hero_name):
        hero_info = self.hero_db.get(hero_name)
        if hero_info and hero_info.get('key'): return hero_info['key']
        if hero_name == "悟空": return "MonkeyKing"
        return ''.join([word.capitalize() for word in hero_name.replace("'", "").split()])

    def get_placeholder_image(self, size):
        placeholder_key = f"placeholder_{size[0]}";
        if placeholder_key in self.hero_images: return self.hero_images[placeholder_key]
        img = Image.new('RGB', size, color='#2c2c2c'); photo = ImageTk.PhotoImage(img)
        self.hero_images[placeholder_key] = photo; return photo
        
    def setup_ui(self):
        self.title_font = font.Font(family="Arial", size=16, weight="bold")
        main_frame = ttk.Frame(self.root, padding="10"); main_frame.pack(fill=tk.BOTH, expand=True)
        self.status_label = ttk.Label(main_frame, text="欢迎", font=self.title_font, anchor="center"); self.status_label.pack(fill=tk.X, pady=10)
        bp_frame = ttk.Frame(main_frame); bp_frame.pack(fill=tk.X, pady=5)
        self._create_team_display(bp_frame, 'blue', "🔵 蓝色方"); self._create_team_display(bp_frame, 'red', "🔴 红色方")
        suggestion_frame = ttk.LabelFrame(main_frame, text="💡 AI 智能建议", padding="10"); suggestion_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        self.suggestion_text = tk.Text(suggestion_frame, wrap=tk.WORD, font=font.Font(family="Courier New", size=11), height=10, bg="#f0f0f0"); self.suggestion_text.pack(fill=tk.BOTH, expand=True)
        input_frame = ttk.Frame(main_frame); input_frame.pack(fill=tk.X, pady=10)
        ttk.Label(input_frame, text="输入英雄:", font=font.Font(family="Arial", size=12)).pack(side=tk.LEFT, padx=5)
        self.hero_input = ttk.Entry(input_frame, font=font.Font(family="Arial", size=12), width=20); self.hero_input.pack(side=tk.LEFT, padx=5); self.hero_input.bind("<Return>", lambda event: self.submit_action())
        self.role_var = tk.StringVar(); self.role_dropdown = ttk.OptionMenu(input_frame, self.role_var, "选择位置", *config.ROLES); self.role_dropdown.pack(side=tk.LEFT, padx=5); self.role_dropdown.configure(state=tk.DISABLED)
        self.submit_button = ttk.Button(input_frame, text="确定", command=self.submit_action); self.submit_button.pack(side=tk.LEFT, padx=10)

    def _create_team_display(self, parent, team_side, team_title):
        team_frame = ttk.LabelFrame(parent, text=team_title, padding="10"); team_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        pick_frame = ttk.Frame(team_frame); pick_frame.pack(fill=tk.X)
        setattr(self, f"{team_side}_pick_displays", [])
        for i in range(5):
            container = ttk.Frame(pick_frame, width=68, height=88); container.pack(side=tk.LEFT, padx=5, pady=5); container.pack_propagate(False)
            img_label = tk.Label(container, image=self.get_placeholder_image((64, 64)), background='#2c2c2c'); img_label.pack()
            name_label = ttk.Label(container, text="", anchor="center", font=font.Font(family="Arial", size=9, weight="bold"))
            name_label.pack(fill=tk.X)
            getattr(self, f"{team_side}_pick_displays").append({'img': img_label, 'name': name_label})
        ban_frame = ttk.Frame(team_frame); ban_frame.pack(fill=tk.X, pady=(10,0)); ttk.Label(ban_frame, text="BANS:", foreground="red").pack(anchor="center"); ban_image_frame = ttk.Frame(ban_frame); ban_image_frame.pack()
        setattr(self, f"{team_side}_ban_displays", [])
        for i in range(5):
            container = ttk.Frame(ban_image_frame); container.pack(side=tk.LEFT, padx=2)
            img_label = tk.Label(container, image=self.get_placeholder_image((32, 32))); img_label.pack()
            name_label = ttk.Label(container, text="", font=font.Font(family="Arial", size=7)); name_label.pack()
            getattr(self, f"{team_side}_ban_displays").append({'img': img_label, 'name': name_label})

    def process_next_action(self):
        try:
            self.current_action = next(self.bp_iterator)
            team, action, num = self.current_action
            action_text = "禁用 (BAN)" if action == 'ban' else "选择 (PICK)"; self.status_label.config(text=f"轮到: {team.upper()} 方 - 第 {num} 手 {action_text}")
            self.suggestion_text.delete(1.0, tk.END); self.hero_input.delete(0, tk.END); self.hero_input.focus_set()
            if action == 'pick':
                self.role_dropdown.configure(state=tk.NORMAL)
                role_to_pick = config.ROLES[(num - 1) % len(config.ROLES)]; self.role_var.set(role_to_pick)
                suggestions = self.simulator.suggest(team, role_to_pick); self.display_suggestions(suggestions)
            else:
                self.role_var.set("选择位置"); self.role_dropdown.configure(state=tk.DISABLED)
        except StopIteration:
            self.status_label.config(text="🎉 BP 阶段结束! 🎉"); self.hero_input.configure(state=tk.DISABLED); self.submit_button.configure(state=tk.DISABLED); messagebox.showinfo("流程结束", "所有Ban/Pick已经完成！")

    def submit_action(self):
        input_text = self.hero_input.get().strip().lower()
        if not input_text: return
        hero_name = self.alias_map.get(input_text)
        if not hero_name: messagebox.showerror("输入错误", f"找不到英雄: '{self.hero_input.get()}'"); return
        team, action, _ = self.current_action
        if hero_name not in self.simulator.get_available_heroes(): messagebox.showerror("操作失败", f"英雄 '{hero_name}' 已被选择或禁用。"); return
        if action == 'pick':
            role = self.role_var.get()
            if role == "选择位置": messagebox.showwarning("选择位置", "请为选择的英雄指定一个位置。"); return
            success, message = self.simulator.pick(team, hero_name, role)
        else: success, message = self.simulator.ban(team, hero_name)
        if success: self.update_ui_state(); self.process_next_action()
        else: messagebox.showerror("操作失败", message)
    
    def display_suggestions(self, suggestions):
        self.suggestion_text.delete(1.0, tk.END);
        if not suggestions: self.suggestion_text.insert(tk.END, "暂无特别建议，请根据局势自行判断。"); return
        for i, s in enumerate(suggestions[:15]): # Showing top 15 suggestions
            is_core = "!!!" in s['reason']
            name_tag = "core_strategy" if is_core else "name"
            score_tag = "core_strategy" if is_core else "score"
            
            self.suggestion_text.insert(tk.END, f"{i+1}. ", "")
            self.suggestion_text.insert(tk.END, f"{s['name']}", name_tag)
            self.suggestion_text.insert(tk.END, f" ({s['role']})", "role") # Display the suggested role
            self.suggestion_text.insert(tk.END, f" (推荐分: ", "")
            self.suggestion_text.insert(tk.END, f"{s['score']}", score_tag)
            self.suggestion_text.insert(tk.END, ")\n", "")
            self.suggestion_text.insert(tk.END, f"    理由: {s['reason']}\n\n", "reason")


if __name__ == "__main__":
    root = tk.Tk()
    app = BP_GUI(root)
    root.mainloop()
