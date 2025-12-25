import pandas as pd
import sys
import io

# 设置标准输出编码为utf-8，解决终端中文乱码
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

class BPSimulator:
    def __init__(self, hero_file_path, role_data):
        """
        初始化模拟器
        :param hero_file_path: 您提供的包含英雄和分类的CSV文件路径
        :param role_data: 包含英雄分路信息的字典
        """
        self.hero_data = self._load_hero_data(hero_file_path, role_data)
        self.bp_state = {
            'blue_bans': [], 'red_bans': [],
            'blue_picks': [], 'red_picks': []
        }
        self.ATTRIBUTE_COUNTER = {'Poke': '强开', '强开': '阵地', '阵地': 'Poke'}
        self.PICK_ORDER = [
            ('blue', 1), ('red', 1), ('red', 2), ('blue', 2), ('blue', 3), ('red', 3), # P1
            ('red', 4), ('blue', 4), ('blue', 5), ('red', 5) # P2
        ]
        self.BAN_ORDER_P1 = [('blue', 1), ('red', 1), ('blue', 2), ('red', 2), ('blue', 3), ('red', 3)]
        self.BAN_ORDER_P2 = [('red', 4), ('blue', 4), ('red', 5), ('blue', 5)]

    #    修改 _load_hero_data 方法，增加列存在性检查
    def _load_hero_data(self, file_path, role_data):
        """从CSV加载英雄数据并合并分路信息"""
        # 读取CSV时指定gb2312编码
        df = pd.read_csv(file_path, encoding='gb2312')
        
        # 检查必要的列是否存在
        required_columns = ['英雄名', '分类']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            raise ValueError(f"CSV文件缺少必要的列: {', '.join(missing_columns)}")
        
        heroes = {}
        for index, row in df.iterrows():
            hero_name = row['英雄名']
            # 支持一个英雄拥有多个属性，用'/'分隔
            attributes = [attr.strip() for attr in row['分类'].split('/')]
            heroes[hero_name] = {
                'name': hero_name,
                'attributes': attributes,
                # 从role_data中获取分路，如果找不到则默认为'Unknown'
                'roles': role_data.get(hero_name, ['Unknown'])
            }
        return heroes

    # 其余方法保持不变...
    def get_available_heroes(self):
        """获取当前可用的英雄池"""
        picked_or_banned = set(
            [p['name'] for p in self.bp_state['blue_picks']] +
            [p['name'] for p in self.bp_state['red_picks']] +
            self.bp_state['blue_bans'] + self.bp_state['red_bans']
        )
        return {name: data for name, data in self.hero_data.items() if name not in picked_or_banned}

    def _get_team_attributes(self, picks):
        """获取一个队伍所有英雄的属性集合"""
        attrs = set()
        for hero in picks:
            attrs.update(hero['attributes'])
        return list(attrs)

    def suggest(self, team_to_suggest, available_heroes):
        """
        生成BP建议的核心方法
        :param team_to_suggest: 'blue' 或 'red'
        :return: 一个包含建议英雄和理由的列表
        """
        ally_picks = self.bp_state[f'{team_to_suggest}_picks']
        enemy_team = 'red' if team_to_suggest == 'blue' else 'blue'
        enemy_picks = self.bp_state[f'{enemy_team}_picks']
        
        suggestions = []

        # 1. 核心克制逻辑：找出能克制对方阵容的英雄
        enemy_attributes = self._get_team_attributes(enemy_picks)
        counter_attributes = {self.ATTRIBUTE_COUNTER.get(attr) for attr in enemy_attributes if self.ATTRIBUTE_COUNTER.get(attr)}
        
        for name, data in available_heroes.items():
            score = 0
            reason = []

            # 规则：属性克制
            hero_attrs = set(data['attributes'])
            if counter_attributes.intersection(hero_attrs):
                score += 50
                reason.append(f"属性克制 (我方 {list(hero_attrs)} 克制 敌方 {enemy_attributes})")

            # 规则：满足阵容需求 (上中野必须有强开)
            # (这是一个简化版检查，实际应用中会更复杂)
            current_roles = {p['role'] for p in ally_picks}
            if len(ally_picks) >= 2 and '强开' not in self._get_team_attributes(ally_picks):
                 if '强开' in hero_attrs and any(r in ['Top', 'Jungle', 'Mid'] for r in data['roles']):
                    score += 30
                    reason.append("满足阵容需求 (队伍需要强开)")
            
            # 规则：辅助不能作为单独的poke存在
            if 'Support' in data['roles'] and 'Poke' in hero_attrs and 'Poke' not in self._get_team_attributes(ally_picks):
                score -= 20 # 轻微惩罚，避免选出孤立的poke辅助
                reason.append("注意：可能形成孤立Poke辅助")

            # 重点策略分析：中上摇摆与后手Counter
            if team_to_suggest == 'blue' and len(ally_picks) == 3 and 'Mid' in data['roles']:
                enemy_mid = next((p for p in enemy_picks if p['role'] == 'Mid'), None)
                ally_top = next((p for p in ally_picks if p['role'] == 'Top'), None)

                if enemy_mid and ally_top:
                    enemy_mid_attrs = set(enemy_mid['attributes'])
                    ally_top_attrs = set(ally_top['attributes'])
                    
                    if self.ATTRIBUTE_COUNTER.get(list(ally_top_attrs)[0]) in enemy_mid_attrs:
                        mid_counter_attrs = {self.ATTRIBUTE_COUNTER.get(attr) for attr in enemy_mid_attrs}
                        if mid_counter_attrs.intersection(hero_attrs):
                            score += 100
                            reason.append(f"!!核心策略!!: 我方中路({list(hero_attrs)})克制敌方中路({list(enemy_mid_attrs)})，"
                                          f"即使我方上路({list(ally_top_attrs)})被counter，也能通过中野辐射边路找回优势。")

            if score > 0:
                suggestions.append({'name': name, 'score': score, 'reason': ' | '.join(reason)})
        
        return sorted(suggestions, key=lambda x: x['score'], reverse=True)

    def pick(self, team, hero_name, role):
        """执行选人动作"""
        if hero_name in self.hero_data:
            pick_data = self.hero_data[hero_name].copy()
            pick_data['role'] = role
            self.bp_state[f'{team}_picks'].append(pick_data)
            print(f"-> [{team.upper()}] 选择了 [{role}]-[{hero_name}]")
        else:
            print(f"错误：找不到英雄 {hero_name}")
            
    def ban(self, team, hero_name):
        """执行禁人动作"""
        self.bp_state[f'{team}_bans'].append(hero_name)
        print(f"-> [{team.upper()}] 禁用了 [{hero_name}]")

