import requests
import json

BASE_URL = 'http://127.0.0.1:5000'

def test_admin_login():
    """测试管理员登录功能"""
    print("=" * 50)
    print("测试管理员登录功能")
    print("=" * 50)

    # 1. 检查是否需要初始化
    print("\n1. 检查是否需要初始化...")
    response = requests.get(f'{BASE_URL}/api/admin/check-setup')
    data = response.json()
    print(f"需要初始化: {data['needs_setup']}")

    if data['needs_setup']:
        # 2. 创建管理员账户
        print("\n2. 创建管理员账户...")
        response = requests.post(f'{BASE_URL}/api/admin/setup',
                                json={'username': 'admin', 'password': '123456'})
        data = response.json()
        print(f"创建结果: {data}")

        if not data['success']:
            print("创建失败，可能已存在管理员账户")
            return

    # 3. 测试登录（使用session保持登录状态）
    session = requests.Session()

    print("\n3. 测试登录...")
    response = session.post(f'{BASE_URL}/api/admin/login',
                           json={'username': 'admin', 'password': '123456'})
    data = response.json()
    print(f"登录结果: {data}")

    if data['success']:
        # 4. 测试访问受保护的API
        print("\n4. 测试访问受保护的API...")
        response = session.get(f'{BASE_URL}/api/admin/foods')
        if response.status_code == 200:
            data = response.json()
            print(f"成功访问，食物数量: {len(data['foods'])}")
        else:
            print(f"访问失败，状态码: {response.status_code}")

        # 5. 测试退出登录
        print("\n5. 测试退出登录...")
        response = session.post(f'{BASE_URL}/api/admin/logout')
        data = response.json()
        print(f"退出结果: {data}")

        # 6. 测试退出后访问受保护的API
        print("\n6. 测试退出后访问受保护的API...")
        response = session.get(f'{BASE_URL}/api/admin/foods')
        if response.status_code == 401:
            print("正确：未登录无法访问")
        else:
            print(f"错误：应该返回401，实际返回: {response.status_code}")

    print()

if __name__ == '__main__':
    test_admin_login()

    print("=" * 50)
    print("测试完成！")
    print("=" * 50)
    print("\n访问登录页面: http://127.0.0.1:5000/admin/login")
    print("默认账户: admin / 123456")
