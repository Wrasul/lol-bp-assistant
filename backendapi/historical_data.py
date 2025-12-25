# historical_data.py

"""
存储过去5年（2019-2023）英雄联盟全球总决赛（S系列赛）
八强赛及以后阶段的比赛数据，重点记录胜利方的阵容。

数据来源: 基于公开的电竞维基和体育新闻网站的赛后数据综合整理。
(e.g., Fandom LoL Esports Wiki, etc.)
"""

WORLDS_WINNING_PICKS = [
    # 2023 - T1 (Winner)
    {'year': 2023, 'stage': 'Finals', 'team': 'T1', 'picks': {'Top': '亚托克斯', 'Jungle': '李青', 'Mid': '阿卡丽', 'ADC': '霞', 'Support': '洛'}},
    {'year': 2023, 'stage': 'Finals', 'team': 'T1', 'picks': {'Top': '永恩', 'Jungle': '李青', 'Mid': '塞拉斯', 'ADC': '韦鲁斯', 'Support': '烈娜塔·戈拉斯克'}},
    {'year': 2023, 'stage': 'Finals', 'team': 'T1', 'picks': {'Top': '亚托克斯', 'Jungle': '芮尔', 'Mid': '阿兹尔', 'ADC': '霞', 'Support': '巴德'}},
    {'year': 2023, 'stage': 'Semifinals', 'team': 'T1', 'picks': {'Top': '兰博', 'Jungle': '嘉文四世', 'Mid': '奥莉安娜', 'ADC': '韦鲁斯', 'Support': '烈娜塔·戈拉斯克'}},
    {'year': 2023, 'stage': 'Quarterfinals', 'team': 'T1', 'picks': {'Top': '阿卡丽', 'Jungle': '嘉文四世', 'Mid': '奥莉安娜', 'ADC': '霞', 'Support': '洛'}},

    # 2022 - DRX (Winner)
    {'year': 2022, 'stage': 'Finals', 'team': 'DRX', 'picks': {'Top': '亚托克斯', 'Jungle': '千珏', 'Mid': '阿兹尔', 'ADC': '韦鲁斯', 'Support': '黑默丁格'}},
    {'year': 2022, 'stage': 'Finals', 'team': 'DRX', 'picks': {'Top': '亚托克斯', 'Jungle': '蔚', 'Mid': '维克托', 'ADC': '凯特琳', 'Support': '拉克丝'}},
    {'year': 2022, 'stage': 'Finals', 'team': 'DRX', 'picks': {'Top': '亚托克斯', 'Jungle': '茂凯', 'Mid': '阿卡丽', 'ADC': '伊泽瑞尔', 'Support': '巴德'}},
    {'year': 2022, 'stage': 'Semifinals', 'team': 'DRX', 'picks': {'Top': '卡蜜尔', 'Jungle': '蔚', 'Mid': '塞拉斯', 'ADC': '伊泽瑞尔', 'Support': '悠米'}},

    # 2021 - EDG (Winner)
    {'year': 2021, 'stage': 'Finals', 'team': 'EDG', 'picks': {'Top': '凯南', 'Jungle': '赵信', 'Mid': '佐伊', 'ADC': '亚菲利欧', 'Support': '璐璐'}},
    {'year': 2021, 'stage': 'Finals', 'team': 'EDG', 'picks': {'Top': '男枪', 'Jungle': '嘉文四世', 'Mid': '瑞兹', 'ADC': '烬', 'Support': '蕾欧娜'}},
    {'year': 2021, 'stage': 'Finals', 'team': 'EDG', 'picks': {'Top': '杰斯', 'Jungle': '佛耶戈', 'Mid': '崔斯特', 'ADC': '卡莎', 'Support': '布隆'}},

    # 2020 - DWG (Winner)
    {'year': 2020, 'stage': 'Finals', 'team': 'DWG', 'picks': {'Top': '奥恩', 'Jungle': '伊芙琳', 'Mid': '辛德拉', 'ADC': '艾希', 'Support': '潘森'}},
    {'year': 2020, 'stage': 'Finals', 'team': 'DWG', 'picks': {'Top': '凯南', 'Jungle': '男枪', 'Mid': '卢锡安', 'ADC': '烬', 'Support': '布隆'}},

    # 2019 - FPX (Winner)
    {'year': 2019, 'stage': 'Finals', 'team': 'FPX', 'picks': {'Top': '普朗克', 'Jungle': '李青', 'Mid': '瑞兹', 'ADC': '希维尔', 'Support': '锤石'}},
    {'year': 2019, 'stage': 'Finals', 'team': 'FPX', 'picks': {'Top': '墨菲特', 'Jungle': '嘉文四世', 'Mid': '加里奥', 'ADC': '卡莎', 'Support': '诺提勒斯'}},
]
