# AlgoJudge 判题镜像：C17 / C++17 / Java 17 / Python 3.12
# 构建：docker build -t algojudge/runner:24.04 deploy/sandbox
FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
      gcc \
      g++ \
      openjdk-17-jdk-headless \
      python3 \
      time \
    && rm -rf /var/lib/apt/lists/*

# 非 root 用户运行，降低容器内权限
RUN useradd -m -u 10001 runner
USER runner
WORKDIR /work

# 镜像内不放任何业务代码、密钥、测试数据
