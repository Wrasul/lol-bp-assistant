# rules.py

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

# ... (RuleContext 定义保持不变，为简洁省略) ...
@dataclass
class RuleContext:
    hero: Dict[str, Any]
    role: str
    ally_picks: List[Dict[str, Any]]
    enemy_picks: List[Dict[str, Any]]
    current_pick_number: int
    team_side: str
    config: Dict[str, Any]
    historical_data: List[Dict[str, Any]]
    hero_data: Dict[str, Any]
    synergies: Dict[str, List[str]]
    counters: Dict[str, List[str]]
    # --- NEW: 添加敌方ban人列表 ---
    enemy_bans: List[str]

def apply_all_rules(context: RuleContext) -> tuple[int, List[str]]:
    """应用所有规则并返回总分和原因列表。"""
    total_score = 0
    reasons = []

    # --- NEW: 添加了新的规则 ---
    rule_functions = [
        rule_infer_from_enemy_bans, # 新增！
        rule_synergy_with_allies,
        rule_counter_enemy_picks,
        rule_main_attribute_counter,
        rule_fill_core_engage,
        # ... (其他规则保持不变) ...
    ]

    for rule_func in rule_functions:
        try:
            score, reason = rule_func(context)
            if score != 0: total_score += score
            if reason: reasons.append(reason)
        except Exception:
            pass
    
    return total_score, reasons

# --- NEW: Ban位推断规则 ---
def rule_infer_from_enemy_bans(context: RuleContext) -> tuple[int, Optional[str]]:
    """规则: 从敌方第二轮Ban人推断其战术意图。"""
    # 此规则仅在第二轮pick时生效 (己方第4或第5手)
    if not (context.current_pick_number == 4 or context.current_pick_number == 5):
        return 0, None
    
    # 获取敌方第4、5个ban位
    second_phase_bans = context.enemy_bans[3:5]
    if len(second_phase_bans) < 2:
        return 0, None

    banned_attrs = []
    for hero_name in second_phase_bans:
        hero_info = context.hero_data.get(hero_name)
        if hero_info and hero_info.get('attributes'):
            banned_attrs.extend(hero_info['attributes']['mid_late'])

    # 如果敌方连续ban了两个“阵地”英雄
    if banned_attrs.count('阵地') >= 2:
        # 那么他们很可能要选“强开”，我方应该选“反手”或“Poke”来克制
        hero_attr = context.hero['attributes']['mid_late'][0]
        if hero_attr in ['反手', 'Poke']:
            return 65, "推断: 敌方Ban阵地, 预判其强开, 我方选反手/Poke"
            
    # 如果敌方连续ban了两个“强开”英雄
    if banned_attrs.count('强开') >= 2:
        # 那么他们很可能要选“阵地”或“Poke”，我方应该选“强开”来冲击
        hero_attr = context.hero['attributes']['mid_late'][0]
        if hero_attr == '强开':
            return 65, "推断: 敌方Ban强开, 预判其龟缩, 我方选强开冲击"

    return 0, None

# ... (rule_synergy_with_allies, rule_counter_enemy_picks 及其他旧规则保持不变，为简洁省略) ...
def rule_synergy_with_allies(context: RuleContext) -> tuple[int, Optional[str]]:
    score = 0
    synergy_reasons = []
    hero_name = context.hero['name']
    for ally in context.ally_picks:
        ally_name = ally['name']
        if ally_name in context.synergies and hero_name in context.synergies[ally_name]:
            score += 80
            synergy_reasons.append(f"强力组合: {hero_name} + {ally_name}")
        elif hero_name in context.synergies and ally_name in context.synergies[hero_name]:
            score += 80
            synergy_reasons.append(f"强力组合: {hero_name} + {ally_name}")
    return score, " | ".join(synergy_reasons) if synergy_reasons else None
