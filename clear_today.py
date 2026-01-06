import sqlite3
from datetime import datetime

DB_PATH = 'eatwhat.db'

# 连接数据库
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# 获取今天的日期
today = datetime.now().date().isoformat()

# 删除今天的记录
cursor.execute('DELETE FROM history WHERE draw_date = ?', (today,))
deleted_count = cursor.rowcount

conn.commit()
conn.close()

print(f"已删除 {deleted_count} 条今天的记录")
print(f"日期: {today}")
print("现在可以重新开始抽奖了！")
