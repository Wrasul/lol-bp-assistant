# backend-api/import_all_data.py

import sqlite3
import pandas as pd
import os
import json

# --- 1. 数据源 (将您提供的所有数据集中在这里) ---

# 源1: 来自 data_loader.py 的英雄API Key和别名
HERO_RAW_DATA = {
    '亚托克斯': {'title': '暗裔剑魔', 'key': 'Aatrox', 'aliases': ['aatrox', 'jj', '剑魔']},
    '阿狸': {'title': '九尾妖狐', 'key': 'Ahri', 'aliases': ['ahri', 'hl', '狐狸']},
    '阿卡丽': {'title': '离群之刺', 'key': 'Akali', 'aliases': ['akali', 'akl', '阿卡利']},
    '阿克尚': {'title': '影哨', 'key': 'Akshan', 'aliases': ['akshan', 'aks']},
    '亚历斯塔': {'title': '牛头酋长', 'key': 'Alistar', 'aliases': ['alistar', 'nt', '牛头', '老牛']},
    '阿木木': {'title': '殇之木乃伊', 'key': 'Amumu', 'aliases': ['amumu', 'mm', '木木']},
    '艾尼维亚': {'title': '冰晶凤凰', 'key': 'Anivia', 'aliases': ['anivia', 'bf', '冰鸟']},
    '安妮': {'title': '黑暗之女', 'key': 'Annie', 'aliases': ['annie', 'an']},
    '亚菲利欧': {'title': '残月之肃', 'key': 'Aphelios', 'aliases': ['aphelios', 'yfl', '月男', '无E烦', '厄斐琉斯', '亚飞', 'efls', '亚非']},
    '艾希': {'title': '寒冰射手', 'key': 'Ashe', 'aliases': ['ashe', 'hx', '寒冰']},
    '奥瑞利安·索尔': {'title': '铸星龙王', 'key': 'AurelionSol', 'aliases': ['aurelionsol', 'lw', '龙王', '索尔']},
    '阿兹尔': {'title': '沙漠皇帝', 'key': 'Azir', 'aliases': ['azir', 'smhd', '黄鸡', '沙皇']},
    '亚恒': {'title': '不落魔锋', 'key': 'Zaahen', 'aliases': ['暗裔', '复活', '']},
    '巴德': {'title': '星界游神', 'key': 'Bard', 'aliases': ['bard', 'bd']},
    '卑尔维斯': {'title': '虚空女皇', 'key': 'Belveth', 'aliases': ['belveth', 'xkqh', '虚空鱼', '巴掌鱼', '女王']},
    '布里茨': {'title': '蒸汽机器人', 'key': 'Blitzcrank', 'aliases': ['blitzcrank', 'jq', '机器人']},
    '布兰德': {'title': '复仇焰魂', 'key': 'Brand', 'aliases': ['brand', 'hn', '火男', '布兰德']},
    '布隆': {'title': '弗雷尔卓德之心', 'key': 'Braum', 'aliases': ['braum', 'bl']},
    '凯特琳': {'title': '皮城女警', 'key': 'Caitlyn', 'aliases': ['caitlyn', 'nj', '女警', '皮城警察']},
    '卡蜜尔': {'title': '青钢影', 'key': 'Camille', 'aliases': ['camille', 'qgy', '钢筋女', '卡密尔']},
    '卡西奥佩娅': {'title': '魔蛇之拥', 'key': 'Cassiopeia', 'aliases': ['cassiopeia', 'sn', '蛇女']},
    '科加斯': {'title': '虚空恐惧', 'key': 'Chogath', 'aliases': ['chogath', 'dcz', '大虫子', '虫子']},
    '库奇': {'title': '英勇投弹手', 'key': 'Corki', 'aliases': ['corki', 'fj', '飞机']},
    '德莱厄斯': {'title': '诺克萨斯之手', 'key': 'Darius', 'aliases': ['darius', 'ns', '诺手', '断头台']},
    '黛安娜': {'title': '皎月女神', 'key': 'Diana', 'aliases': ['diana', 'jy', '皎月']},
    '德莱文': {'title': '荣耀行刑官', 'key': 'Draven', 'aliases': ['draven', 'dlw']},
    '蒙多医生': {'title': '祖安狂人', 'key': 'DrMundo', 'aliases': ['drmundo', 'md', '蒙多']},
    '艾克': {'title': '时间刺客', 'key': 'Ekko', 'aliases': ['ekko', 'ak']},
    '伊莉丝': {'title': '蜘蛛女皇', 'key': 'Elise', 'aliases': ['elise', 'zz', '蜘蛛']},
    '伊芙琳': {'title': '痛苦之拥', 'key': 'Evelynn', 'aliases': ['evelynn', 'yg', '寡妇']},
    '伊泽瑞尔': {'title': '探险家', 'key': 'Ezreal', 'aliases': ['ezreal', 'ez', 'ezreal', '小黄毛']},
    '费德提克': {'title': '远古恐惧', 'key': 'Fiddlesticks', 'aliases': ['fiddlesticks', 'dcr', '稻草人', 'fidd']},
    '菲奥娜': {'title': '无双剑姬', 'key': 'Fiora', 'aliases': ['fiora', 'jj', '剑姬']},
    '菲兹': {'title': '潮汐海灵', 'key': 'Fizz', 'aliases': ['fizz', 'xyr', '小鱼人', '鱼人']},
    '加里奥': {'title': '正义巨像', 'key': 'Galio', 'aliases': ['galio', 'jla']},
    '普朗克': {'title': '海洋之灾', 'key': 'Gangplank', 'aliases': ['gangplank', 'cz', '船长']},
    '盖伦': {'title': '德玛西亚之力', 'key': 'Garen', 'aliases': ['garen', 'gl', '大宝剑']},
    '纳尔': {'title': '迷失之牙', 'key': 'Gnar', 'aliases': ['gnar', 'ne']},
    '古拉加斯': {'title': '酒桶', 'key': 'Gragas', 'aliases': ['gragas', 'jt', '酒桶']},
    '格雷福斯': {'title': '法外狂徒', 'key': 'Graves', 'aliases': ['graves', 'nq', '男枪']},
    '格温': {'title': '灵罗娃娃', 'key': 'Gwen', 'aliases': ['gwen', 'gw', '剪刀妹']},
    '赫卡里姆': {'title': '战争之影', 'key': 'Hecarim', 'aliases': ['hecarim', 'rm', '人马']},
    '黑默丁格': {'title': '大发明家', 'key': 'Heimerdinger', 'aliases': ['heimerdinger', 'dfmj', '大头']},
    '华焰': {'title': '暂无', 'key': 'Hwei', 'aliases': ['hwei', 'huayan', '画家']},
    '俄洛伊': {'title': '海兽祭司', 'key': 'Illaoi', 'aliases': ['illaoi', 'ely', '章鱼妈']},
    '艾瑞莉娅': {'title': '刀锋舞者', 'key': 'Irelia', 'aliases': ['irelia', 'dn', '刀妹', '刀锋']},
    '艾翁': {'title': '翠神', 'key': 'Ivern', 'aliases': ['ivern', 'cs']},
    '迦娜': {'title': '风暴之怒', 'key': 'Janna', 'aliases': ['janna', 'fn', '风女']},
    '嘉文四世': {'title': '德玛西亚皇子', 'key': 'JarvanIV', 'aliases': ['jarvaniv', 'hz', 'j4', '皇子']},
    '贾克斯': {'title': '武器大师', 'key': 'Jax', 'aliases': ['jax', 'wq', '武器']},
    '杰斯': {'title': '未来守护者', 'key': 'Jayce', 'aliases': ['jayce', 'js']},
    '烬': {'title': '戏命师', 'key': 'Jhin', 'aliases': ['jhin', 'jin']},
    '金克丝': {'title': '暴走萝莉', 'key': 'Jinx', 'aliases': ['jinx', 'jks', '爆爆', '金克斯']},
    '卡莎': {'title': '虚空之女', 'key': 'Kaisa', 'aliases': ['kaisa', 'ks', '卡莎']},
    '卡莉丝塔': {'title': '复仇之矛', 'key': 'Kalista', 'aliases': ['kalista', 'hsm', '滑板鞋', '复仇之矛']},
    '卡尔玛': {'title': '天启者', 'key': 'Karma', 'aliases': ['karma', 'sm', '扇子妈']},
    '卡尔萨斯': {'title': '死亡颂唱者', 'key': 'Karthus', 'aliases': ['karthus', 'sg', '死歌']},
    '卡萨丁': {'title': '虚空行者', 'key': 'Kassadin', 'aliases': ['kassadin', 'ksd', 'kass']},
    '卡特琳娜': {'title': '不祥之刃', 'key': 'Katarina', 'aliases': ['katarina', 'kt', '卡特']},
    '凯尔': {'title': '正义天使', 'key': 'Kayle', 'aliases': ['kayle', 'ts', '天使']},
    '凯隐': {'title': '影流之镰', 'key': 'Kayn', 'aliases': ['kayn', 'ky']},
    '凯南': {'title': '狂暴之心', 'key': 'Kennen', 'aliases': ['kennen', 'kn', '电耗子', '电老鼠']},
    '卡兹克': {'title': '虚空掠夺者', 'key': 'Khazix', 'aliases': ['khazix', 'tl', '螳螂']},
    '千珏': {'title': '永猎双子', 'key': 'Kindred', 'aliases': ['kindred', 'qj', '千珏']},
    '克烈': {'title': '暴怒骑士', 'key': 'Kled', 'aliases': ['kled', 'kl']},
    '克格莫': {'title': '深渊巨口', 'key': 'KogMaw', 'aliases': ['kogmaw', 'dz', '大嘴']},
    '奎桑提': {'title': '纳祖芒的骄傲', 'key': 'KSante', 'aliases': ['ksante', 'kst', 'k桑提']},
    '乐芙兰': {'title': '诡术妖姬', 'key': 'Leblanc', 'aliases': ['leblanc', 'yj', '妖姬']},
    '李青': {'title': '盲僧', 'key': 'LeeSin', 'aliases': ['leesin', 'ms', '瞎子']},
    '蕾欧娜': {'title': '曙光女神', 'key': 'Leona', 'aliases': ['leona', 'rn', '日女']},
    '莉莉娅': {'title': '含羞蓓蕾', 'key': 'Lillia', 'aliases': ['lillia', 'lly', '小鹿']},
    '丽桑卓': {'title': '冰霜女巫', 'key': 'Lissandra', 'aliases': ['lissandra', 'bnw', '冰女']},
    '卢锡安': {'title': '圣枪游侠', 'key': 'Lucian', 'aliases': ['lucian', 'lxa', '奥巴马']},
    '璐璐': {'title': '仙灵女巫', 'key': 'Lulu', 'aliases': ['lulu', 'll', '露露', '紫皮大蒜']},
    '拉克丝': {'title': '光辉女郎', 'key': 'Lux', 'aliases': ['lux', 'lks', '光辉']},
    '墨菲特': {'title': '熔岩巨兽', 'key': 'Malphite', 'aliases': ['malphite', 'str', '石头人', '石头']},
    '玛尔扎哈': {'title': '虚空先知', 'key': 'Malzahar', 'aliases': ['malzahar', 'mz', '蚂蚱']},
    '茂凯': {'title': '扭曲树精', 'key': 'Maokai', 'aliases': ['maokai', 'ds', '大树', '树精']},
    '易': {'title': '无极剑圣', 'key': 'MasterYi', 'aliases': ['masteryi', 'js', '剑圣']},
    '米利欧': {'title': '温和之焰', 'key': 'Milio', 'aliases': ['milio', 'mlo']},
    '厄运小姐': {'title': '赏金猎人', 'key': 'MissFortune', 'aliases': ['missfortune', 'nq', '女枪', 'mf']},
    '悟空': {'title': '齐天大圣', 'key': 'MonkeyKing', 'aliases': ['wukong', 'wk', '猴子']},
    '莫德凯撒': {'title': '铁铠冥魂', 'key': 'Mordekaiser', 'aliases': ['mordekaiser', 'tn', '铁男']},
    '莫甘娜': {'title': '堕落天使', 'key': 'Morgana', 'aliases': ['morgana', 'mgn']},
    '娜美': {'title': '唤潮鲛姬', 'key': 'Nami', 'aliases': ['nami', 'nm', '人鱼', '鱼']},
    '内瑟斯': {'title': '沙漠死神', 'key': 'Nasus', 'aliases': ['nasus', 'gt', '狗头']},
    '诺提勒斯': {'title': '深海泰坦', 'key': 'Nautilus', 'aliases': ['nautilus', 'tt', '泰坦']},
    '妮蔻': {'title': '万花通灵', 'key': 'Neeko', 'aliases': ['neeko', 'nk', '变色龙']},
    '奈德丽': {'title': '狂野女猎手', 'key': 'Nidalee', 'aliases': ['nidalee', 'bn', '豹女']},
    '娜菲芮': {'title': '百裂冥犬', 'key': 'Naafiri', 'aliases': ['naafiri', 'nfr', '狗妈', '冥犬']},
    '魔腾': {'title': '永恒梦魇', 'key': 'Nocturne', 'aliases': ['nocturne', 'my', 'noc', '梦魇']},
    '努努和威朗普': {'title': '雪原双子', 'key': 'Nunu', 'aliases': ['nunu', 'xr', '雪人']},
    '尼菈': {'title': '不羁之悦', 'key': 'Nilah', 'aliases': ['nilah', 'nl']},
    '奥拉夫': {'title': '狂战士', 'key': 'Olaf', 'aliases': ['olaf', 'alf']},
    '奥莉安娜': {'title': '发条魔灵', 'key': 'Orianna', 'aliases': ['orianna', 'flml', '发条']},
    '奥恩': {'title': '山隐之焰', 'key': 'Ornn', 'aliases': ['ornn', 'aen', '羊']},
    '潘森': {'title': '不屈之枪', 'key': 'Pantheon', 'aliases': ['pantheon', 'ps']},
    '波比': {'title': '圣锤之毅', 'key': 'Poppy', 'aliases': ['poppy', 'bb', '波比']},
    '派克': {'title': '血港鬼影', 'key': 'Pyke', 'aliases': ['pyke', 'pk']},
    '奇亚娜': {'title': '元素女皇', 'key': 'Qiyana', 'aliases': ['qiyana', 'qyn']},
    '奎因': {'title': '德玛西亚之翼', 'key': 'Quinn', 'aliases': ['quinn', 'kn', '鸟人']},
    '洛': {'title': '幻翎', 'key': 'Rakan', 'aliases': ['rakan', 'luo']},
    '拉莫斯': {'title': '披甲龙龟', 'key': 'Rammus', 'aliases': ['rammus', 'lg', '龙龟']},
    '雷克塞': {'title': '虚空遁地兽', 'key': 'RekSai', 'aliases': ['reksai', 'jwj', '挖掘机']},
    '芮尔': {'title': '镕铁少女', 'key': 'Rell', 'aliases': ['rell', 're']},
    '烈娜塔·戈拉斯克': {'title': '炼金男爵夫人', 'key': 'Renata', 'aliases': ['renata', 'lnt', '列娜塔']},
    '雷克顿': {'title': '荒漠屠夫', 'key': 'Renekton', 'aliases': ['renekton', 'ey', '鳄鱼']},
    '雷恩加尔': {'title': '傲之追猎者', 'key': 'Rengar', 'aliases': ['rengar', 'szg', '狮子狗']},
    '锐雯': {'title': '放逐之刃', 'key': 'Riven', 'aliases': ['riven', 'rw', '瑞文']},
    '兰博': {'title': '机械公敌', 'key': 'Rumble', 'aliases': ['rumble', 'lb']},
    '瑞兹': {'title': '符文法师', 'key': 'Ryze', 'aliases': ['ryze', 'gf', '光头']},
    '莎弥拉': {'title': '沙漠玫瑰', 'key': 'Samira', 'aliases': ['samira', 'sml']},
    '瑟庄妮': {'title': '北地之怒', 'key': 'Sejuani', 'aliases': ['sejuani', 'zn', '猪妹']},
    '赛娜': {'title': '涤魂圣枪', 'key': 'Senna', 'aliases': ['senna', 'sn', '赛纳']},
    '萨勒芬妮': {'title': '星籁歌姬', 'key': 'Seraphine', 'aliases': ['seraphine', 'slf', '萨拉肥妮', '茶', '酸辣粉', '歌姬']},
    '赛特': {'title': '腕豪', 'key': 'Sett', 'aliases': ['sett', 'wh']},
    '萨科': {'title': '恶魔小丑', 'key': 'Shaco', 'aliases': ['shaco', 'xc', '小丑']},
    '慎': {'title': '暮光之眼', 'key': 'Shen', 'aliases': ['shen', 'sen']},
    '希瓦娜': {'title': '龙血武姬', 'key': 'Shyvana', 'aliases': ['shyvana', 'ln', '龙女']},
    '辛吉德': {'title': '炼金术士', 'key': 'Singed', 'aliases': ['singed', 'lj', '炼金']},
    '赛恩': {'title': '亡灵战神', 'key': 'Sion', 'aliases': ['sion', 'lsj', '老司机']},
    '希维尔': {'title': '战争女神', 'key': 'Sivir', 'aliases': ['sivir', 'lzm', '轮子妈']},
    '斯卡纳': {'title': '水晶先锋', 'key': 'Skarner', 'aliases': ['skarner', 'xzi', '蝎子']},
    '斯莫德': {'title': '炽炎雏龙', 'key': 'Smolder', 'aliases': ['smolder', 'xhl', '小火龙']},
    '娑娜': {'title': '琴瑟仙女', 'key': 'Sona', 'aliases': ['sona', 'qn', '琴女']},
    '索拉卡': {'title': '众星之子', 'key': 'Soraka', 'aliases': ['soraka', 'slk', '奶妈']},
    '斯维因': {'title': '诺克萨斯统领', 'key': 'Swain', 'aliases': ['swain', 'wy', '乌鸦']},
    '塞拉斯': {'title': '解脱者', 'key': 'Sylas', 'aliases': ['sylas', 'sls']},
    '辛德拉': {'title': '暗黑元首', 'key': 'Syndra', 'aliases': ['syndra', 'xdl', '球女']},
    '塔姆·肯奇': {'title': '河流之王', 'key': 'TahmKench', 'aliases': ['tahmkench', 'hm', '蛤蟆', '塔姆']},
    '塔莉垭': {'title': '岩雀', 'key': 'Taliyah', 'aliases': ['taliyah', 'yq']},
    '泰隆': {'title': '刀锋之影', 'key': 'Talon', 'aliases': ['talon', 'nd', '男刀']},
    '塔里克': {'title': '瓦洛兰之盾', 'key': 'Taric', 'aliases': ['taric', 'bs', '宝石']},
    '提莫': {'title': '迅捷斥候', 'key': 'Teemo', 'aliases': ['teemo', 'tm', 'timo', '蘑菇队长']},
    '锤石': {'title': '魂锁典狱长', 'key': 'Thresh', 'aliases': ['thresh', 'cs', '锤石']},
    '崔丝塔娜': {'title': '麦林炮手', 'key': 'Tristana', 'aliases': ['tristana', 'xp', '小炮']},
    '特朗德尔': {'title': '巨魔之王', 'key': 'Trundle', 'aliases': ['trundle', 'jm', '巨魔']},
    '泰达米尔': {'title': '蛮族之王', 'key': 'Tryndamere', 'aliases': ['tryndamere', 'mw', '蛮王', '蛮子']},
    '崔斯特': {'title': '卡牌大师', 'key': 'TwistedFate', 'aliases': ['twistedfate', 'kp', 'tf', '卡牌']},
    '图奇': {'title': '瘟疫之源', 'key': 'Twitch', 'aliases': ['twitch', 'ls', '老鼠']},
    '乌迪尔': {'title': '兽灵行者', 'key': 'Udyr', 'aliases': ['udyr', 'de', '乌迪尔']},
    '厄加特': {'title': '无畏战车', 'key': 'Urgot', 'aliases': ['urgot', 'xgt', '螃蟹']},
    '韦鲁斯': {'title': '惩戒之箭', 'key': 'Varus', 'aliases': ['varus', 'wls', '韦鲁斯']},
    '薇恩': {'title': '暗夜猎手', 'key': 'Vayne', 'aliases': ['vayne', 'vn', '红眼镜']},
    '维迦': {'title': '邪恶小法师', 'key': 'Veigar', 'aliases': ['veigar', 'xfs', '小法']},
    '维克兹': {'title': '虚空之眼', 'key': 'Velkoz', 'aliases': ['velkoz', 'dmy', '大眼', '大眼睛']},
    '薇古丝': {'title': '愁云使者', 'key': 'Vex', 'aliases': ['vex', 'wgs']},
    '佛耶戈': {'title': '破败之王', 'key': 'Viego', 'aliases': ['viego', 'fyg']},
    '蔚': {'title': '皮城执法官', 'key': 'Vi', 'aliases': ['vi', 'wei']},
    '维克托': {'title': '机械先驱', 'key': 'Viktor', 'aliases': ['viktor', 'sjw', '三只手']},
    '弗拉基米尔': {'title': '猩红收割者', 'key': 'Vladimir', 'aliases': ['vladimir', 'xxg', '吸血鬼']},
    '沃利贝尔': {'title': '不灭狂雷', 'key': 'Volibear', 'aliases': ['volibear', 'gxr', '狗熊']},
    '沃里克': {'title': '祖安怒兽', 'key': 'Warwick', 'aliases': ['warwick', 'lr', '狼人']},
    '霞': {'title': '逆羽', 'key': 'Xayah', 'aliases': ['xayah', 'xia']},
    '泽拉斯': {'title': '远古巫灵', 'key': 'Xerath', 'aliases': ['xerath', 'zsp', '泽三炮']},
    '赵信': {'title': '德邦总管', 'key': 'XinZhao', 'aliases': ['xinzhao', 'zx']},
    '亚索': {'title': '疾风剑豪', 'key': 'Yasuo', 'aliases': ['yasuo', 'ys', '托儿索', '风男']},
    '永恩': {'title': '封魔剑魂', 'key': 'Yone', 'aliases': ['yone', 'yen']},
    '约里克': {'title': '牧魂人', 'key': 'Yorick', 'aliases': ['yorick', 'myr', '掘墓']},
    '悠米': {'title': '魔法猫咪', 'key': 'Yuumi', 'aliases': ['yuumi', 'ym', '猫', '猫咪']},
    '扎克': {'title': '生化魔人', 'key': 'Zac', 'aliases': ['zac', 'zk']},
    '劫': {'title': '影流之主', 'key': 'Zed', 'aliases': ['zed', 'jie']},
    '泽丽': {'title': '祖安花火', 'key': 'Zeri', 'aliases': ['zeri', 'zl']},
    '吉格斯': {'title': '爆破鬼才', 'key': 'Ziggs', 'aliases': ['ziggs', 'zdr', '炸弹人']},
    '基兰': {'title': '时光守护者', 'key': 'Zilean', 'aliases': ['zilean', 'sg', '时光老头', '时光']},
    '佐伊': {'title': '暮光星灵', 'key': 'Zoe', 'aliases': ['zoe', 'zy']},
    '婕拉': {'title': '荆棘之兴', 'key': 'Zyra', 'aliases': ['zyra', 'jl']},
}

