import requests
import json

BASE_URL = 'http://127.0.0.1:5000'

def test_get_foods():
    """测试获取食物列表"""
    print("测试 GET /api/foods...")
    response = requests.get(f'{BASE_URL}/api/foods')
    data = response.json()
    print(f"状态码: {response.status_code}")
    print(f"食物列表: {data['foods']}")
    print(f"今日食物: {data['today_food']}")
    print()

def test_draw():
    """测试抽奖"""
    print("测试 POST /api/draw...")
    response = requests.post(f'{BASE_URL}/api/draw')
    print(f"状态码: {response.status_code}")
    data = response.json()
    print(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
    print()

def test_history():
    """测试获取历史记录"""
    print("测试 GET /api/history...")
    response = requests.get(f'{BASE_URL}/api/history')
    data = response.json()
    print(f"状态码: {response.status_code}")
    print(f"历史记录: {json.dumps(data, ensure_ascii=False, indent=2)}")
    print()

if __name__ == '__main__':
    print("=" * 50)
    print("开始测试 API")
    print("=" * 50)
    print()

    test_get_foods()
    test_draw()
    test_get_foods()  # 再次获取，查看今日食物是否更新
    test_history()

    print("=" * 50)
    print("测试完成！")
    print("=" * 50)
