# 算法刷题网站（AlgoJudge）

面向算法学习者的在线判题系统（OJ）：浏览题目、在线编写 C / C++ / Java / Python、异步判题、查看逐用例结果与排行。

> 开发路线与设计详见 `docs/00-开发全过程.md`。当前进度：5180 已改为全部模块“待开发”的占位页；后端已完成阶段 1–2（基础骨架、统一响应、TraceId、注册/登录/JWT）和题库模块（列表/详情/每日一题/导入器）。第一批 10 道 APPS 入门题已翻译成中文并发布，附带 49 个私有测试点；其余 4990 道英文题保持 `DRAFT`，翻译后逐批发布。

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
prototype/            用户端交互原型（纯静态，覆盖题库/做题/比赛/排名/社区/消息）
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

已实现的认证接口：

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/v1/auth/captcha` | 获取图形验证码（base64 PNG，5 分钟有效，一次性） |
| POST | `/api/v1/auth/sms-code` | 获取短信验证码，场景 `register` / `reset`，60 秒冷却 |
| POST | `/api/v1/auth/register` | 手机号 + 短信验证码注册，返回 201 |
| POST | `/api/v1/auth/login` | 手机号或邮箱 + 密码 + 图形验证码登录 |
| POST | `/api/v1/auth/login/sms` | 手机号 + 短信验证码登录 |
| POST | `/api/v1/auth/reset-password` | 手机号 + 短信验证码 + 新密码重置密码 |
| GET | `/api/v1/users/me` | 需要 `Authorization: Bearer <token>` |
| POST | `/api/v1/submissions` | 提交 C++17 代码，写入 Redis 判题队列 |
| GET | `/api/v1/submissions/{id}` | 查询提交与逐测试点结果 |
| GET | `/api/v1/submissions?problemNo=1001` | 当前用户在某题下的提交记录 |

题库接口：

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/v1/problems` | 分页，支持 `keyword / difficulty / tag` |
| GET | `/api/v1/problems/{problemNo}` | 题面、样例、四语言模板、标签 |
| GET | `/api/v1/problems/daily` | 每日一题 |

接口文档：`http://localhost:8081/swagger-ui.html`。JWT 密钥通过 `JWT_SECRET` 环境变量覆盖，开发默认值只用于本地。

### 3. 前端（Vue 3 + Vite）

```bash
cd frontend
npm install
npm run dev
# http://localhost:5180/login
```

Vite 已配置 `/api` 代理到 `http://127.0.0.1:8081`，开发时后端需要先启动。

路由规则：

- `/` 是公开首页，游客可以直接访问
- 题库列表和题目详情公开，游客可以浏览题面和样例
- 在线作答、提交和个人中心需要登录；未登录点击会跳转 `/login`，登录后回到原页面
- 比赛 / 排名 / 社区目前是公开的“待开发”占位页

登录 / 注册模块已接入真实后端：

- 登录页提供「密码登录 / 验证码登录」两个切换标签
- 密码登录：手机号或邮箱 + 密码 + 图形验证码
- 验证码登录：手机号 + 短信验证码
- 注册页 `/register` 使用手机号，点击「获取验证码」后输入固定验证码 `123456`（未接入短信服务）
- 短信验证码存 Redis，5 分钟有效，60 秒内不可重复发送，校验成功后失效
- 图形验证码 Redis 存储 5 分钟，校验一次后失效
- 登录页「忘记密码？」进入 `/forgot-password`，通过手机号 + 短信验证码重置密码
- 注册后自动登录
- 记住我：勾选写入 `localStorage`，不勾选写入 `sessionStorage`
- 401 自动清除登录态并回到登录页
- 本地演示账号：手机号 `13800138000`，密码 `demo1234`

做题页已按原型还原为沉浸式工作台：

- 独立紧凑顶栏，左侧题面标签（题面 / 题解 / 讨论 / 做题记录），右侧通顶编辑器
- 可拖动分隔条、行号、底部提交栏
- 「做题记录」接入真实提交列表
- C++17 提交后跳转结果页，轮询显示逐测试点结果、最大用时和内存

题目导入流程见 [docs/题目导入.md](docs/题目导入.md)。

### 3. 判题 Worker（C++ 单语言闭环）

先构建运行镜像：

```bash
docker build -t algojudge/runner:24.04 deploy/sandbox
```

再启动判题 Worker（需要后端服务已经启动）：

```bash
cd backend
mvn -pl algojudge-judge -am package -DskipTests
java -jar algojudge-judge/target/algojudge-judge-0.1.0-SNAPSHOT.jar
```

Worker 从 Redis Stream `judge:submissions` 取任务，在 Docker 容器中编译运行 C++17 代码，逐个执行 `data/testcases/` 下的测试点，把 AC / WA / TLE / CE 和逐用例耗时写回数据库。当前只开放 C++17，Java / Python / C 后续接入。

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
