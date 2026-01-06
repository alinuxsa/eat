import requests
import json
from datetime import datetime, timedelta

BASE_URL = 'http://127.0.0.1:5000'

def test_weekly_exclusion():
    """测试本周排除功能"""
    print("=" * 50)
    print("测试本周食物排除功能")
    print("=" * 50)

    # 1. 获取食物列表
    print("\n1. 获取食物列表...")
    response = requests.get(f'{BASE_URL}/api/foods')
    data = response.json()
    print(f"所有食物: {data['foods']}")
    print(f"今日食物: {data['today_food']}")
    print(f"本周已抽: {data['week_foods']}")

    # 2. 测试抽奖
    print("\n2. 测试抽奖...")
    response = requests.post(f'{BASE_URL}/api/draw')
    if response.status_code == 200:
        data = response.json()
        print(f"抽奖结果: {data}")
        drawn_food = data.get('food')

        # 3. 再次获取食物列表，验证本周已抽
        print("\n3. 验证本周已抽列表...")
        response = requests.get(f'{BASE_URL}/api/foods')
        data = response.json()
        print(f"本周已抽: {data['week_foods']}")

        if drawn_food in data['week_foods']:
            print(f"[OK] 正确：{drawn_food} 已加入本周已抽列表")
        else:
            print(f"[ERROR] 错误：{drawn_food} 未加入本周已抽列表")

        # 4. 测试可用食物列表
        print("\n4. 测试可用食物列表...")
        # 模拟再次抽奖（应该失败，因为今天已抽过）
        response = requests.post(f'{BASE_URL}/api/draw')
        if response.status_code == 400:
            data = response.json()
            print(f"[OK] 正确：今天已抽过，无法再次抽奖")
            print(f"消息: {data['message']}")
        else:
            print(f"[ERROR] 错误：应该拒绝今天再次抽奖")

    else:
        data = response.json()
        print(f"抽奖失败: {data}")

    print()

def test_week_start():
    """测试本周开始日期计算"""
    print("=" * 50)
    print("测试本周开始日期计算")
    print("=" * 50)

    today = datetime.now().date()
    week_start = today - timedelta(days=today.weekday())

    print(f"\n今天: {today} (星期{['一', '二', '三', '四', '五', '六', '日'][today.weekday()]})")
    print(f"本周开始: {week_start} (星期一)")
    print(f"本周已过: {today.weekday() + 1} 天")
    print()

if __name__ == '__main__':
    test_week_start()
    test_weekly_exclusion()

    print("=" * 50)
    print("测试完成！")
    print("=" * 50)
    print("\n说明：")
    print("- 本周已抽的食物会在前端显示为灰色")
    print("- 抽奖时会自动排除本周已抽的食物")
    print("- 每周一会重置，所有食物重新可用")
