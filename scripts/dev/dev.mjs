#!/usr/bin/env node
/**
 * AlgoJudge 本地开发服务管理脚本。
 *
 * 用法：
 *   node scripts/dev/dev.mjs start    启动 MySQL/Redis 容器、后端、判题 worker、前端
 *   node scripts/dev/dev.mjs stop     停止由本脚本启动的后端 / 判题 / 前端进程
 *   node scripts/dev/dev.mjs restart  重启
 *   node scripts/dev/dev.mjs status   查看端口与进程状态
 *
 * Windows 下可直接双击 scripts/dev/start-dev.bat 等批处理文件。
 */
import fs from 'node:fs';
import net from 'node:net';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '../..');
const BACKEND_DIR = path.join(ROOT, 'backend');
const FRONTEND_DIR = path.join(ROOT, 'frontend');
const COMPOSE_FILE = path.join(ROOT, 'deploy', 'docker-compose.yml');
const LOG_DIR = path.join(ROOT, 'logs', 'dev');
const PID_FILE = path.join(__dirname, '.dev-pids.json');
const RUNNER_IMAGE = 'algojudge/runner:24.04';
const RUNNER_DOCKERFILE_DIR = path.join(ROOT, 'deploy', 'sandbox');

const SERVER_PORT = 8081;
const WEB_PORT = 5180;
const MYSQL_PORT = 3308;
const REDIS_PORT = 6380;

const COMMAND = process.argv[2] || 'start';

function log(message) {
  console.log(message);
}

