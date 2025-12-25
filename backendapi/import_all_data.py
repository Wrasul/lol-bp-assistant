# backend-api/import_all_data.py
# --- VERSION 4: THE REAL FIX ---

import sqlite3
import pandas as pd
import os
import sys
import requests

# --- 1. 路径配置 (保持不变) ---
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(PROJECT_ROOT)
from shared_config import DB_FILE_PATH

# --- 2. 数据源定义 (保持不变) ---
OFFICIAL_API_URL = "https://game.gtimg.cn/images/lol/act/img/js/heroList/hero_list.js"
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
CSV_FILE_PATH = os.path.join(os.path.dirname(__file__), 'e.xlsx_Sheet1_e.csv')

# --- 3. 核心功能实现 ---

def fetch_official_hero_list():
    """从官方API获取完整的英雄列表。"""
    try:
        print("正在从官方API获取完整英雄列表...")
        response = requests.get(OFFICIAL_API_URL, timeout=10)
        response.raise_for_status()
        heroes = response.json().get('hero', [])
        print(f"成功获取 {len(heroes)} 位英雄的官方数据。")
        return heroes
    except requests.RequestException as e:
        print(f"错误: 调用官方API失败: {e}")
        return None

def load_local_playstyle_data():
    """从本地CSV文件加载玩法分类数据。"""
    try:
        df = pd.read_csv(CSV_FILE_PATH, encoding='gb2312')
        df.rename(columns={'英雄名': 'name', '分类(对线)': 'playstyle_laning', '中后期': 'playstyle_late'}, inplace=True)
        return df.set_index('name').to_dict('index')
    except FileNotFoundError:
        print(f"警告: 未找到玩法分类CSV文件: {CSV_FILE_PATH}。")
        return {}
    except Exception as e:
        print(f"错误: 读取CSV文件失败: {e}")
        return {}

def run_import():
    """
    执行完整的数据导入和合并流程。
    """
    official_heroes = fetch_official_hero_list()
    if not official_heroes:
        return

    local_playstyles = load_local_playstyle_data()
    
    # 核心修正：预处理本地数据，以 'key' (如'Aatrox') 为键
    local_data_by_key = {data['key']: {'name': name, **data} for name, data in HERO_RAW_DATA.items()}

    print(f"准备将数据写入共享数据库: {DB_FILE_PATH}")
    if not os.path.exists(os.path.dirname(DB_FILE_PATH)):
        print(f"错误：数据库目录 {os.path.dirname(DB_FILE_PATH)} 不存在。")
        return

    conn = sqlite3.connect(DB_FILE_PATH)
    cursor = conn.cursor()

    print("正在清空旧的英雄数据...")
    cursor.execute("DELETE FROM champion_aliases;")
    cursor.execute("DELETE FROM champion_roles;") # 确保role表也被清空
    cursor.execute("DELETE FROM champions;")

    print("开始合并数据并写入数据库...")
    inserted_count = 0
    for official_hero in official_heroes:
        # --- 核心修正：使用正确的数据键 ---
        api_key_name = official_hero.get('alias')  # 'Aatrox', 'Ahri'
        api_hero_id_num = official_hero.get('heroId') # '266', '103'
        api_name_cn = official_hero.get('title') # '亚托克斯', '阿狸'
        api_title_cn = official_hero.get('name') # '暗裔剑魔', '九尾妖狐'

        if not api_key_name:
            continue

        # 使用 api_key_name (如 'Aatrox') 作为唯一的匹配标准
        local_data = local_data_by_key.get(api_key_name, {})
        
        # 英雄的中文名，优先使用我们自己维护的，其次用官方的
        champion_name = local_data.get('name', api_name_cn)
        
        style_data = local_playstyles.get(champion_name, {})

        try:
            cursor.execute(
                "INSERT INTO champions (api_key, name, title, playstyle_laning, playstyle_late) VALUES (?, ?, ?, ?, ?)",
                (
                    api_key_name,
                    champion_name,
                    api_title_cn, # 使用官方的称号
                    style_data.get('playstyle_laning'),
                    style_data.get('playstyle_late')
                )
            )
            champion_id = cursor.lastrowid

            # 合并别名
            aliases = {champion_name.lower(), api_title_cn.lower()} | \
                      {a.lower() for a in local_data.get('aliases', []) if a}
            
            for alias in aliases:
                if alias:
                    cursor.execute("INSERT OR IGNORE INTO champion_aliases (alias, champion_id) VALUES (?, ?)", (alias, champion_id))
            
            inserted_count += 1
        except sqlite3.IntegrityError as e:
            print(f"导入 '{champion_name}' ({api_key_name}) 时出错: {e}")
            # 即使出错也继续处理下一个英雄
            continue

    print(f"成功将 {inserted_count} 位英雄的合并数据写入数据库。")

    conn.commit()
    conn.close()
    print("\n数据导入和合并成功完成！")

if __name__ == '__main__':
    if not os.path.exists(DB_FILE_PATH):
        print("错误: 数据库文件不存在！请先运行 'python database/db_setup.py'。")
    else:
        run_import()

