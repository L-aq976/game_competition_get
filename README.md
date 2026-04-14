# Game Competition Hub

本项目是一个本地电竞赛事聚合站点，技术栈为 FastAPI + SQLAlchemy + MySQL。

当前已支持：
- 王者荣耀（HOK）与无畏契约（Valorant）比赛采集
- 采集 -> 标准化 -> 入库 -> 页面展示 全链路
- 首页焦点比赛、比赛列表、资讯列表、API 接口
- 电竞风 UI（状态颜色、分区展示）

## 1. 环境要求

- Windows 10/11
- Python 3.10+
- MySQL 8+

## 2. 安装步骤

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 3. 初始化数据库

执行：

```powershell
mysql -u root -p < scripts/init_db.sql
```

## 4. 配置环境变量

复制 `.env.example` 为 `.env`，至少确认以下配置：

```env
DATABASE_URL=mysql+pymysql://root:你的密码@127.0.0.1:3306/game_competition?charset=utf8mb4
INIT_DB_ON_START=true
COLLECT_INTERVAL_SECONDS=300
COLLECT_LIVE_INTERVAL_SECONDS=60
COLLECT_ACTIVE_WINDOW_MINUTES=180
COLLECT_RUN_ON_STARTUP=true
WEB_AUTO_REFRESH_SECONDS=60
```

说明：
- `COLLECT_INTERVAL_SECONDS`：全量轮询周期（秒）
- `COLLECT_LIVE_INTERVAL_SECONDS`：活跃窗口内高频轮询周期（秒）
- `COLLECT_ACTIVE_WINDOW_MINUTES`：活跃窗口范围（当前时间前后）
- `COLLECT_RUN_ON_STARTUP`：服务启动时是否立即触发一次采集
- `WEB_AUTO_REFRESH_SECONDS`：页面自动刷新间隔，设为 `0` 可关闭

## 5. 启动方式

### 方式 A：一键启动（推荐）

双击项目根目录的 `start.bat`，脚本会自动：
- 创建虚拟环境（若不存在）
- 安装依赖
- 启动服务

### 方式 B：手动启动

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

启动后访问：
- 首页：http://127.0.0.1:8000/
- 比赛页：http://127.0.0.1:8000/matches
- 资讯页：http://127.0.0.1:8000/news
- API 文档：http://127.0.0.1:8000/docs

## 6. 手动触发采集

```text
POST /api/collect-now?game=all
POST /api/collect-now?game=hok
POST /api/collect-now?game=valorant
POST /api/collect-now?game=all&include_news=true
```

说明：
- `all` 会同时采集两个游戏
- `include_news=true` 时会额外采集资讯
- 接口返回比赛与资讯的 `created/updated/received` 统计

## 8. 资讯采集（MVP）

- 资讯来源：B站电竞公开推荐接口（视频资讯 + 赛程快报）
- 每次执行 `collect-now` 或定时采集时，会自动尝试写入 `news`
- 使用 `url` 去重，避免重复入库

## 7. 页面展示规则（当前版本）

- 首页：每个游戏展示 2 场焦点比赛
	- 优先进行中（live）
	- 没有 live 时展示即将进行（scheduled）
- 比赛页：每个游戏最多展示 8 场
	- `scheduled` 优先，再 `live`，最后 `finished`


## 9. 常见问题

### 端口报错 WinError 10013

通常是 8000 端口已被占用（已运行一个 uvicorn）。

处理方式：
- 停掉旧进程（Ctrl+C）后再启动
- 或改端口：`--port 8001`

### 页面未刷新到最新样式或数据

- 浏览器强刷：Ctrl+F5
- 触发一次采集接口

## 10. 后续可扩展

- 增加资讯抓取并写入 `news`
- 增加采集失败重试与告警
- 支持更多电竞项目（通过扩展 collector）
