import requests
import json

BASE_URL = 'http://127.0.0.1:5000'

def test_admin_foods():
    """测试食物管理"""
    print("=" * 50)
    print("测试食物管理功能")
    print("=" * 50)

    # 获取食物列表
    print("\n1. 获取食物列表...")
    response = requests.get(f'{BASE_URL}/api/admin/foods')
    data = response.json()
    print(f"当前食物数量: {len(data['foods'])}")
    print(f"食物列表: {[f['name'] for f in data['foods']]}")

    # 添加新食物
    print("\n2. 添加新食物...")
    response = requests.post(f'{BASE_URL}/api/admin/foods',
                            json={'name': '测试食物'})
    data = response.json()
    print(f"添加结果: {data}")

    if data['success']:
        new_food_id = data['id']

        # 更新食物
        print("\n3. 更新食物...")
        response = requests.put(f'{BASE_URL}/api/admin/foods/{new_food_id}',
                               json={'name': '测试食物(已修改)'})
        data = response.json()
        print(f"更新结果: {data}")

        # 删除食物
        print("\n4. 删除食物...")
        response = requests.delete(f'{BASE_URL}/api/admin/foods/{new_food_id}')
        data = response.json()
        print(f"删除结果: {data}")

    print()

def test_admin_history():
    """测试历史记录管理"""
    print("=" * 50)
    print("测试历史记录管理功能")
    print("=" * 50)

    # 获取所有历史记录
    print("\n1. 获取所有历史记录...")
    response = requests.get(f'{BASE_URL}/api/admin/history')
    data = response.json()
    print(f"历史记录数量: {len(data['history'])}")

    if data['history']:
        print(f"最近一条: {data['history'][0]}")

    print()

if __name__ == '__main__':
    test_admin_foods()
    test_admin_history()

    print("=" * 50)
    print("测试完成！")
    print("=" * 50)
    print("\n访问管理后台: http://127.0.0.1:5000/admin")
