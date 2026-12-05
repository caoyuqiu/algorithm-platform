# 本地开发服务脚本

用于一键启动 AlgoJudge（算法刷题平台）的本地开发环境：

- MySQL 8（Docker，端口 3308）
- Redis 7（Docker，端口 6380）
- 后端 Spring Boot（8081）
- 判题 worker（AlgoJudge Judge，无端口，消费 Redis 队列）
- 前端 Vite（5180）

## 前置条件

1. Windows 已安装 **Node.js 18+**，`node`、`npm` 可在命令行执行。
2. 已安装 **Docker Desktop** 并处于运行状态。
3. 已安装 **JDK 17+** 和 **Maven 3.9+**，`java`、`mvn` 可在命令行执行。
4. 判题需要 Docker 镜像 `algojudge/runner:24.04`（脚本检测不到会自动构建）。

## 使用方式

### 方式一：双击（推荐）

| 文件 | 作用 |
|---|---|
| `scripts/dev/start-dev.bat` | 启动容器、后端、判题 worker、前端 |
| `scripts/dev/stop-dev.bat` | 停止由脚本启动的后端 / 判题 / 前端 |
| `scripts/dev/restart-dev.bat` | 停止后重新启动 |
| `scripts/dev/status-dev.bat` | 查看 8081 / 5180 / 3308 / 6380 端口状态 |

启动成功后：

- 前端页面：http://localhost:5180/
- 后端接口：http://localhost:8081/api/v1/problems
- 健康检查：http://localhost:8081/actuator/health

### 方式二：命令行

在项目根目录执行：

```bash
node scripts/dev/dev.mjs start
node scripts/dev/dev.mjs stop
node scripts/dev/dev.mjs restart
node scripts/dev/dev.mjs status
```

## 脚本做了什么

`start` 会依次：

1. 检查本脚本启动的服务是否还活着，已运行则直接提示，不重复启动；
2. 检查 8081 / 5180 是否被占用，被占用时打印占用进程 PID；
3. 检查 Java、Maven、Node；
4. `docker compose -f deploy/docker-compose.yml up -d` 拉起 MySQL / Redis，并等端口就绪；
5. 检查判题镜像 `algojudge/runner:24.04`，缺失则 `docker build -t algojudge/runner:24.04 deploy/sandbox`；
6. 后端源码比 jar 新或缺少 jar 时执行 `mvn -q -DskipTests clean package`；
7. 前端没有 `node_modules` 时执行 `npm install`；
8. 启动后端、判题 worker、前端，写入 PID 记录，等健康检查通过后输出地址。

## 端口与数据

| 服务 | 端口 | 说明 |
|---|---|---|
| 前端 Vite | 5180 | `/api` 代理到 8081 |
| 后端 | 8081 | |
| MySQL | 3308 | 容器 `algojudge-mysql`，root / root123456，库 `algojudge` |
| Redis | 6380 | 容器 `algojudge-redis`，提交队列 `judge:submissions` |

题库用例读取 `data/testcases/<题目ID>/001.in|out`，判题临时目录为 `data/work/`，两者都不进 Git。

## 日志

```text
logs/dev/backend.log
logs/dev/judge.log
logs/dev/web.log
logs/dev/*.error.log
```

启动失败时脚本会自动打印对应日志的最后 25 行。

## 注意事项

- `stop` 只停止由本脚本启动的后端、判题和前端，**不会停止 Docker 容器**；容器需要停止时执行
  `docker compose -f deploy/docker-compose.yml down`。
- 关闭启动窗口不会停止服务（进程以独立方式运行），需要停止时运行 `stop-dev.bat`。
- 如果 8081 / 5180 被手动启动的进程占用，`start` 会直接报错并给出 PID，先 `taskkill /PID <pid> /F` 再启动。
- `mvn package` 默认不带 `desktop` profile，即 jar 里不含前端静态资源，前端由 Vite 提供；如需单 jar 部署，用
  `mvn -DskipTests -Pdesktop package`。
- 首次启动要拉镜像、编译、建库，耗时较长；之后启动会跳过这些步骤。
