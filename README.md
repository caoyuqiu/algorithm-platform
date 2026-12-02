# 算法刷题网站（AlgoJudge）

面向算法学习者的在线判题系统（OJ）：浏览题目、在线编写 C / C++ / Java / Python、异步判题、查看逐用例结果与排行。

> 开发路线与设计详见 `docs/00-开发全过程.md`。当前处于第 0 周：环境与数据库已就绪，正在做交互原型。

## 技术栈

- 后端：Java 17 + Spring Boot 3.3.x + MyBatis-Plus + Flyway
- 中间件：MySQL 8 + Redis 7（Docker Compose）
- 判题：独立 Worker + Docker 容器隔离；MVP 支持 **C17 / C++17 / Java 17 / Python 3.12**
- 判题镜像：`algojudge/runner:24.04`（Ubuntu 24.04 + gcc/g++ + OpenJDK 17 + Python 3.12）
- 前端：Vue 3 + Vite + TypeScript + Element Plus + Pinia

## 目录结构

```
backend/
  algojudge-common/   公共响应、异常、枚举（含 Language）、工具
  algojudge-server/   Web API（不接触 Docker）
  algojudge-judge/    判题 Worker
frontend/             前端 SPA
prototype/            用户端 5 页交互原型（纯静态）
deploy/               docker-compose、Nginx、沙箱镜像
docs/                 设计与过程文档
scripts/              开发脚本
```

## 本地启动

### 1. 中间件

```bash
cd deploy
docker compose up -d --wait
```

| 服务 | 地址 | 说明 |
| --- | --- | --- |
| MySQL | `127.0.0.1:3308` | 库名 `algojudge`，root / root123456 |
| Redis | `127.0.0.1:6380` | 无密码 |

> 端口与云枢项目（3307 / 6379）错开，两个项目可同时运行。

### 2. 后端

```bash
cd backend
mvn -pl algojudge-server -am spring-boot:run
# 健康检查
curl http://localhost:8081/api/v1/ping
curl http://localhost:8081/actuator/health
```

启动时 Flyway 自动执行 `db/migration/V1__init.sql`，空库会创建 11 张核心表。

### 3. 判题 Worker（第 3 周）

```bash
mvn -pl algojudge-judge -am spring-boot:run
```

### 4. 交互原型

直接双击 `prototype/index.html`，或：

```bash
cd prototype && python -m http.server 5174
```

## 开发约定

- 分支：`main` 稳定可演示，`dev` 日常开发，`feature/xxx` 单功能分支
- 提交信息：`feat: ...` / `fix: ...` / `docs: ...` / `chore: ...`
- 数据库变更只通过 Flyway 迁移（`V{n}__{desc}.sql`），禁止手改已执行脚本
- 支持语言枚举：`C` / `CPP` / `JAVA` / `PYTHON`，新增语言需同时改数据库 CHECK、`Language` 枚举与判题镜像