function fail(message) {
  console.error(`\n[失败] ${message}\n`);
  process.exit(1);
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function isAlive(pid) {
  try {
    process.kill(pid, 0);
    return true;
  } catch {
    return false;
  }
}

function readPids() {
  try {
    return JSON.parse(fs.readFileSync(PID_FILE, 'utf8'));
  } catch {
    return [];
  }
}

function writePids(items) {
  fs.writeFileSync(PID_FILE, JSON.stringify(items, null, 2));
}

function clearPids() {
  try {
    fs.unlinkSync(PID_FILE);
  } catch {
    // 不存在时忽略
  }
}

function probePort(host, port) {
  return new Promise((resolve) => {
    const socket = net.connect({ host, port });
    const done = (value) => {
      socket.destroy();
      resolve(value);
    };
    socket.setTimeout(800);
    socket.once('connect', () => done(true));
    socket.once('timeout', () => done(false));
    socket.once('error', () => done(false));
  });
}

// Vite 默认只监听 localhost（Windows 上优先 IPv6 ::1），所以两个地址都要探测
async function isPortOpen(port) {
  const results = await Promise.all([probePort('127.0.0.1', port), probePort('::1', port)]);
  return results.some(Boolean);
}

async function waitForPort(port, name, timeoutMs = 180000) {
  const started = Date.now();
  while (Date.now() - started < timeoutMs) {
    if (await isPortOpen(port)) return;
    await sleep(800);
  }
  throw new Error(`${name} 端口 ${port} 在 ${Math.round(timeoutMs / 1000)} 秒内未就绪`);
}

function waitForHttp(url, name, timeoutMs = 180000) {
  return new Promise((resolve, reject) => {
    const started = Date.now();
    const check = async () => {
      if (Date.now() - started > timeoutMs) {
        reject(new Error(`${name} 启动超时（${url}）`));
        return;
      }
      try {
        const response = await fetch(url, { signal: AbortSignal.timeout(2000) });
        if (response.ok) {
          resolve();
          return;
        }
      } catch {
        // 继续等待
      }
      setTimeout(check, 800);
    };
    void check();
  });
}

function tailLog(file, lines = 25) {
  try {
    if (!fs.existsSync(file)) return '';
    const content = fs.readFileSync(file, 'utf8').trimEnd().split(/\r?\n/);
    return content.slice(-lines).join('\n');
  } catch {
    return '';
  }
}

function runShell(command, cwd, stdio = 'inherit') {
  return spawnSync(process.env.ComSpec || 'cmd.exe', ['/d', '/s', '/c', command], {
    cwd,
    stdio,
  });
}

function ensureCommands() {
  const java = spawnSync('java', ['-version'], { stdio: 'ignore' });
  if (java.status !== 0) fail('未检测到 Java，请安装 JDK 17+ 并配置 PATH。');
  const mvn = runShell('mvn -v', ROOT, 'ignore');
  if (mvn.status !== 0) fail('未检测到 Maven，请安装 Maven 3.9+ 并配置 PATH。');
  const node = spawnSync(process.execPath, ['--version'], { stdio: 'ignore' });
  if (node.status !== 0) fail('未检测到 Node.js，请安装 Node.js 18+。');
}

function ensureDocker() {
  const info = spawnSync('docker', ['info'], { stdio: 'ignore' });
  if (info.status !== 0) fail('Docker 未启动，请先打开 Docker Desktop 并等待其就绪。');
}

async function ensureDatabase() {
  if (!fs.existsSync(COMPOSE_FILE)) {
    fail(`未找到 docker-compose 文件：${COMPOSE_FILE}`);
  }
  log(`[1/5] 启动 MySQL(${MYSQL_PORT}) / Redis(${REDIS_PORT}) 容器 ...`);
  const result = spawnSync('docker', ['compose', '-f', COMPOSE_FILE, 'up', '-d'], {
    cwd: ROOT,
    stdio: 'inherit',
  });
  if (result.status !== 0) fail('docker compose up -d 执行失败，请查看上面的 Docker 输出。');
  await waitForPort(MYSQL_PORT, 'MySQL', 120000);
  await waitForPort(REDIS_PORT, 'Redis', 120000);
}

function ensureRunnerImage() {
  const inspect = spawnSync('docker', ['image', 'inspect', RUNNER_IMAGE], { stdio: 'ignore' });
  if (inspect.status === 0) return;
  log(`[2/5] 未找到判题镜像 ${RUNNER_IMAGE}，开始构建（首次较慢）...`);
  const build = spawnSync('docker', ['build', '-t', RUNNER_IMAGE, RUNNER_DOCKERFILE_DIR], {
    cwd: ROOT,
    stdio: 'inherit',
  });
  if (build.status !== 0) fail(`判题镜像构建失败，请手动执行：docker build -t ${RUNNER_IMAGE} deploy/sandbox`);
}

function findJar(moduleDirName, artifactId) {
  const target = path.join(BACKEND_DIR, moduleDirName, 'target');
  if (!fs.existsSync(target)) return null;
  const jars = fs
    .readdirSync(target)
    .filter(
      (name) =>
        name.startsWith(`${artifactId}-`) &&
        name.endsWith('.jar') &&
        !name.endsWith('-sources.jar') &&
        !name.endsWith('-javadoc.jar'),
    )
    .map((name) => path.join(target, name));
  if (jars.length === 0) return null;
  jars.sort((a, b) => fs.statSync(b).mtimeMs - fs.statSync(a).mtimeMs);
  return jars[0];
}

function newestSourceTime() {
  let newest = 0;
  const scan = (dir) => {
    if (!fs.existsSync(dir)) return;
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      const full = path.join(dir, entry.name);
      if (entry.isDirectory()) scan(full);
      else newest = Math.max(newest, fs.statSync(full).mtimeMs);
    }
  };
  for (const module of ['algojudge-common', 'algojudge-server', 'algojudge-judge']) {
    scan(path.join(BACKEND_DIR, module, 'src', 'main'));
    const pom = path.join(BACKEND_DIR, module, 'pom.xml');
    if (fs.existsSync(pom)) newest = Math.max(newest, fs.statSync(pom).mtimeMs);
  }
  const rootPom = path.join(BACKEND_DIR, 'pom.xml');
  if (fs.existsSync(rootPom)) newest = Math.max(newest, fs.statSync(rootPom).mtimeMs);
  return newest;
}

