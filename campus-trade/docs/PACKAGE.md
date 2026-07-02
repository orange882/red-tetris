# 校园二手交易平台 - 打包与使用说明

> 版本：v1.0 | 更新日期：2026-06-26

---

## 一、打包产物说明

打包后生成 **单个可执行文件**，双击即可运行，**不需要安装 Python**。

| 系统 | 产物 | 大小 |
|------|------|------|
| macOS (Apple Silicon) | `校园二手交易平台` | ~8.5MB |
| macOS (Intel) | `校园二手交易平台` | ~8.5MB |
| Windows | `校园二手交易平台.exe` | ~9MB |

---

## 二、用户使用说明（分发给别人）

### 2.1 启动方式

| 系统 | 操作 |
|------|------|
| **macOS** | 双击 `校园二手交易平台`，终端会自动打开，显示启动信息 |
| **Windows** | 双击 `校园二手交易平台.exe`，会弹出命令行窗口显示启动信息 |

启动后会自动打开浏览器访问首页，如果没有自动打开，手动访问：

```
http://127.0.0.1:8080/static/index.html
```

### 2.2 关闭方式

- **macOS**：在终端窗口按 `Ctrl + C`
- **Windows**：在命令行窗口按 `Ctrl + C`，或直接关闭窗口

### 2.3 数据存储

- 首次启动自动创建 `campus_trade.db` 数据库文件
- 数据库文件位于可执行文件**同级目录**
- 数据持久保存，关闭后不会丢失

### 2.4 预置账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | `admin` | `admin123` |

普通用户通过注册页面自行注册。

### 2.5 局域网共享

启动后，同一 WiFi 下的同学可通过你的 IP 访问：

```
http://你的IP:8080/static/index.html
```

终端窗口会显示你的局域网 IP 地址。

---

## 三、打包流程（开发者）

### 3.1 前置条件

| 依赖 | 版本要求 |
|------|----------|
| Python | >= 3.10 |
| pip | 最新版 |

### 3.2 安装 PyInstaller

```bash
# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
pip install pyinstaller

# Windows
python -m venv .venv
.venv\Scripts\activate
pip install pyinstaller
```

### 3.3 打包命令

#### macOS（当前机器为 Apple Silicon M 系列）

```bash
cd campus-trade

# 清理上次打包产物
rm -rf build dist

# 打包
pyinstaller --onefile --clean \
  --name "校园二手交易平台" \
  --add-data "static:static" \
  --hidden-import=api.user_api \
  --hidden-import=api.goods_api \
  --hidden-import=api.category_api \
  --hidden-import=api.order_api \
  --hidden-import=api.comment_api \
  --hidden-import=api.favorite_api \
  --hidden-import=api.admin_api \
  --hidden-import=api.report_api \
  --hidden-import=utils.auth \
  --hidden-import=utils.response \
  --hidden-import=init_db_sqlite \
  src/app.py

# 产物在 dist/ 目录下
ls -lh dist/校园二手交易平台
```

#### Windows

```powershell
cd campus-trade

# 清理上次打包产物
rmdir /s /q build dist 2>nul

# 打包
pyinstaller --onefile --clean ^
  --name "校园二手交易平台" ^
  --add-data "static;static" ^
  --hidden-import=api.user_api ^
  --hidden-import=api.goods_api ^
  --hidden-import=api.category_api ^
  --hidden-import=api.order_api ^
  --hidden-import=api.comment_api ^
  --hidden-import=api.favorite_api ^
  --hidden-import=api.admin_api ^
  --hidden-import=api.report_api ^
  --hidden-import=utils.auth ^
  --hidden-import=utils.response ^
  --hidden-import=init_db_sqlite ^
  src/app.py

REM 产物在 dist\ 目录下
dir dist\
```

> **注意**：Windows 的 `--add-data` 分隔符是 `;`（分号），macOS/Linux 是 `:`（冒号）。

### 3.4 参数说明

