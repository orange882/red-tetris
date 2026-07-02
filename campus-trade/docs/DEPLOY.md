# campus-trade - 部署文档

> 生成日期：2026-06-26
> 阶段：⑤.5 /deploy

---

## 一、部署信息

| 项 | 值 |
|---|---|
| 平台 | PythonAnywhere（推荐）/ Render（备选） |
| URL | 部署后填写 |
| 技术栈 | Python 3.10 + Flask + SQLite |
| 数据库 | SQLite（免费，无需额外配置） |

---

## 二、选型理由

| 对比项 | PythonAnywhere | Render |
|---|---|---|
| 免费额度 | 1个Web App，512MB存储 | 750小时/月 |
| MySQL | 仅付费版 | 仅付费版 |
| SQLite | ✅ 免费可用 | ✅ 免费可用（但重启丢数据，需挂载持久卷） |
| 注册难度 | ⭐⭐ 需邮箱注册 | ⭐ GitHub登录 |
| 推荐度 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |

**选择 PythonAnywhere**：免费版原生支持 SQLite 持久存储，适合教学项目。

---

## 三、核心改造：MySQL → SQLite

项目已通过环境变量 `DB_ENGINE` 实现 MySQL/SQLite 双模式切换：

- **本地开发**：`DB_ENGINE=mysql`（默认），继续用 MySQL
- **部署上线**：`DB_ENGINE=sqlite`，自动切换到 SQLite

关键文件：
- `src/config.py` — 新增 `DB_ENGINE`、`DB_SQLITE_PATH` 环境变量
- `src/db.py` — 双引擎适配层，根据 `DB_ENGINE` 自动路由
- `init_sqlite.py` — SQLite 数据库初始化脚本
- `wsgi.py` — WSGI 入口，自动设置 `DB_ENGINE=sqlite`

---

## 四、PythonAnywhere 部署步骤

### Step 1：注册账号

1. 访问 https://www.pythonanywhere.com/registration/
2. 选 **Beginner** 计划（免费）
3. 完成邮箱验证

### Step 2：上传代码

方式A — 通过 GitHub（推荐）：
```bash
# 本地先推到 GitHub
cd campus-trade
git init
git add .
git commit -m "🚀 准备部署"
git remote add origin https://github.com/YOUR_USERNAME/campus-trade.git
git push -u origin main

# PythonAnywhere Bash Console 中
git clone https://github.com/YOUR_USERNAME/campus-trade.git
cd campus-trade
```

方式B — 直接上传：
1. Dashboard → Files
2. 上传整个 campus-trade 目录

### Step 3：创建虚拟环境

在 PythonAnywhere Bash Console 中：
```bash
cd ~/campus-trade
mkvirtualenv --python=python3.10 campus-env
pip install Flask flask-cors
```

> 注意：SQLite 模式不需要 PyMySQL，只需 Flask 和 flask-cors

### Step 4：初始化数据库

```bash
cd ~/campus-trade
DB_ENGINE=sqlite python3 init_sqlite.py
# 输出：SQLite 数据库初始化完成
# 管理员账号：admin / admin123
```

### Step 5：配置 Web App

1. Dashboard → Web → **Add a new web app**
2. 选择 **Manual configuration**
3. 选择 **Python 3.10**

### Step 6：配置 WSGI 文件

1. 点击 Web 页面的 **WSGI configuration file** 链接
2. 替换全部内容为：

```python
import os
import sys

path = '/home/YOUR_USERNAME/campus-trade'
if path not in sys.path:
    sys.path.insert(0, path)

os.environ["DB_ENGINE"] = "sqlite"

from src.app import app as application
```

> ⚠️ 把 `YOUR_USERNAME` 替换成你的 PythonAnywhere 用户名

### Step 7：配置虚拟环境

Web 页面 → **Virtualenv** 区域输入：
```
/home/YOUR_USERNAME/.virtualenvs/campus-env
```

### Step 8：配置静态文件

Web 页面 → **Static files** 区域：

| URL | Directory |
|---|---|
| `/static/` | `/home/YOUR_USERNAME/campus-trade/static/` |

### Step 9：Reload 并访问

1. 点击绿色 **Reload** 按钮
2. 访问 `https://YOUR_USERNAME.pythonanywhere.com/static/index.html`

### Step 10：验证

```bash
# 健康检查
curl https://YOUR_USERNAME.pythonanywhere.com/
# 期望：{"code":200,"msg":"校园二手交易平台运行中","data":null}

# 分类接口
curl https://YOUR_USERNAME.pythonanywhere.com/api/category
# 期望：{"code":200,"data":[...]}
```

---

## 五、环境变量 / 敏感信息

| 变量 | 用途 | 存储位置 |
|---|---|---|
| `DB_ENGINE` | 数据库引擎切换 | WSGI 文件中硬编码 `sqlite` |
| `DB_SQLITE_PATH` | SQLite 数据库路径 | 默认项目根目录 `campus_trade.db` |
| `PASSWORD_SALT` | 密码加盐 | 默认值即可（教学项目） |

⚠️ **绝对不要把数据库密码提交到 git！**（本项目部署用 SQLite 无密码）

---

## 六、回滚方案

```bash
# 方案1：通过 PythonAnywhere Web 页面
# → 点击 Reload 按钮即可重载代码

# 方案2：通过 Git 回滚代码
cd ~/campus-trade
git log --oneline | head -5          # 找到上一个能跑的 commit
git reset --hard <commit_hash>       # 回滚
# → 回到 Web 页面点击 Reload

# 方案3：数据库回滚
cd ~/campus-trade
rm campus_trade.db                   # 删掉当前数据库
DB_ENGINE=sqlite python3 init_sqlite.py  # 重新初始化
# → 回到 Web 页面点击 Reload
```

---

## 七、常见错误

| 错误 | 原因 | 解决 |
|---|---|---|
| `ImportError: No module named 'flask'` | 虚拟环境没装依赖 | 重做 Step 3 |
| `no such table: trade_user` | 数据库未初始化 | 重做 Step 4 |
| `DisallowedHost at /` | Flask 拒绝外部 Host | 在 `app.py` 的 `create_app` 中加 `app.config["SERVER_NAME"] = "YOUR_USERNAME.pythonanywhere.com"` |
| 静态文件 404 | Static files 未配置 | 检查 Step 8 的路径是否正确 |
| `Permission denied: campus_trade.db` | 数据库文件权限不足 | `chmod 666 campus_trade.db` |
| 页面空白 | WSGI 文件路径错误 | 检查 Step 6 的 `YOUR_USERNAME` 是否替换 |

---

## 八、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-26 | 首次部署，MySQL→SQLite 迁移 | AI-SDD |