function ensureBackendJars() {
  const serverJar = findJar('algojudge-server', 'algojudge-server');
  const judgeJar = findJar('algojudge-judge', 'algojudge-judge');
  const newest = newestSourceTime();
  const needBuild =
    !serverJar ||
    !judgeJar ||
    fs.statSync(serverJar).mtimeMs < newest ||
    fs.statSync(judgeJar).mtimeMs < newest;
  if (!needBuild) {
    log('[3/5] 后端 jar 已是最新，跳过构建');
    return;
  }
  log('[3/5] 检测到后端代码变更或缺少 jar，正在构建（首次可能较慢）...');
  const result = runShell('mvn -q -DskipTests clean package', BACKEND_DIR);
  if (result.status !== 0) {
    fail(
      '后端构建失败。请手动在 backend 目录执行 mvn -DskipTests clean package 查看原因；\n' +
        '若报错包含 Unable to rename ... jar.original 或“没有主清单属性”，通常是旧的 java 进程仍占用 jar，' +
        '先关闭相关 java 进程（或运行 stop-dev.bat）再重试。',
    );
  }
  if (!findJar('algojudge-server', 'algojudge-server') || !findJar('algojudge-judge', 'algojudge-judge')) {
    fail('构建结束但未找到 server / judge 的 jar，请检查 backend 下各模块 target 目录。');
  }
}

function ensureFrontendDeps() {
  const viteBin = path.join(FRONTEND_DIR, 'node_modules', 'vite', 'bin', 'vite.js');
  if (fs.existsSync(viteBin)) return;
  log('[4/5] 首次运行，安装前端依赖 ...');
  const result = runShell('npm install', FRONTEND_DIR);
  if (result.status !== 0) fail('npm install 失败，请手动在 frontend 目录执行并查看报错。');
}

function startProcess(name, command, args, cwd, port) {
  fs.mkdirSync(LOG_DIR, { recursive: true });
  const outFile = path.join(LOG_DIR, `${name}.log`);
  const errFile = path.join(LOG_DIR, `${name}.error.log`);
  const out = fs.openSync(outFile, 'w');
  const err = fs.openSync(errFile, 'w');
  const child = spawn(command, args, {
    cwd,
    env: process.env,
    detached: true,
    windowsHide: true,
    stdio: ['ignore', out, err],
    shell: false,
  });
  fs.closeSync(out);
  fs.closeSync(err);
  child.unref();
  return { name, pid: child.pid, port, log: outFile };
}

function portOwnerHint(port) {
  const result = spawnSync('netstat', ['-ano', '-p', 'tcp'], { encoding: 'utf8' });
  if (result.status !== 0 || !result.stdout) return '';
  const line = result.stdout
    .split(/\r?\n/)
    .find((item) => item.includes(`:${port} `) && item.includes('LISTENING'));
  if (!line) return '';
  const pid = line.trim().split(/\s+/).pop();
  return pid ? `占用进程 PID：${pid}（可执行 taskkill /PID ${pid} /F 关闭）` : '';
}

