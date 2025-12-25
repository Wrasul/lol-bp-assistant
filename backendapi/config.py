# config.py

# 定义属性克制链
ATTRIBUTE_COUNTER = {'Poke': '强开', '强开': '阵地', '阵地': 'Poke'}

# 定义标准的5v5比赛BP顺序
# 格式: (阵营, 动作类型, 编号)
BP_ORDER = [
    ('blue', 'ban', 1), ('red', 'ban', 1),
    ('blue', 'ban', 2), ('red', 'ban', 2),
    ('blue', 'ban', 3), ('red', 'ban', 3),
    ('blue', 'pick', 1),
    ('red', 'pick', 1), ('red', 'pick', 2),
    ('blue', 'pick', 2), ('blue', 'pick', 3),
    ('red', 'pick', 3),
    ('red', 'ban', 4), ('blue', 'ban', 4),
    ('red', 'ban', 5), ('blue', 'ban', 5),
    ('red', 'pick', 4), ('blue', 'pick', 4),
    ('blue', 'pick', 5), ('red', 'pick', 5),
]

# 定义队伍的角色
ROLES = ['Top', 'Jungle', 'Mid', 'ADC', 'Support']