| 参数 | 作用 | 是否必须 |
|------|------|----------|
| `--onefile` | 打包成单个文件 | ✅ 必须 |
| `--clean` | 清理临时文件 | 推荐 |
| `--name` | 自定义文件名 | 推荐 |
| `--add-data` | 打包静态资源文件夹 | ✅ 必须 |
| `--hidden-import` | 显式声明隐式导入的模块 | ✅ 必须（Flask Blueprint） |
| `--windowed` | 隐藏命令行窗口 | ❌ 本项目不加（需显示启动信息） |

### 3.5 打包原理

```
┌─────────────────────────────────────────┐
│  PyInstaller 打包流程                      │
├─────────────────────────────────────────┤
│  1. 分析 src/app.py 的 import 依赖链      │
│  2. 递归收集所有 .py 文件                 │
│  3. 收集 static/ 静态资源                 │
│  4. 收集 Python 解释器 + 标准库           │
│  5. 打包成单个可执行文件                   │
│  6. 运行时自动解压到临时目录               │
│  7. 执行 app.py 入口代码                  │
└─────────────────────────────────────────┘
```

### 3.6 关键适配点

本项目做了以下适配，确保打包后能正常运行：

| 适配点 | 说明 |
|--------|------|
| `sys._MEIPASS` 静态文件路径 | 打包后 static 文件夹在临时目录，`_resolve_static_folder()` 自动适配 |
| `pymysql` 延迟导入 | 仅在 MySQL 模式才 import，打包版无需此库 |
| 数据库自动初始化 | 首次启动检测 `campus_trade.db` 不存在则自动建表 |
| 自动打开浏览器 | 启动后 1.5 秒自动打开首页 |
| SQLite 模式 | 打包含弃 MySQL，用 SQLite 零依赖 |

---

## 四、文件目录结构

```
campus-trade/
├── src/
│   ├── app.py              ← 入口文件（打包入口）
│   ├── config.py           ← 配置（DB_ENGINE 切换数据库）
│   ├── db.py               ← 双引擎适配层（MySQL/SQLite）
│   ├── init_db_sqlite.py   ← SQLite 初始化脚本
│   ├── api/                ← 所有 API 蓝图
│   │   ├── user_api.py
│   │   ├── goods_api.py
│   │   ├── category_api.py
│   │   ├── order_api.py
│   │   ├── comment_api.py
│   │   ├── favorite_api.py
│   │   ├── admin_api.py
│   │   └── report_api.py
│   └── utils/
│       ├── auth.py          ← Token 认证
│       └── response.py      ← 统一响应格式
├── static/                  ← 前端静态资源（打包时带入）
│   ├── index.html
│   ├── login.html
│   ├── detail.html
│   ├── publish.html
│   ├── profile.html
│   ├── admin.html
│   ├── css/style.css
│   ├── js/app.js
│   └── img/placeholder.svg
├── campus_trade.spec        ← PyInstaller 配置文件
├── dist/                    ← 打包产物目录
│   └── 校园二手交易平台      ← 可执行文件
├── requirements.txt
├── init_sqlite.py           ← 手动初始化脚本
└── wsgi.py                  ← PythonAnywhere 部署入口
```

---

## 五、常见问题

### Q1：Mac 上双击没反应？

右键 → 打开，或在终端中运行：

```bash
cd 文件所在目录
./校园二手交易平台
```

### Q2：启动后浏览器没有自动打开？

手动访问 `http://127.0.0.1:8080/static/index.html`

### Q3：端口 8080 被占用？

终端会显示 `Address already in use`，先关掉占用进程：

```bash
# macOS
lsof -ti:8080 -sTCP:LISTEN | xargs kill -9

# Windows
netstat -ano | findstr :8080
taskkill /PID <PID号> /F
```

### Q4：数据库文件在哪？

在可执行文件的**同级目录**，名为 `campus_trade.db`。删除它即可重置所有数据。

### Q5：怎么换端口？

Windows 命令行：
```powershell
set PORT=9090
校园二手交易平台.exe
```

macOS 终端：
```bash
PORT=9090 ./校园二手交易平台
```

---

## 六、版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.0 | 2026-06-26 | 首次打包，支持 macOS/Windows |