# --- 程序运行部分 ---

# 1. 准备英雄分路数据
champion_roles = {
    '亚托克斯': ['Top'], '阿狸': ['Mid'], '阿卡丽': ['Mid', 'Top'], '亚历斯塔': ['Support'],
    '阿木木': ['Jungle'], '艾尼维亚': ['Mid'], '艾希': ['ADC'], '奥瑞利安·索尔': ['Mid'],
    '阿兹尔': ['Mid'], '布里茨': ['Support'], '凯特琳': ['ADC'], '卡蜜尔': ['Top'],
    '伊泽瑞尔': ['ADC'], '嘉文四世': ['Jungle'], '杰斯': ['Mid', 'Top'], '烬': ['ADC'],
    '金克丝': ['ADC'], '卡莎': ['ADC'], '蕾欧娜': ['Support'], '卢锡安': ['ADC', 'Mid'],
    '墨菲特': ['Top'], '厄运小姐': ['ADC'], '莫甘娜': ['Support', 'Mid'], '诺提勒斯': ['Support'],
    '奥莉安娜': ['Mid'], '雷恩加尔': ['Jungle'], '锐雯': ['Top'], '赛娜': ['Support', 'ADC'],
    '塞拉斯': ['Mid'], '锤石': ['Support'], '崔丝塔娜': ['ADC', 'Mid'], '薇恩': ['ADC', 'Top'],
    '悟空': ['Jungle', 'Top'], '霞': ['ADC'], '亚索': ['Mid', 'Top'], '劫': ['Mid'],
    '佐伊': ['Mid'], '婕拉': ['Support'], '维克托': ['Mid'], '永恩': ['Mid', 'Top'],
    '奎桑提': ['Top'], '芮尔': ['Support'], '佛耶戈': ['Jungle'], '格温': ['Top']
}

# 2. 初始化模拟器
try:
    simulator = BPSimulator('e.csv', champion_roles)
    
    # 3. 模拟BP过程
    print("--- BP阶段开始 ---")
    
    # 示例: 蓝色方B1选择
    print("\n--- BLUE TEAM 第1手选择 ---")
    available = simulator.get_available_heroes()
    suggestions = simulator.suggest('blue', available)
    print("给蓝色方的建议:")
    for s in suggestions[:5]: # 显示前5个建议
        print(f"  - {s['name']} (分数: {s['score']}): {s['reason']}")
    
    # 模拟玩家做出选择
    simulator.pick('blue', '杰斯', 'Mid')

    print("\n--- RED TEAM 第1, 2手选择 ---")
    simulator.pick('red', '阿狸', 'Mid') # 红色方选择
    available = simulator.get_available_heroes()
    suggestions = simulator.suggest('red', available)
    print("给红色方的建议:")
    for s in suggestions[:5]:
        print(f"  - {s['name']} (分数: {s['score']}): {s['reason']}")
    simulator.pick('red', '嘉文四世', 'Jungle')


except FileNotFoundError:
    print("错误: 'e.csv' 文件未找到。请确保文件路径正确。")
except Exception as e:
    print(f"发生错误: {e}")