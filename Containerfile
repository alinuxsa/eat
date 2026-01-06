FROM python:3.10-alpine

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# 创建数据目录用于持久化数据库
RUN mkdir -p /data

# 设置数据库路径环境变量
ENV DB_PATH=/data/eatwhat.db

# 暴露端口
EXPOSE 5000

# 数据卷挂载点
VOLUME ["/data"]

CMD ["python", "app.py"]