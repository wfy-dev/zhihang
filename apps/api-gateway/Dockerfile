FROM python:3.10-slim

# 设置工作目录为项目根目录结构对应
WORKDIR /app

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# 配置国内镜像源加速
RUN pip config set global.index-url https://mirrors.aliyun.com/pypi/simple/

# 已移除系统编译依赖安装，使用二进制 wheel 包即可

# 先复制 requirements 以利用缓存
COPY apps/api-gateway/requirements.txt /app/apps/api-gateway/

# 安装 Python 依赖
RUN pip install --no-cache-dir -r /app/apps/api-gateway/requirements.txt

# 复制网关代码和高度依赖的算法代码
COPY apps/api-gateway /app/apps/api-gateway
COPY algorithms /app/algorithms
COPY shared /app/shared

# 切换到网关工作目录
WORKDIR /app/apps/api-gateway

# 暴露端口
EXPOSE 8080

# 启动服务
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
