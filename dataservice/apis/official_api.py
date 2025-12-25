# data-service/apis/official_api.py
import requests

HERO_LIST_URL = "https://game.gtimg.cn/images/lol/act/img/js/heroList/hero_list.js"

def fetch_hero_list():
    """
    从官方API获取最新的英雄列表。
    """
    try:
        response = requests.get(HERO_LIST_URL, timeout=10)
        response.raise_for_status()  # 如果请求失败 (如 404, 500)，则抛出异常
        
        hero_data = response.json().get('hero', [])
        print(f"成功从官方API获取 {len(hero_data)} 位英雄的数据。")
        return hero_data
    except requests.RequestException as e:
        print(f"调用官方英雄列表API失败: {e}")
        return None

if __name__ == '__main__':
    heroes = fetch_hero_list()
    if heroes:
        # 打印前5个英雄作为示例
        for hero in heroes[:5]:
            print(f"ID: {hero['heroId']}, Name: {hero['name']}, Title: {hero['title']}")
