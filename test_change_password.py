import requests
import json

BASE_URL = 'http://127.0.0.1:5000'

def test_change_password():
    """测试修改密码功能"""
    print("=" * 50)
    print("测试修改密码功能")
    print("=" * 50)

    # 使用session保持登录状态
    session = requests.Session()

    # 1. 登录
    print("\n1. 登录...")
    response = session.post(f'{BASE_URL}/api/admin/login',
                           json={'username': 'admin', 'password': '123456'})
    data = response.json()
    print(f"登录结果: {data}")

    if not data['success']:
        print("登录失败，无法继续测试")
        return

    # 2. 测试修改密码（错误的原密码）
    print("\n2. 测试错误的原密码...")
    response = session.post(f'{BASE_URL}/api/admin/change-password',
                           json={'old_password': 'wrong', 'new_password': '654321'})
    data = response.json()
    print(f"结果: {data}")
    print(f"状态码: {response.status_code}")

    # 3. 测试修改密码（新密码太短）
    print("\n3. 测试新密码太短...")
    response = session.post(f'{BASE_URL}/api/admin/change-password',
                           json={'old_password': '123456', 'new_password': '123'})
    data = response.json()
    print(f"结果: {data}")
    print(f"状态码: {response.status_code}")

    # 4. 测试修改密码（正确）
    print("\n4. 测试正确修改密码...")
    response = session.post(f'{BASE_URL}/api/admin/change-password',
                           json={'old_password': '123456', 'new_password': '654321'})
    data = response.json()
    print(f"结果: {data}")
    print(f"状态码: {response.status_code}")

    if data['success']:
        # 5. 测试用新密码登录
        print("\n5. 测试用新密码登录...")
        new_session = requests.Session()
        response = new_session.post(f'{BASE_URL}/api/admin/login',
                                   json={'username': 'admin', 'password': '654321'})
        data = response.json()
        print(f"登录结果: {data}")

        # 6. 改回原密码
        print("\n6. 改回原密码...")
        response = new_session.post(f'{BASE_URL}/api/admin/change-password',
                                   json={'old_password': '654321', 'new_password': '123456'})
        data = response.json()
        print(f"结果: {data}")

    print()

if __name__ == '__main__':
    test_change_password()

    print("=" * 50)
    print("测试完成！")
    print("=" * 50)
    print("\n访问管理后台: http://127.0.0.1:5000/admin")
    print("点击\"修改密码\"按钮即可修改密码")
