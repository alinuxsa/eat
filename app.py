from flask import Flask, render_template, jsonify, request, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime, timedelta
import sqlite3
import random
import os
import json
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)  # 生成随机密钥

# 数据库文件路径 - 支持通过环境变量配置
DB_PATH = os.getenv('DB_PATH', 'eatwhat.db')

# 默认食物列表
DEFAULT_FOODS = [
    '火锅', '烧烤', '麻辣烫', '炸鸡', '汉堡',
    '披萨', '寿司', '拉面', '炒饭', '饺子',
    '米线', '牛排'
]


def login_required(f):
    """登录验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_logged_in' not in session:
            return jsonify({'success': False, 'message': '请先登录', 'redirect': '/admin/login'}), 401
        return f(*args, **kwargs)
    return decorated_function


def init_db():
    """初始化数据库"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 创建历史记录表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            food_name TEXT NOT NULL,
            draw_date DATE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 创建食物列表表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS foods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 创建管理员表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 检查是否需要初始化食物列表
    cursor.execute('SELECT COUNT(*) FROM foods')
    count = cursor.fetchone()[0]
    if count == 0:
        for food in DEFAULT_FOODS:
            cursor.execute('INSERT INTO foods (name) VALUES (?)', (food,))

    conn.commit()
    conn.close()


def check_admin_exists():
    """检查是否存在管理员账户"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM admin_users')
    count = cursor.fetchone()[0]
    conn.close()
    return count > 0


def create_admin(username, password):
    """创建管理员账户"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    password_hash = generate_password_hash(password)
    try:
        cursor.execute('INSERT INTO admin_users (username, password_hash) VALUES (?, ?)',
                      (username, password_hash))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False


def verify_admin(username, password):
    """验证管理员账户"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT password_hash FROM admin_users WHERE username = ?', (username,))
    result = cursor.fetchone()
    conn.close()

    if result:
        return check_password_hash(result[0], password)
    return False


def get_foods_from_db():
    """从数据库获取食物列表"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT name FROM foods ORDER BY id')
    results = cursor.fetchall()
    conn.close()
    return [row[0] for row in results]


def get_today_food():
    """获取今天已经抽到的食物"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    today = datetime.now().date().isoformat()
    cursor.execute('SELECT food_name FROM history WHERE draw_date = ?', (today,))
    result = cursor.fetchone()

    conn.close()
    return result[0] if result else None


def get_week_start_date():
    """获取本周的开始日期（周一）"""
    today = datetime.now().date()
    # weekday() 返回 0-6，0是周一
    week_start = today - timedelta(days=today.weekday())
    return week_start.isoformat()


def get_this_week_foods():
    """获取本周已经抽到的食物列表"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    week_start = get_week_start_date()
    cursor.execute('SELECT DISTINCT food_name FROM history WHERE draw_date >= ?', (week_start,))
    results = cursor.fetchall()

    conn.close()
    return [row[0] for row in results]


def get_available_foods():
    """获取可用的食物列表（排除本周已抽到的）"""
    foods = get_foods_from_db()
    week_foods = get_this_week_foods()
    if week_foods:
        return [food for food in foods if food not in week_foods]
    return foods