def rule_counter_enemy_picks(context: RuleContext) -> tuple[int, Optional[str]]:
    score = 0
    counter_reasons = []
    hero_name = context.hero['name']
    if hero_name in context.counters:
        for enemy in context.enemy_picks:
            enemy_name = enemy['name']
            if enemy_name in context.counters[hero_name]:
                score += 70
                counter_reasons.append(f"克制选择: {hero_name} > {enemy_name}")
    for enemy in context.enemy_picks:
        enemy_name = enemy['name']
        if enemy_name in context.counters and hero_name in context.counters[enemy_name]:
             score -= 90
             counter_reasons.append(f"!!严重警告!!: 被 {enemy_name} 克制")
    return score, " | ".join(counter_reasons) if counter_reasons else None
def rule_main_attribute_counter(context: RuleContext) -> tuple[int, Optional[str]]:
    enemy_attrs = set(p['attributes']['mid_late'][0] for p in context.enemy_picks if p.get('attributes'))
    if not enemy_attrs: return 0, None
    counter_attrs = {context.config['ATTRIBUTE_COUNTER'].get(attr) for attr in enemy_attrs}
    hero_attrs = set(context.hero['attributes']['mid_late'])
    if counter_attrs.intersection(hero_attrs):
        return 50, f"阵容克制({list(hero_attrs)[0]}克制{list(enemy_attrs)})"
    return 0, None
def rule_fill_core_engage(context: RuleContext) -> tuple[int, Optional[str]]:
    core_roles = {'Top', 'Jungle', 'Mid'}
    core_picks = [p for p in context.ally_picks if p.get('role', '') in core_roles]
    core_attrs = set(p['attributes']['mid_late'][0] for p in core_picks if p.get('attributes'))
    if '强开' not in core_attrs and '强开' in context.hero['attributes']['mid_late']:
        if context.role in core_roles:
            return 45, "补全核心强开"
    return 0, None
def rule_composition_preference_3_2(context: RuleContext) -> tuple[int, Optional[str]]:
    if context.current_pick_number >= 4:
        ally_attrs = [p['attributes']['mid_late'][0] for p in context.ally_picks if p.get('attributes')]
        num_zone = ally_attrs.count('阵地')
        num_engage = ally_attrs.count('强开')
        hero_is_zone = '阵地' in context.hero['attributes']['mid_late']
        hero_is_engage = '强开' in context.hero['attributes']['mid_late']
        if hero_is_zone and num_zone == 2 and num_engage == 2: return 30, "达成3阵地2强开"
        if hero_is_engage and num_engage == 1 and num_zone == 3: return 30, "达成3阵地2强开"
    return 0, None
def rule_counter_enemy_composition(context: RuleContext) -> tuple[int, Optional[str]]:
    enemy_attrs = [p['attributes']['mid_late'][0] for p in context.enemy_picks if p.get('attributes')]
    num_zone = enemy_attrs.count('阵地')
    num_engage = enemy_attrs.count('强开')
    if num_zone >= 3 and num_engage >= 2 and 'Poke' in context.hero['attributes']['mid_late']:
        return 60, "Poke克制敌方铁桶阵"
    return 0, None
def rule_laning_phase_advantage(context: RuleContext) -> tuple[int, Optional[str]]:
    if context.role not in ['ADC', 'Support']: return 0, None
    enemy_adc = next((p for p in context.enemy_picks if p.get('role') == 'ADC'), None)
    enemy_supp = next((p for p in context.enemy_picks if p.get('role') == 'Support'), None)
    if not enemy_adc and not enemy_supp: return 0, None
    hero_laning_attr = context.hero['attributes']['laning'][0]
    if enemy_adc and enemy_adc.get('attributes') and hero_laning_attr == context.config['ATTRIBUTE_COUNTER'].get(enemy_adc['attributes']['laning'][0]):
        return 35, f"下路对线优势(克制{enemy_adc['name']})"
    if enemy_supp and enemy_supp.get('attributes') and hero_laning_attr == context.config['ATTRIBUTE_COUNTER'].get(enemy_supp['attributes']['laning'][0]):
        return 35, f"下路对线优势(克制{enemy_supp['name']})"
    return 0, None
