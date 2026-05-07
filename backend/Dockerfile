# 使用官方多架构镜像，支持 ARM64 和 AMD64
FROM --platform=$BUILDPLATFORM python:3.11-slim AS builder

WORKDIR /app

# 安装依赖到独立目录
COPY requirements.txt .
RUN pip install --no-cache-dir --target=/app/deps -r requirements.txt \
    -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com

# 运行阶段
FROM python:3.11-slim

WORKDIR /app

# 安装 curl 用于健康检查
RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/*

# 从构建阶段复制依赖
COPY --from=builder /app/deps /app/deps
ENV PYTHONPATH=/app/deps

# 复制应用代码
COPY . .

# 创建数据目录并设置权限
RUN mkdir -p /app/data && chmod +x /app/startup.sh

# 暴露端口
EXPOSE 9999

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD curl -f http://localhost:9999/api/health || exit 1

# 使用启动脚本
CMD ["/bin/bash", "/app/startup.sh"]