def save_draw_result(food_name):
    """保存抽奖结果"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    today = datetime.now().date().isoformat()
    cursor.execute('INSERT INTO history (food_name, draw_date) VALUES (?, ?)',
                   (food_name, today))

    conn.commit()
    conn.close()


def get_history(limit=10):
    """获取历史记录"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT food_name, draw_date, created_at
        FROM history
        ORDER BY created_at DESC
        LIMIT ?
    ''', (limit,))

    results = cursor.fetchall()
    conn.close()

    return [{'food': row[0], 'date': row[1], 'time': row[2]} for row in results]


@app.route('/')
def index():
    """主页"""
    return render_template('index.html')


@app.route('/api/foods')
def get_foods():
    """获取所有食物列表"""
    return jsonify({
        'foods': get_foods_from_db(),
        'today_food': get_today_food(),
        'week_foods': get_this_week_foods()
    })


@app.route('/api/draw', methods=['POST'])
def draw():
    """抽奖"""
    # 检查今天是否已经抽过
    today_food = get_today_food()
    if today_food:
        return jsonify({
            'success': False,
            'message': f'今天已经抽过了，结果是：{today_food}'
        }), 400

    # 获取可用食物列表
    available_foods = get_available_foods()

    if not available_foods:
        return jsonify({
            'success': False,
            'message': '没有可用的食物了'
        }), 400

    # 随机选择一个食物
    selected_food = random.choice(available_foods)

    # 保存结果
    save_draw_result(selected_food)

    # 获取完整食物列表以确定索引
    all_foods = get_foods_from_db()

    return jsonify({
        'success': True,
        'food': selected_food,
        'index': all_foods.index(selected_food)
    })


@app.route('/api/history')
def history():
    """获取历史记录"""
    return jsonify({
        'history': get_history()
    })


# ========== 管理员登录接口 ==========

@app.route('/admin/login')
def admin_login_page():
    """管理员登录页面"""
    # 如果已登录，重定向到管理页面
    if 'admin_logged_in' in session:
        return redirect('/admin')
    return render_template('admin_login.html')


@app.route('/api/admin/check-setup')
def check_admin_setup():
    """检查是否需要初始化管理员"""
    return jsonify({
        'needs_setup': not check_admin_exists()
    })


@app.route('/api/admin/setup', methods=['POST'])
def admin_setup():
    """首次设置管理员账户"""
    # 检查是否已存在管理员
    if check_admin_exists():
        return jsonify({'success': False, 'message': '管理员账户已存在'}), 400

    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return jsonify({'success': False, 'message': '用户名和密码不能为空'}), 400

    if len(password) < 6:
        return jsonify({'success': False, 'message': '密码长度至少6位'}), 400

    if create_admin(username, password):
        session['admin_logged_in'] = True
        session['admin_username'] = username
        return jsonify({'success': True, 'message': '管理员账户创建成功'})
    else:
        return jsonify({'success': False, 'message': '创建失败'}), 500


@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    """管理员登录"""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return jsonify({'success': False, 'message': '用户名和密码不能为空'}), 400

    if verify_admin(username, password):
        session['admin_logged_in'] = True
        session['admin_username'] = username
        return jsonify({'success': True, 'message': '登录成功'})
    else:
        return jsonify({'success': False, 'message': '用户名或密码错误'}), 401


@app.route('/api/admin/logout', methods=['POST'])
def admin_logout():
    """管理员登出"""
    session.pop('admin_logged_in', None)
    session.pop('admin_username', None)
    return jsonify({'success': True, 'message': '已退出登录'})


@app.route('/api/admin/change-password', methods=['POST'])
@login_required
def admin_change_password():
    """修改管理员密码"""
    data = request.get_json()
    old_password = data.get('old_password', '').strip()
    new_password = data.get('new_password', '').strip()

    if not old_password or not new_password:
        return jsonify({'success': False, 'message': '密码不能为空'}), 400

    if len(new_password) < 6:
        return jsonify({'success': False, 'message': '新密码长度至少6位'}), 400

    # 获取当前用户名
    username = session.get('admin_username')
    if not username:
        return jsonify({'success': False, 'message': '未登录'}), 401

    # 验证旧密码
    if not verify_admin(username, old_password):
        return jsonify({'success': False, 'message': '原密码错误'}), 400

    # 更新密码
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    new_password_hash = generate_password_hash(new_password)
    cursor.execute('UPDATE admin_users SET password_hash = ? WHERE username = ?',
                  (new_password_hash, username))
    conn.commit()
    conn.close()

    return jsonify({'success': True, 'message': '密码修改成功'})


# ========== 管理员接口 ==========

@app.route('/admin')
def admin():
    """管理员页面"""
    # 检查是否登录
    if 'admin_logged_in' not in session:
        return redirect('/admin/login')
    return render_template('admin.html')


@app.route('/api/admin/foods', methods=['GET'])
@login_required
def admin_get_foods():
    """获取食物列表（管理员）"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT id, name FROM foods ORDER BY id')
    results = cursor.fetchall()
    conn.close()

    return jsonify({
        'foods': [{'id': row[0], 'name': row[1]} for row in results]
    })


@app.route('/api/admin/foods', methods=['POST'])
@login_required
def admin_add_food():
    """添加食物"""
    data = request.get_json()
    food_name = data.get('name', '').strip()

    if not food_name:
        return jsonify({'success': False, 'message': '食物名称不能为空'}), 400

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('INSERT INTO foods (name) VALUES (?)', (food_name,))
        conn.commit()
        food_id = cursor.lastrowid
        conn.close()

        return jsonify({'success': True, 'id': food_id, 'name': food_name})
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': '该食物已存在'}), 400


@app.route('/api/admin/foods/<int:food_id>', methods=['PUT'])
@login_required
def admin_update_food(food_id):
    """更新食物"""
    data = request.get_json()
    food_name = data.get('name', '').strip()

    if not food_name:
        return jsonify({'success': False, 'message': '食物名称不能为空'}), 400

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('UPDATE foods SET name = ? WHERE id = ?', (food_name, food_id))
        conn.commit()
        conn.close()

        return jsonify({'success': True, 'message': '更新成功'})
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': '该食物名称已存在'}), 400


@app.route('/api/admin/foods/<int:food_id>', methods=['DELETE'])
@login_required
def admin_delete_food(food_id):
    """删除食物"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM foods WHERE id = ?', (food_id,))
    conn.commit()
    conn.close()

    return jsonify({'success': True, 'message': '删除成功'})


@app.route('/api/admin/history', methods=['GET'])
@login_required
def admin_get_history():
    """获取所有历史记录（管理员）"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, food_name, draw_date, created_at
        FROM history
        ORDER BY draw_date DESC, created_at DESC
    ''')
    results = cursor.fetchall()
    conn.close()

    return jsonify({
        'history': [{'id': row[0], 'food': row[1], 'date': row[2], 'time': row[3]} for row in results]
    })


@app.route('/api/admin/history/<date>', methods=['DELETE'])
@login_required
def admin_delete_history_by_date(date):
    """按日期删除历史记录"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM history WHERE draw_date = ?', (date,))
    deleted_count = cursor.rowcount
    conn.commit()
    conn.close()

    return jsonify({'success': True, 'message': f'已删除 {deleted_count} 条记录'})


@app.route('/api/admin/history/<int:record_id>', methods=['DELETE'])
@login_required
def admin_delete_history_by_id(record_id):
    """按ID删除历史记录"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM history WHERE id = ?', (record_id,))
    conn.commit()
    conn.close()

    return jsonify({'success': True, 'message': '删除成功'})


if __name__ == '__main__':
    # 初始化数据库
    init_db()
    # 运行应用
    app.run(debug=True, host='0.0.0.0', port=5000)
