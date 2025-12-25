# bp_logic.py

from rules import apply_all_rules, RuleContext
import historical_data
import synergy_data 
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

class BPSimulator:
    """
    BP模拟器的核心逻辑单元。
    """
    def __init__(self, hero_data, config):
        self.hero_data = hero_data
        self.config = config
        self.historical_data = historical_data.WORLDS_WINNING_PICKS
        self.synergies = synergy_data.SYNERGIES
        self.counters = synergy_data.COUNTERS
        
        self.bp_state = {
            'blue': {'bans': [], 'picks': []},
            'red': {'bans': [], 'picks': []}
        }

    def get_current_state(self):
        return self.bp_state

    def get_available_heroes(self):
        picked_or_banned = set(
            self.bp_state['blue']['bans'] + 
            self.bp_state['red']['bans'] + 
            [p['name'] for p in self.bp_state['blue']['picks']] + 
            [p['name'] for p in self.bp_state['red']['picks']]
        )
        return {name: data for name, data in self.hero_data.items() if name not in picked_or_banned and data.get('attributes') is not None}

    def pick(self, team, hero_name, role):
        if hero_name not in self.hero_data: return False, f"错误：英雄 '{hero_name}' 不存在。"
        pick_data = self.hero_data[hero_name].copy()
        pick_data['role'] = role
        self.bp_state[team]['picks'].append(pick_data)
        return True, f"[{team.upper()}] 选择了 [{role}]-[{hero_name}]"

    def ban(self, team, hero_name):
        if hero_name not in self.hero_data: return False, f"错误：英雄 '{hero_name}' 不存在。"
        self.bp_state[team]['bans'].append(hero_name)
        return True, f"[{team.upper()}] 禁用了 [{hero_name}]"

    def suggest(self, team_to_suggest):
        ally_team = self.bp_state[team_to_suggest]
        enemy_team_name = 'red' if team_to_suggest == 'blue' else 'blue'
        enemy_team = self.bp_state[enemy_team_name]
        available_heroes = self.get_available_heroes()
        
        suggestions = []

        locked_roles = set()
        for pick in ally_team['picks']:
            if len(pick.get('roles', [])) == 1:
                locked_roles.add(pick['role'])

        for name, hero_data in available_heroes.items():
            for role_to_pick in hero_data.get('roles', []):
                
                if role_to_pick in locked_roles:
                    continue

                # --- BUG FIX STARTS HERE ---
                # The 'enemy_bans' argument was missing and has now been added.
                context = RuleContext(
                    hero=hero_data,
                    role=role_to_pick,
                    ally_picks=ally_team['picks'],
                    enemy_picks=enemy_team['picks'],
                    current_pick_number=len(ally_team['picks']) + 1,
                    team_side=team_to_suggest,
                    config=self.config,
                    historical_data=self.historical_data,
                    hero_data=self.hero_data,
                    synergies=self.synergies,
                    counters=self.counters,
                    enemy_bans=enemy_team['bans']  # This was the missing argument
                )
                # --- BUG FIX ENDS HERE ---
                
                total_score, reasons = apply_all_rules(context)

                # We show suggestions even with a zero or negative score, 
                # as seeing bad options can also be informative.
                if reasons:
                    suggestions.append({
                        'name': name,
                        'role': role_to_pick,
                        'score': total_score,
                        'reason': ' | '.join(reasons)
                    })
        
        return sorted(suggestions, key=lambda x: x['score'], reverse=True)