async function start() {
  const alive = readPids().filter((item) => isAlive(item.pid));
  if (alive.length > 0) {
    log('检测到本脚本启动的服务仍在运行：');
    for (const item of alive) log(`  - ${item.name} (PID ${item.pid})`);
    log('如需重启，请执行：node scripts/dev/dev.mjs restart（或双击 restart-dev.bat）');
    return;
  }
  clearPids();

  for (const [name, port] of [
    ['后端', SERVER_PORT],
    ['前端', WEB_PORT],
  ]) {
    if (await isPortOpen(port)) {
      const hint = portOwnerHint(port);
      fail(`端口 ${port}（${name}）已被占用，请先关闭占用进程。${hint ? '\n' + hint : ''}`);
    }
  }

  ensureCommands();
  ensureDocker();
  await ensureDatabase();
  ensureRunnerImage();
  ensureBackendJars();
  ensureFrontendDeps();

  const serverJar = findJar('algojudge-server', 'algojudge-server');
  const judgeJar = findJar('algojudge-judge', 'algojudge-judge');
  const started = [];
  try {
    log('[5/5] 启动后端 / 判题 worker / 前端 ...');
    started.push(startProcess('backend', 'java', ['-jar', serverJar], BACKEND_DIR, SERVER_PORT));
    started.push(startProcess('judge', 'java', ['-jar', judgeJar], BACKEND_DIR, null));
    started.push(
      startProcess(
        'web',
        process.execPath,
        [path.join(FRONTEND_DIR, 'node_modules', 'vite', 'bin', 'vite.js')],
        FRONTEND_DIR,
        WEB_PORT,
      ),
    );
    writePids(started);

    log('等待服务就绪 ...');
    await waitForHttp(`http://localhost:${SERVER_PORT}/actuator/health`, '后端');
    await waitForHttp(`http://localhost:${WEB_PORT}/`, '前端');
    await sleep(1500);
    const judgeProcess = started.find((item) => item.name === 'judge');
    if (!isAlive(judgeProcess.pid)) {
      throw new Error(`判题 worker 启动后立即退出，请查看日志：${judgeProcess.log}`);
    }

    log('\n启动成功：');
    log(`  前端页面  http://localhost:${WEB_PORT}/`);
    log(`  后端接口  http://localhost:${SERVER_PORT}/api/v1/problems`);
    log(`  健康检查  http://localhost:${SERVER_PORT}/actuator/health`);
    log(`  MySQL     localhost:${MYSQL_PORT}    Redis localhost:${REDIS_PORT}`);
    log(`\n日志目录：${LOG_DIR}`);
    log('停止服务：node scripts/dev/dev.mjs stop（或双击 stop-dev.bat）');
  } catch (error) {
    log(`\n启动失败：${error.message}`);
    for (const item of started) {
      log(`\n--- ${item.name} 日志 ---`);
      log(tailLog(item.log));
    }
    log('\n请根据日志排查；已启动的进程可用 stop-dev.bat 停止。');
    process.exitCode = 1;
  }
}

function killTree(pid) {
  if (process.platform === 'win32') {
    spawnSync('taskkill', ['/PID', String(pid), '/T', '/F'], { stdio: 'ignore' });
  } else {
    try {
      process.kill(-pid, 'SIGTERM');
    } catch {
      try {
        process.kill(pid, 'SIGTERM');
      } catch {
        // 忽略
      }
    }
  }
}

async function stop() {
  const items = readPids();
  if (items.length === 0) {
    log('没有找到本脚本启动的服务记录。');
    return;
  }
  for (const item of items) {
    if (isAlive(item.pid)) {
      killTree(item.pid);
      log(`已停止 ${item.name} (PID ${item.pid})`);
    }
  }
  clearPids();
  await sleep(800);
}

async function status() {
  log('端口状态：');
  for (const [name, port] of [
    ['后端', SERVER_PORT],
    ['前端', WEB_PORT],
    ['MySQL', MYSQL_PORT],
    ['Redis', REDIS_PORT],
  ]) {
    log(`  ${name} ${port}: ${(await isPortOpen(port)) ? '运行中' : '未运行'}`);
  }
  const items = readPids();
  if (items.length) {
    log('\n本脚本启动记录：');
    for (const item of items) {
      log(`  ${item.name} PID ${item.pid} ${isAlive(item.pid) ? '（运行中）' : '（已退出）'}`);
    }
  }
  const containers = spawnSync(
    'docker',
    ['ps', '--filter', 'name=algojudge', '--format', '{{.Names}} {{.Status}}'],
    { encoding: 'utf8' },
  );
  if (containers.status === 0 && containers.stdout.trim()) {
    log('\nDocker 容器：');
    for (const line of containers.stdout.trim().split(/\r?\n/)) log(`  ${line}`);
  }
}

async function main() {
  if (COMMAND === 'start') {
    await start();
  } else if (COMMAND === 'stop') {
    await stop();
  } else if (COMMAND === 'restart') {
    await stop();
    await start();
  } else if (COMMAND === 'status') {
    await status();
  } else {
    log('用法：node scripts/dev/dev.mjs <start|stop|restart|status>');
    process.exitCode = 1;
  }
}

await main();