# 源2: 来自 data_loader.py 的英雄位置信息
HERO_ROLES_DATA = {
    '亚托克斯': ['Top', 'Jungle'], '阿狸': ['Mid'], '阿卡丽': ['Mid', 'Top'], '阿克尚': ['Mid', 'Top'],
    '亚历斯塔': ['Support'], '阿木木': ['Jungle'], '艾尼维亚': ['Mid'], '安妮': ['Mid', 'Support'],
    '亚菲利欧': ['ADC'], '艾希': ['ADC', 'Support'], '奥瑞利安·索尔': ['Mid'], '阿兹尔': ['Mid'],
    '巴德': ['Support'], '卑尔维斯': ['Jungle'], '布里茨': ['Support'], '布兰德': ['Support', 'Mid'],
    '布隆': ['Support'], '凯特琳': ['ADC'], '卡蜜尔': ['Top'], '卡西奥佩娅': ['Mid', 'Top'],
    '科加斯': ['Top', 'Mid'], '库奇': ['Mid'], '德莱厄斯': ['Top'], '黛安娜': ['Jungle', 'Mid'],
    '德莱文': ['ADC'], '蒙多医生': ['Top'], '艾克': ['Jungle', 'Mid'], '伊莉丝': ['Jungle'],
    '伊芙琳': ['Jungle'], '伊泽瑞尔': ['ADC'], '费德提克': ['Jungle'], '菲奥娜': ['Top'],
    '菲兹': ['Mid'], '加里奥': ['Mid', 'Support'], '普朗克': ['Top'], '盖伦': ['Top'],
    '纳尔': ['Top'], '古拉加斯': ['Jungle', 'Top', 'Support'], '格雷福斯': ['Jungle'],
    '格温': ['Top'], '赫卡里姆': ['Jungle'], '黑默丁格': ['Support', 'Top', 'Mid'],
    '俄洛伊': ['Top'], '艾瑞莉娅': ['Mid', 'Top'], '艾翁': ['Jungle'], '迦娜': ['Support'],
    '嘉文四世': ['Jungle'], '贾克斯': ['Top', 'Jungle'], '杰斯': ['Mid', 'Top', 'Jungle'],
    '烬': ['ADC'], '金克丝': ['ADC'], '卡莎': ['ADC'], '卡莉丝塔': ['ADC'], '卡尔玛': ['Support', 'Mid'],
    '卡尔萨斯': ['Jungle'], '卡萨丁': ['Mid'], '卡特琳娜': ['Mid'], '凯尔': ['Top'], '凯隐': ['Jungle'],
    '凯南': ['Top'], '卡兹克': ['Jungle'], '千珏': ['Jungle'], '克烈': ['Top'], '克格莫': ['ADC'],
    '乐芙兰': ['Mid'], '李青': ['Jungle'], '蕾欧娜': ['Support'], '莉莉娅': ['Jungle'],
    '丽桑卓': ['Mid'], '卢锡安': ['ADC', 'Mid'], '璐璐': ['Support'], '拉克丝': ['Mid', 'Support'],
    '墨菲特': ['Top'], '玛尔扎哈': ['Mid'], '茂凯': ['Support', 'Jungle', 'Top'],
    '易': ['Jungle'], '米利欧': ['Support'], '厄运小姐': ['ADC'], '悟空': ['Jungle', 'Top'],
    '莫德凯撒': ['Top'], '莫甘娜': ['Support', 'Mid'], '娜美': ['Support'], '内瑟斯': ['Top'],
    '诺提勒斯': ['Support'], '妮蔻': ['Mid', 'Support'], '奈德丽': ['Jungle'], '永恩': ['Mid', 'Top'],
    '娜菲芮': ['Mid'], '魔腾': ['Jungle'], '努努和威朗普': ['Jungle'], '奥拉夫': ['Jungle', 'Top'],
    '奥莉安娜': ['Mid'], '奥恩': ['Top'], '潘森': ['Support', 'Mid', 'Top'],
    '波比': ['Top', 'Jungle'], '派克': ['Support'], '奇亚娜': ['Mid'], '奎因': ['Top'],
    '锐雯': ['Top'], '洛': ['Support'], '拉莫斯': ['Jungle'], '雷克塞': ['Jungle'],
    '烈娜塔·戈拉斯克': ['Support'], '雷恩加尔': ['Jungle', 'Top'], '兰博': ['Top', 'Mid'],
    '瑞兹': ['Mid', 'Top'], '莎弥拉': ['ADC'], '瑟庄妮': ['Jungle'], '赛娜': ['Support', 'ADC'],
    '萨勒芬妮': ['Support', 'Mid'], '赛特': ['Top'], '萨科': ['Jungle'], '慎': ['Top'],
    '希瓦娜': ['Jungle'], '辛吉德': ['Top'], '赛恩': ['Top'], '希维尔': ['ADC'],
    '斯卡纳': ['Jungle', 'Top'], '斯莫德': ['ADC'], '娑娜': ['Support'], '索拉卡': ['Support'],
    '斯维因': ['Support', 'Mid'], '塞拉斯': ['Mid'], '辛德拉': ['Mid'], '塔姆·肯奇': ['Support', 'Top'],
    '塔莉垭': ['Jungle', 'Mid', 'Support', 'ADC'], '泰隆': ['Mid', 'Jungle'],
    '塔里克': ['Support'], '提莫': ['Top'], '锤石': ['Support'], '崔丝塔娜': ['ADC', 'Mid'],
    '特朗德尔': ['Jungle', 'Top'], '泰达米尔': ['Top'], '崔斯特': ['Mid'], '图奇': ['ADC'],
    '乌迪尔': ['Jungle', 'Top'], '厄加特': ['Top'], '韦鲁斯': ['ADC'], '薇恩': ['ADC', 'Top'],
    '维迦': ['Mid'], '维克兹': ['Mid', 'Support'], '佛耶戈': ['Jungle'], '蔚': ['Jungle'],
    '维克托': ['Mid'], '弗拉基米尔': ['Mid', 'Top'], '沃利贝尔': ['Jungle', 'Top'], '霞': ['ADC'],
    '泽拉斯': ['Mid', 'Support'], '赵信': ['Jungle'], '亚索': ['Mid', 'Top'], '劫': ['Mid'],
    '泽丽': ['ADC'], '吉格斯': ['Mid', 'ADC'], '基兰': ['Support'], '佐伊': ['Mid'],
    '婕拉': ['Support'], '芮尔': ['Support'], '奎桑提': ['Top']
}

