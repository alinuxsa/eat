# 今天吃什么？🎰

一个基于Flask的老虎机风格抽奖应用，帮你决定今天吃什么！

## 功能特点

- 🎰 老虎机风格的抽奖动画
- 📅 每天只能抽一次，避免重复
- 📆 本周内抽中的食物不会再次出现（每周一重置）
- 💾 自动记录历史抽奖结果到SQLite数据库
- 🎨 美观的渐变色界面
- 📱 响应式设计，支持移动端
- 🔧 后台管理界面，支持食物列表编辑和历史记录管理
- 🔐 管理员登录系统，首次使用需设置管理员账户

## 技术栈

- **后端**: Flask (Python 3.10+)
- **数据库**: SQLite3
- **前端**: HTML5 + CSS3 + JavaScript (原生)
- **安全**: Werkzeug密码哈希 + Flask Session

## 安装和运行

### 1. 激活虚拟环境

```bash
# Windows
Scripts\activate

# Linux/Mac
source bin/activate
```

### 2. 安装依赖

```bash
pip install flask
```

### 3. 运行应用

```bash
python app.py
```

### 4. 访问应用

- 抽奖页面: http://127.0.0.1:5000
- 管理后台: http://127.0.0.1:5000/admin
- 登录页面: http://127.0.0.1:5000/admin/login

## 使用说明

### 用户端

1. 打开应用后，会看到12种食物选项（可在后台自定义）
2. 点击"开始抽奖"按钮
3. 灯光会随机旋转，最终停在一个食物上
4. 抽中的食物会被记录到数据库，并显示在历史记录中
5. 本周内已抽过的食物会被标记为灰色，抽奖时会自动排除
6. 每天只能抽一次，第二天可以继续抽奖
7. 每周一会重置，所有食物重新可用

### 管理后台

#### 首次使用

1. 访问 http://127.0.0.1:5000/admin 会自动跳转到登录页面
2. 首次使用会提示设置管理员账户
3. 输入用户名和密码（密码至少6位）
4. 创建成功后自动登录并进入管理后台

#### 登录

- 使用设置的用户名和密码登录
- 登录后可以管理食物列表和历史记录
- 点击"修改密码"按钮可以修改当前管理员密码
- 点击"退出登录"按钮可以退出

#### 功能

**食物管理**:
- 添加新食物
- 双击食物名称进入编辑模式
- 编辑食物名称（支持回车保存、ESC取消）
- 删除食物

**历史记录管理**:
- 查看所有历史记录（按日期分组）
- 按日期删除记录（清空某一天的抽奖记录）
- 删除单条记录

**账户管理**:
- 修改管理员密码
- 需要输入原密码验证

## 项目结构

```
eatwhat/
├── app.py              # Flask应用主文件
├── templates/
│   ├── index.html      # 前端抽奖页面
│   ├── admin.html      # 后台管理页面
│   └── admin_login.html # 管理员登录页面
├── eatwhat.db          # SQLite数据库（自动创建）
├── test_api.py         # API测试脚本
├── test_admin.py       # 管理功能测试脚本
├── test_login.py       # 登录功能测试脚本
├── test_change_password.py # 修改密码测试脚本
├── test_weekly.py      # 本周排除功能测试脚本
└── clear_today.py      # 清除今日记录脚本
```

## API接口

### 用户端接口

#### 获取食物列表
```
GET /api/foods
返回: {
  "foods": ["食物1", "食物2", ...],
  "today_food": "今天抽中的食物",
  "week_foods": ["本周抽中的食物列表"]
}
```

#### 抽奖
```
POST /api/draw
```

#### 获取历史记录
```
GET /api/history
```

### 管理员认证接口

#### 检查是否需要初始化
```
GET /api/admin/check-setup
```

#### 首次设置管理员账户
```
POST /api/admin/setup
Body: {"username": "用户名", "password": "密码"}
```

#### 登录
```
POST /api/admin/login
Body: {"username": "用户名", "password": "密码"}
```

#### 退出登录
```
POST /api/admin/logout
```

#### 修改密码
```
POST /api/admin/change-password
Body: {"old_password": "原密码", "new_password": "新密码"}
```

### 管理端接口（需要登录）

#### 获取食物列表（含ID）
```
GET /api/admin/foods
```

#### 添加食物
```
POST /api/admin/foods
Body: {"name": "食物名称"}
```

#### 更新食物
```
PUT /api/admin/foods/{food_id}
Body: {"name": "新名称"}
```

#### 删除食物
```
DELETE /api/admin/foods/{food_id}
```

#### 获取所有历史记录
```
GET /api/admin/history
```

#### 按日期删除历史记录
```
DELETE /api/admin/history/{date}
例如: DELETE /api/admin/history/2025-12-29
```

#### 按ID删除历史记录
```
DELETE /api/admin/history/{record_id}
```

## 数据库结构

### foods 表（食物列表）
```sql
CREATE TABLE foods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### history 表（历史记录）
```sql
CREATE TABLE history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    food_name TEXT NOT NULL,
    draw_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### admin_users 表（管理员账户）
```sql
CREATE TABLE admin_users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

## 测试

运行测试脚本：

```bash
# 测试用户端API
python test_api.py

# 测试管理端API
python test_admin.py

# 测试登录功能
python test_login.py

# 测试修改密码功能
python test_change_password.py

# 测试本周排除功能
python test_weekly.py
```

## 工具脚本

### 清除今日抽奖记录
```bash
python clear_today.py
```

## 安全说明

- 管理员密码使用 Werkzeug 的 `generate_password_hash` 进行哈希存储
- 使用 Flask Session 管理登录状态
- 所有管理端API都需要登录验证
- Session密钥在应用启动时随机生成

## 注意事项

- 应用使用开发服务器，不建议在生产环境使用
- 数据库文件 `eatwhat.db` 会自动创建在项目根目录
- 每天的抽奖记录基于系统日期判断
- 食物列表存储在数据库中，可通过管理后台动态修改
- 删除食物不会影响历史记录中的数据
- 首次使用需要设置管理员账户，请妥善保管密码
- Session密钥每次重启应用会重新生成，导致已登录用户需要重新登录

## 许可证

MIT License