def rule_pure_attribute_bonus(context: RuleContext) -> tuple[int, Optional[str]]:
    laning_attrs = context.hero['attributes']['laning']
    mid_late_attrs = context.hero['attributes']['mid_late']
    if len(laning_attrs) == 1 and laning_attrs == mid_late_attrs:
        return 20, f"纯粹{laning_attrs[0]}英雄"
    return 0, None
def rule_avoid_solo_poke_support(context: RuleContext) -> tuple[int, Optional[str]]:
    if context.role == 'Support' and 'Poke' in context.hero['attributes']['laning']:
        ally_laning_attrs = set(p['attributes']['laning'][0] for p in context.ally_picks if p.get('attributes'))
        if 'Poke' not in ally_laning_attrs:
            return -40, "警告:易形成孤立Poke辅助"
    return 0, None
def rule_pro_play_validation(context: RuleContext) -> tuple[int, Optional[str]]:
    for match in context.historical_data:
        if context.hero['name'] == match['picks'].get(context.role) and match['year'] >= 2021:
            return 25, f"S{match['year']}冠军{context.role}之选"
    return 0, None
def rule_prefer_late_pick_support(context: RuleContext) -> tuple[int, Optional[str]]:
    if context.role == 'Support' and context.current_pick_number <= 2:
        return -50, "警告:辅助位过早暴露"
    return 0, None
def rule_blue_side_first_pick_preference(context: RuleContext) -> tuple[int, Optional[str]]:
    if context.team_side == 'blue' and context.current_pick_number == 1:
        if context.role in ['Mid', 'Jungle', 'ADC']:
            return 15, "蓝方一选常规选择"
    return 0, None
def rule_laning_engage_vs_poke_nuance(context: RuleContext) -> tuple[int, Optional[str]]:
    enemy_laner = next((p for p in context.enemy_picks if p.get('role') == context.role), None)
    if not enemy_laner or not enemy_laner.get('attributes'): return 0, None
    hero_laning_attr = context.hero['attributes']['laning'][0]
    enemy_laning_attr = enemy_laner['attributes']['laning'][0]
    if hero_laning_attr == '强开' and enemy_laning_attr == 'Poke':
        base_score = 10
        ally_jg = next((p for p in context.ally_picks if p.get('role') == 'Jungle'), None)
        enemy_jg = next((p for p in context.enemy_picks if p.get('role') == 'Jungle'), None)
        if ally_jg and enemy_jg and ally_jg.get('attributes') and enemy_jg.get('attributes'):
            ally_jg_attr = ally_jg['attributes']['laning'][0]
            enemy_jg_attr = enemy_jg['attributes']['laning'][0]
            if ally_jg_attr == context.config['ATTRIBUTE_COUNTER'].get(enemy_jg_attr):
                base_score += 25
                return base_score, "强开对线(有打野优势)"
        return base_score, "强开对线(无打野优势)"
    return 0, None
def rule_counter_inflexible_pick(context: RuleContext) -> tuple[int, Optional[str]]:
    for enemy_hero_pick in context.enemy_picks:
        enemy_hero_info = context.hero_data.get(enemy_hero_pick['name'])
        if not enemy_hero_info or not enemy_hero_pick.get('attributes'): continue
        is_inflexible = len(enemy_hero_info.get('roles', [])) == 1
        if is_inflexible:
            inflexible_role = enemy_hero_info['roles'][0]
            if context.role == inflexible_role:
                hero_laning_attr = context.hero['attributes']['laning'][0]
                enemy_laning_attr = enemy_hero_pick['attributes']['laning'][0]
                counter_attr = context.config['ATTRIBUTE_COUNTER'].get(enemy_laning_attr)
                if counter_attr and hero_laning_attr == counter_attr:
                    return 75, f"!!战术机会!!: 对位克制锁定的{inflexible_role}({enemy_hero_pick['name']})"
    return 0, None