# 源3: 来自CSV文件的玩法分类
CSV_FILE_PATH = os.path.join(os.path.dirname(__file__), 'e.xlsx_Sheet1_e.csv')

# --- 2. 数据库配置 ---
DB_FILE = os.path.join(os.path.dirname(__file__), 'lol_bp.db')
TABLE_DEFINITIONS = """
    DROP TABLE IF EXISTS champion_roles;
    DROP TABLE IF EXISTS champion_aliases;
    DROP TABLE IF EXISTS champions;

    CREATE TABLE champions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        api_key TEXT UNIQUE,
        name TEXT NOT NULL UNIQUE,
        title TEXT,
        playstyle_laning TEXT,
        playstyle_late TEXT
    );

    CREATE TABLE champion_aliases (
        alias TEXT PRIMARY KEY,
        champion_id INTEGER NOT NULL,
        FOREIGN KEY (champion_id) REFERENCES champions (id)
    );

    CREATE TABLE champion_roles (
        champion_id INTEGER NOT NULL,
        role TEXT NOT NULL,
        PRIMARY KEY (champion_id, role),
        FOREIGN KEY (champion_id) REFERENCES champions (id)
    );
"""

# --- 3. 数据库操作 ---

def run_import():
    """
    执行完整的数据导入流程：
    1. 删除旧表，创建新表。
    2. 从 HERO_RAW_DATA 导入英雄核心数据和别名。
    3. 从 CSV_FILE_PATH 更新英雄的玩法分类。
    4. 从 HERO_ROLES_DATA 导入英雄的定位。
    """
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
        print(f"旧数据库 {DB_FILE} 已删除。")

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # 步骤1: 创建表结构
    cursor.executescript(TABLE_DEFINITIONS)
    print("数据库表结构创建成功。")

    # 步骤2: 导入核心数据和别名
    print("开始导入英雄核心数据和别名...")
    champion_name_to_id = {}
    for name, data in HERO_RAW_DATA.items():
        try:
            cursor.execute(
                "INSERT INTO champions (api_key, name, title) VALUES (?, ?, ?)",
                (data.get('key'), name, data.get('title'))
            )
            champion_id = cursor.lastrowid
            champion_name_to_id[name] = champion_id

            # 插入所有别名
            all_aliases = {name.lower(), data.get('title', '').lower()} | {a.lower() for a in data.get('aliases', []) if a}
            for alias in all_aliases:
                if alias: # 确保别名不为空
                    cursor.execute("INSERT OR IGNORE INTO champion_aliases (alias, champion_id) VALUES (?, ?)", (alias, champion_id))
        except sqlite3.IntegrityError as e:
            print(f"导入 '{name}' 时出错: {e}")
    print(f"导入了 {len(champion_name_to_id)} 位英雄的核心数据。")

    # 步骤3: 从CSV更新玩法分类
    print("开始从CSV更新玩法分类...")
    try:
        # 尝试使用gbk编码读取（如果不行可以换成gb2312）
        df = pd.read_csv(CSV_FILE_PATH, encoding='gbk')
        # 重命名列以匹配您的描述
        df.rename(columns={'英雄名': 'name', '分类(对线)': 'playstyle_laning', '中后期': 'playstyle_late'}, inplace=True)
        
        update_count = 0
        for _, row in df.iterrows():
            if row['name'] in champion_name_to_id:
                cursor.execute(
                    "UPDATE champions SET playstyle_laning = ?, playstyle_late = ? WHERE name = ?",
                    (row['playstyle_laning'], row['playstyle_late'], row['name'])
                )
                update_count += 1
        print(f"更新了 {update_count} 位英雄的玩法分类。")
    except FileNotFoundError:
        print(f"警告: 未找到CSV文件 {CSV_FILE_PATH}。跳过玩法分类更新。")
    except UnicodeDecodeError:
        # 如果gbk不行，尝试gb2312
        try:
            df = pd.read_csv(CSV_FILE_PATH, encoding='gb2312')
            df.rename(columns={'英雄名': 'name', '分类(对线)': 'playstyle_laning', '中后期': 'playstyle_late'}, inplace=True)
            update_count = 0
            for _, row in df.iterrows():
                if row['name'] in champion_name_to_id:
                    cursor.execute(
                        "UPDATE champions SET playstyle_laning = ?, playstyle_late = ? WHERE name = ?",
                        (row['playstyle_laning'], row['playstyle_late'], row['name'])
                    )
                    update_count += 1
            print(f"更新了 {update_count} 位英雄的玩法分类。")
        except Exception as e:
            print(f"使用gb2312编码读取CSV文件时仍出错: {e}")
    except Exception as e:
        print(f"处理CSV文件时出错: {e}")

    # 步骤4: 导入英雄定位
    print("开始导入英雄定位...")
    role_count = 0
    for name, roles in HERO_ROLES_DATA.items():
        if name in champion_name_to_id:
            champion_id = champion_name_to_id[name]
            for role in roles:
                cursor.execute("INSERT INTO champion_roles (champion_id, role) VALUES (?, ?)", (champion_id, role))
                role_count += 1
    print(f"导入了 {role_count} 条英雄定位记录。")

    conn.commit()
    conn.close()
    print("\n数据导入成功完成！基石数据库 lol_bp.db 已更新。")


if __name__ == '__main__':
    run_import()

