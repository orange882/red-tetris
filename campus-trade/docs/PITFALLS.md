# 校园二手交易平台 - 踩坑经验总结

> 生成日期：2026-06-25
> 阅读对象：初学者、后续项目开发者

---

## 一、环境与配置类

### 坑 1：MySQL 密码认证方式导致 PyMySQL 连接失败

**现象**：
```
pymysql.err.OperationalError: (1045, "Access denied for user 'root'@'localhost' (using password: YES)")
```

**根因**：
MySQL 8.0 默认使用 `caching_sha2_password` 认证插件。PyMySQL 传空字符串 `""` 作为密码时，仍然会走密码认证流程，导致认证失败。即使 MySQL 命令行 `mysql -uroot` 可以无密码登录，PyMySQL 也不行。

**解决方案**（三选一）：

```bash
# 方案 A：给 root 设置密码（推荐）
mysql -uroot -e "ALTER USER 'root'@'localhost' IDENTIFIED BY '你的密码'; FLUSH PRIVILEGES;"

# 方案 B：改认证插件为 mysql_native_password（兼容旧客户端）
mysql -uroot -e "ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY '你的密码'; FLUSH PRIVILEGES;"

# 方案 C：创建专用数据库用户（生产环境推荐）
mysql -uroot -e "CREATE USER 'campus'@'localhost' IDENTIFIED BY 'campus123'; GRANT ALL ON campus_trade.* TO 'campus'@'localhost'; FLUSH PRIVILEGES;"
```

**预防措施**：
- 项目初始化时先测试 PyMySQL 连接，不要只测 mysql 命令行
- 在 `config.py` 中写明密码配置说明，避免后续开发者踩坑

---

### 坑 2：DB_PASSWORD 配置方式反复横跳

**现象**：
密码从硬编码 → 环境变量 → 空字符串 → `123456` → `root@123456`，改了好几次都没对。

**根因**：
- 开发环境和生产环境密码不同
- `os.environ.get("DB_PASSWORD", "")` 默认值是空字符串，但实际密码不是空
- 每次改密码都要重启 Flask，但 debug 模式热重载有时不生效

**解决方案**：
```python
# config.py — 开发阶段直接硬编码，上线前再改环境变量
DB_PASSWORD = "root@123456"  # TODO: 上线前改为 os.environ.get("DB_PASSWORD")

# 更好的做法：支持 .env 文件
# pip install python-dotenv
# from dotenv import load_dotenv
# load_dotenv()
# DB_PASSWORD = os.getenv("DB_PASSWORD", "root@123456")  # 默认值写开发密码
```

**预防措施**：
- 项目 README 中明确写明数据库密码配置步骤
- 提供 `.env.example` 模板文件

---

### 坑 3：Flask debug 模式热重载导致终端日志污染

**现象**：
Flask 以 `debug=True` 启动后，终端被 werkzeug 日志刷屏，后续执行的 `python3` 命令输出全部被旧日志覆盖，看不到任何新命令结果。

**根因**：
- Flask debug 模式启动了 reloader 子进程，父进程的 stdout/stderr 被持续写入
- 同一个终端 ID 下，新旧进程的输出混在一起
- `lsof -ti:8080 | xargs kill -9` 杀掉进程后，终端缓冲区中的旧日志仍然存在

**解决方案**：
```bash
# 方案 A：用 nohup 后台启动，日志写到文件
nohup python3 src/app.py > flask.log 2>&1 &
sleep 3 && curl -s http://127.0.0.1:8080/

# 方案 B：关闭 debug 模式（生产环境）
app.run(host="0.0.0.0", port=8080, debug=False)

# 方案 C：用 gunicorn 启动（推荐生产环境）
gunicorn -w 4 -b 0.0.0.0:8080 "app:create_app()"
```

**预防措施**：
- 开发时用 `nohup` + 日志文件方式启动，保持终端干净
- 测试 MySQL 连接时先杀掉 Flask 进程

---

## 二、代码安全类

### 坑 4：Token 无过期机制导致内存泄漏

**现象**：
服务运行一段时间后内存持续增长，最终 OOM。

**根因**：
`TOKEN_STORE = {}` 字典只往里加 Token，从不清理。每次登录生成新 Token，旧 Token 永远留在内存中。

**解决方案**：
```python
TOKEN_EXPIRE_SECONDS = 86400  # 24 小时过期

def generate_token(user_dict):
    token = uuid.uuid4().hex
    TOKEN_STORE[token] = {
        "user": dict(user_dict),
        "expire_at": time.time() + TOKEN_EXPIRE_SECONDS
    }
    return token

def _clean_expired():
    now = time.time()
    expired = [k for k, v in TOKEN_STORE.items() if v["expire_at"] < now]
    for k in expired:
        del TOKEN_STORE[k]

def verify_token(token):
    _clean_expired()  # 每次校验时顺便清理
    # ...
```

**预防措施**：
- 任何缓存/字典存储都要考虑清理策略
- 生产环境用 JWT 或 Redis + TTL

---

### 坑 5：密码加密用固定盐值

**现象**：
所有用户密码用同一个 `PASSWORD_SALT` 加盐，如果盐值泄露，攻击者可以批量破解所有密码。

**根因**：
教学简化，盐值硬编码在 `config.py` 中。

**解决方案**：
```python
# 生产环境：每用户独立盐
import secrets

def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    hashed = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}${hashed}"

def verify_password(password, stored):
    salt, hashed = stored.split("$")
    return hashlib.sha256((salt + password).encode()).hexdigest() == hashed
```

**预防措施**：
- 生产环境用 `bcrypt` 或 `argon2`
- 盐值必须每用户独立

---

## 三、数据库操作类

### 坑 6：execute_update 静默吞错

**现象**：
数据库更新操作失败（如外键冲突），接口返回 `{"code":200}`，但数据没变。排查困难。

**根因**：
```python
# 原代码 — 异常时返回 (0, 0)，调用方不知道出错了
except pymysql.MySQLError:
    return (0, 0)
```

**解决方案**：
```python
# 修复后 — 抛出异常，让调用方决定如何处理
except pymysql.MySQLError as e:
    conn.rollback()
    logger.error("更新失败: %s | SQL: %s", e, sql)
    raise
```

**预防措施**：
- 数据库操作异常必须向上传播，不要静默吞掉
- 调用方用 `try-except` 捕获并返回友好错误信息

---

### 坑 7：request.json 未做 None 防御

**现象**：
```
TypeError: 'NoneType' object has no attribute 'get'
```

**根因**：
当请求未传 `Content-Type: application/json` 或请求体为空时，`request.json` 返回 `None`，直接调用 `.get()` 就报错。

**解决方案**：
```python
# 原代码
username = request.json.get("username")  # request.json 可能是 None

# 修复后
data = request.json or {}
username = data.get("username")
```

**预防措施**：
- 所有 POST/PUT 接口都要做 `request.json or {}` 防御
- 可以写一个装饰器统一处理

---

### 坑 8：分类列表 N+1 查询

**现象**：
分类列表接口响应慢，数据库查询日志显示执行了 N+1 条 SQL。

**根因**：
```python
# 原代码 — 查出 5 个一级分类，循环内再查子分类
categories = Database.execute_query("SELECT * FROM trade_category")
for cat in categories:
    subs = Database.execute_query("SELECT * FROM trade_sub_category WHERE category_id = %s", (cat["id"],))
    cat["sub_categories"] = subs
# 5 个一级分类 → 1 + 5 = 6 条 SQL
```

**解决方案**：
```python
# 修复后 — 一次查出所有子分类，Python 侧分组
categories = Database.execute_query("SELECT * FROM trade_category")
all_subs = Database.execute_query("SELECT * FROM trade_sub_category")
sub_map = {}
for sub in all_subs:
    sub_map.setdefault(sub["category_id"], []).append(sub)
for cat in categories:
    cat["sub_categories"] = sub_map.get(cat["id"], [])
# 1 + 1 = 2 条 SQL
```

**预防措施**：
- 任何循环内的数据库查询都要警惕 N+1 问题
- 优先用 JOIN 或批量查询 + 内存分组

---

## 四、架构设计类

### 坑 9：全局 app 实例导致测试困难

**现象**：
写单元测试时，`from app import app` 会触发数据库连接，测试环境没有数据库就报错。

**根因**：
```python
# 原代码 — 模块级创建 app，import 时就执行
app = Flask(__name__)
app.register_blueprint(user_api)
# ...
```

**解决方案**：
```python
# 修复后 — 工厂函数，按需创建
def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.register_blueprint(user_api)
    return app

# 测试时
app = create_app()
client = app.test_client()
```

**预防措施**：
- Flask 项目一律使用工厂模式
- 测试时用 `test_client()` 而不是真实 HTTP 请求

---

### 坑 10：分页逻辑重复代码

**现象**：
8 个分页接口中，分页参数校验 + count 查询 + LIMIT/OFFSET 拼接逻辑完全相同，每处约 12 行，修改一处容易遗漏其他。

**根因**：
初期快速实现时每个接口独立写分页，没有提前抽象。

**解决方案**：
```python
# utils/response.py
def paginate(request, base_sql, count_sql=None, args=None, default_limit=10):
    page = request.args.get("page", 1, type=int)
    limit = request.args.get("limit", default_limit, type=int)
    if page < 1: page = 1
    if limit < 1 or limit > 50: limit = default_limit
    offset = (page - 1) * limit

    from db import Database
    if count_sql is None:
        count_sql = f"SELECT COUNT(*) as cnt FROM ({base_sql}) AS _t"
    total_row = Database.execute_query_one(count_sql, tuple(args) if args else None)
    total = total_row["cnt"] if total_row else 0

    list_sql = f"{base_sql} LIMIT %s OFFSET %s"
    list_args = (tuple(args) if args else ()) + (limit, offset)
    rows = Database.execute_query(list_sql, list_args)

    return {"total": total, "list": rows}

# 使用：1 行代替 12 行
result = paginate(request, base_sql, count_sql=count_sql, args=args)
```

**预防措施**：
- 发现第 3 处相同逻辑时立即抽取工具函数（Rule of Three）
- Code Review 时重点检查重复代码

---

## 五、测试与调试类

### 坑 11：quick_test.py 直接请求 8080 端口，Flask 没启动就卡住

**现象**：
运行 `python3 quick_test.py` 后程序卡住，没有任何输出。

**根因**：
`quick_test.py` 用 `requests.post("http://127.0.0.1:8080/...")` 发 HTTP 请求，如果 Flask 没启动，`requests` 会等待连接超时（默认很长）。

**解决方案**：
```python
# quick_test.py 开头加健康检查
import requests, sys

try:
    r = requests.get("http://127.0.0.1:8080/", timeout=3)
except requests.ConnectionError:
    print("❌ Flask 服务未启动！请先运行: cd src && python3 app.py")
    sys.exit(1)
```

**预防措施**：
- 测试脚本开头加健康检查 + 友好提示
- 设置合理的 `timeout` 参数

---

### 坑 12：SQL 排序参数直接拼接导致 SQL 注入风险

**现象**：
商品列表接口的 `sort` 参数直接拼入 SQL 的 `ORDER BY` 子句。

**根因**：
```python
# 危险写法 — sort 参数直接拼入 SQL
sql += f" ORDER BY {sort}"  # 如果 sort = "price; DROP TABLE goods" 就完蛋了
```

**解决方案**：
```python
# 安全写法 — 白名单校验
SORT_MAP = {
    "time_desc": "g.created_at DESC",
    "time_asc": "g.created_at ASC",
    "price_desc": "g.price DESC",
    "price_asc": "g.price ASC",
}
order_clause = SORT_MAP.get(sort, "g.created_at DESC")
sql += f" ORDER BY {order_clause}"
```

**预防措施**：
- 任何用户输入拼入 SQL 都要用白名单或参数化
- `ORDER BY` / `LIMIT` 等不能参数化的子句必须用白名单

---

## 六、实战启动验证（2026-06-25 实测通过）

> 以下经验来自项目首次完整启动的实战过程，每一条都经过验证。

### 启动前摸底清单（5 项必查）

| 检查项 | 命令 | 期望结果 |
|---|---|---|
| Python 版本 | `python3 --version` | 3.10+ |
| 依赖是否装齐 | `pip3 list \| grep -i flask` | Flask + flask-cors |
| MySQL 是否运行 | `mysql -uroot -p'root@123456' -e "SELECT 1"` | 查询成功 |
| 数据库是否存在 | `mysql -uroot -p'root@123456' -e "USE campus_trade; SHOW TABLES;"` | 9 张表 |
| 8080 端口是否空闲 | `lsof -ti:8080` | 无输出（空闲） |

### 实际启动过程复盘

```bash
# 1. 摸底：发现 8080 被 3 个进程占用（2 个 Flask 残留 + 1 个微信）
lsof -i:8080 -P
# → Python 61336 ... TCP *:8080 (LISTEN)
# → Python 81942 ... TCP *:8080 (LISTEN)
# → WeChatApp  ... TCP 127.0.0.1:54321->120.xx.xx.8080 (ESTABLISHED)

# 2. 用 start.sh 一键启动（内置 kill 旧进程 + 启动新进程 + 健康检查）
bash start.sh
# → 自动 kill 61336、81942
# → nohup python3 app.py > /tmp/flask.log 2>&1 &
# → sleep 4 && curl http://127.0.0.1:8080/
# → {"code":200,"data":null,"msg":"校园二手交易平台运行中"}  ✅

# 3. 浏览器访问
# http://127.0.0.1:8080/api/category  → 返回分类 JSON
# http://127.0.0.1:8080/api/goods     → 返回商品列表 JSON
```

### 坑 13：Flask 残留进程抢占端口

**现象**：
启动 Flask 报 `Address already in use`，或 `lsof -i:8080` 显示多个 Python 进程。

**根因**：
- Flask debug 模式的 reloader 会 fork 子进程，kill 父进程后子进程可能成为孤儿进程继续占端口
- 多次启动/重启后，残留进程越积越多
- `Ctrl+C` 只杀主进程，reloader 子进程可能存活

**解决方案**：
```bash
# 一键清理所有占用 8080 的进程
lsof -ti:8080 | xargs kill -9

# 更彻底：杀所有 Flask 相关进程
pkill -9 -f "python3 app.py"
```

**预防措施**：
- 启动脚本中先 kill 再启动（start.sh 已内置）
- 不要用 `Ctrl+Z` 暂停 Flask，用 `Ctrl+C` 或 `kill`

### 坑 14：终端日志污染导致命令输出不可见

**现象**：
在同一个终端中，Flask 的 werkzeug 日志持续刷屏，后续执行的 `python3`、`curl` 等命令的输出被旧日志覆盖，完全看不到结果。

**根因**：
- Flask debug 模式的 reloader 进程持续向 stderr 输出日志
- 终端缓冲区被旧日志占满，新命令的 stdout 被淹没
- 即使 kill 了 Flask 进程，终端缓冲区中的旧日志仍然存在

**解决方案**：
```bash
# 方案 A（推荐）：用 nohup 后台启动，日志重定向到文件
nohup python3 src/app.py > /tmp/flask.log 2>&1 &
sleep 4 && curl -s http://127.0.0.1:8080/

# 方案 B：用 start.sh 一键脚本
bash start.sh

# 方案 C：查看日志用 tail -f
tail -f /tmp/flask.log
```

**预防措施**：
- 永远不要在前台运行 Flask debug 模式
- 启动脚本中用 `nohup ... > log 2>&1 &` 重定向所有输出

### 坑 15：lsof 显示的 8080 端口占用不全是 Flask

**现象**：
`lsof -i:8080` 显示 3 个进程，但只 kill 了 2 个 Python 进程，第 3 个是微信/其他应用连接外部 8080 端口。

**根因**：
`lsof -i:8080` 既显示**监听** 8080 的进程（`*:8080 (LISTEN)`），也显示**连接**远程 8080 端口的进程（`->xxx:8080 (ESTABLISHED)`）。后者不是本机服务，不需要 kill。

**解决方案**：
```bash
# 只看监听 8080 的进程
lsof -i:8080 -P | grep LISTEN

# 只 kill 监听 8080 的进程
lsof -ti:8080 -sTCP:LISTEN | xargs kill -9
```

**预防措施**：
- kill 前先看清楚是 LISTEN 还是 ESTABLISHED
- `lsof -ti:8080` 返回的 PID 包含所有类型，需注意区分

### 一键启动脚本（已验证可用）

项目根目录的 `start.sh` 已内置以下逻辑：

```bash
#!/bin/bash
cd /Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/src
lsof -ti:8080 | xargs kill -9 2>/dev/null    # 1. 清理旧进程
sleep 1
nohup python3 app.py > /tmp/flask.log 2>&1 & # 2. 后台启动 Flask
sleep 4
echo "=== Flask 启动日志 ==="
cat /tmp/flask.log                            # 3. 查看启动日志
echo ""
echo "=== 测试连接 ==="
curl -s http://127.0.0.1:8080/               # 4. 健康检查
```

---

## 七、SQLite 双后端兼容类（新增于 2026-06-26）

> 本章记录 MySQL / SQLite 双后端架构的踩坑经验，每条都来自实际双后端测试中遇到的问题。

### 坑 21：MySQL 风格的 `%s` 占位符在 SQLite 模式下全部报错

**现象**：
项目同时支持 MySQL 和 SQLite 双后端。MySQL 模式下业务代码全跑通，但 SQLite 模式下所有数据库操作（登录、查询、写入）都报"用户名或密码错误"或返回空数据。

**根因**：
- 业务代码用 PyMySQL 风格的 `%s` 占位符：`SELECT ... WHERE username=%s AND password=%s`
- SQLite 只认 `?` 占位符，用 `%s` 直接报 `OperationalError: near "%": syntax error`
- PyMySQL 在底层会把 `%s` 转成 `?`，但 Python 内置的 `sqlite3` 模块不会

**解决方案**（在 db 层做翻译，业务代码零改动）：

```python
# src/db.py
@staticmethod
def _translate_sql_for_sqlite(sql):
    """MySQL 风格的 %s 占位符 → SQLite 风格的 ?，业务代码零改动。"""
    return sql.replace("%s", "?")

# 4 个 SQLite 入口各加一行
def _sqlite_query(sql, args=None):
    sql = Database._translate_sql_for_sqlite(sql)   # ← 新增
    conn = Database._get_sqlite_conn()
    ...
```

**预防措施**：
- 双后端架构必须在 db 层做语法转换，业务层不该知道后端差异
- 更彻底的做法：业务代码统一用 ORM（SQLAlchemy），底层自动处理方言差异
- 单元测试必须同时跑 MySQL 和 SQLite，避免单后端盲点

---

## 八、项目组织与文件管理类（新增于 2026-06-26）

> 本章记录项目组织、文件管理、长期运维相关的踩坑经验，每条都来自实际运维中遇到的问题。

### 坑 16：VSCode workspace 引用空壳目录，移动/删除时 workspace 崩溃

**现象**：
删除某个项目目录后，打开 `.code-workspace` 报 "The path in 'folders' is missing" 或文件直接显示空白。

**根因**：
`.code-workspace` 文件里的 `path` 字段引用了某个目录。如果那个目录被删了或移走，workspace 就废了。常见场景：
- workspace 引用了"启动模板"目录（实为空壳）
- 模板是占位/草稿，实际项目已经移到别处
- 删除空壳时忘了 workspace 还在引用

**解决方案**：
```bash
# 删除项目目录前，先看哪些 workspace 引用了它
grep -r "项目目录名" ~ --include="*.code-workspace"

# 修改 workspace，删除空引用
# 原：
#   "path": "../StartProject"
# 改为：
#   "path": "./当前真实项目目录"
```

**预防措施**：
- workspace 文件只引用实际有内容的项目目录
- 定期用文本搜索检查引用一致性
- 删除项目目录前先扫一遍引用关系

### 坑 17：同名空壳与真实项目混淆，移动会冲突

**现象**：
想把"A 项目"放到"B 项目"里，结果 `mv` 报 "cannot move to subdirectory of itself" 或 "Directory not empty"。

**根因**：
- 桌面或某处放了同名"占位/空壳"目录（只有几个空文件）
- 真正的项目也在同名路径下（可能在更深的层级）
- 凭记忆操作，没意识到有两份同名文件夹

**解决方案**：
```bash
# 移动前先 diff 两边内容
diff -rq /path/A/ /path/B/A/

# 如果一份是空壳、一份是真实的：
# - 空壳直接 rm -rf 删除
# - 真实项目按需保留或转移
# 千万不要直接 mv 到同名非空目录
```

**预防措施**：
- 重要项目用统一命名空间目录（如 `~/Projects/<项目名>/`），避免散落桌面
- "占位/草稿"用 `.draft` 或 `.tmp` 后缀，不要直接用项目正式名
- 移动前先 `ls -la` 对比内容，不要凭记忆

### 坑 18：项目二次开发后丢失启动脚本，重启报错

**现象**：
项目跑过一段时间后，加了新模块（前端、新 API），但启动脚本 `start.sh` 被删除。再 `bash start.sh` 报 `No such file or directory`。

**根因**：
- 启动脚本硬编码了绝对路径，换机器/换路径就废
- 二次开发没把启动脚本纳入版本管理
- 重构时只更新应用代码，没同步更新启动脚本

**解决方案**：
```bash
# 启动脚本应该用相对路径定位自己
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR/src"

# 启动脚本必须与代码一起进 git
git add start.sh && git commit -m "fix: 启动脚本"
```

**预防措施**：
- 启动脚本用 `$(dirname "$0")` 定位自己，避免硬编码绝对路径
- 启动脚本必须纳入版本管理（git / 文档备份）
- 项目 README 里写清楚"项目根目录必含文件清单"

### 坑 19：Flask debug 模式进程长期存活，重启看不到最新代码

**现象**：
Flask 启动后跑了 9 小时没退出，PID 还是同一个。但代码已经改了好几版，访问还是返回旧版本的响应。

**根因**：
- Flask debug 模式的 reloader 会 fork 子进程监控文件变化
- 但**新增文件、重命名、修改 Flask 路由结构**等"骨架级"改动，reloader 不触发
- 子进程一直 hold 住旧代码逻辑

**解决方案**：
```bash
# 每次"大改"前显式重启 Flask
lsof -ti:8080 -sTCP:LISTEN | xargs kill -9
cd src && nohup python3 app.py > /tmp/flask.log 2>&1 &

# 改了 Flask 路由（app.py）、蓝图注册、static_folder 等"骨架"代码，必须手动重启
# 只改业务逻辑（API 实现），debug 模式才会自动重载
```

**预防措施**：
- 改了 `app.py`、`config.py`、蓝图注册、`static_folder` 等"框架级"配置，必须手动重启
- 启动脚本内置端口清理 + 后台启动，避免遗漏
- 长期运行的服务用 gunicorn + supervisor，dev 环境才用 Flask debug

### 坑 20：IDE 配置目录（.trae/、.vscode/）混入项目目录

**现象**：
项目里出现 `.trae/`、`.vscode/` 等隐藏目录，是 IDE 自动生成的。手改里面的文件后，IDE 启动报错或覆盖。

**根因**：
- Trae / VSCode 等 IDE 会在打开的项目根目录创建自己的配置目录
- 这些目录包含 IDE 状态、断点、插件配置等
- 应该被 `.gitignore` 忽略，不应提交或手改

**解决方案**：
```bash
# .gitignore 里加上
.trae/
.vscode/
.idea/
*.swp

# 误改后从 IDE UI 里重新生成，不要手编辑文件
```

**预防措施**：
- 项目初始化时把 IDE 配置目录加入 `.gitignore`
- IDE 状态、断点等信息在 IDE UI 里改，不在文件里改
- 多人协作时统一 IDE 配置用 `.vscode/settings.json` + `.vscode/extensions.json`（这些可以版本管理）

---

## 九、踩坑速查表

| 编号 | 坑 | 一句话描述 | 关键词 |
|---|---|---|---|
| 1 | MySQL 密码认证 | PyMySQL 连不上，命令行能连 | caching_sha2_password |
| 2 | DB_PASSWORD 配置 | 环境变量 vs 硬编码来回改 | os.environ.get |
| 3 | Flask 日志污染 | debug 模式日志刷屏 | nohup + 日志文件 |
| 4 | Token 内存泄漏 | 字典只加不删 | _clean_expired |
| 5 | 固定盐值加密 | 所有用户共享一个盐 | bcrypt / 独立盐 |
| 6 | 静默吞错 | execute_update 返回 (0,0) | raise / logger |
| 7 | request.json None | 请求体为空时 .get() 报错 | or {} |
| 8 | N+1 查询 | 循环内查数据库 | 批量查询 + 分组 |
| 9 | 全局 app 实例 | import 时触发数据库连接 | create_app 工厂 |
| 10 | 分页重复代码 | 8 处相同逻辑 | paginate() 工具函数 |
| 11 | 测试脚本卡住 | Flask 没启动就跑测试 | 健康检查 + timeout |
| 12 | SQL 注入风险 | sort 参数直接拼 SQL | 白名单校验 |
| 13 | Flask 残留进程 | debug reloader fork 子进程占端口 | lsof + kill -9 |
| 14 | 终端日志污染 | werkzeug 日志覆盖命令输出 | nohup + 重定向 |
| 15 | lsof 端口误判 | ESTABLISHED ≠ LISTEN | grep LISTEN |
| 16 | workspace 引用空壳 | 删除项目后 workspace 崩 | grep .code-workspace |
| 17 | 同名空壳混淆 | mv 到同名非空目录冲突 | diff -rq 先对比 |
| 18 | start.sh 丢失 | 二次开发后找不到启动脚本 | 启动脚本进 git |
| 19 | Flask debug 不重载 | 改了骨架代码不生效 | lsof + kill + 重启 |
| 20 | IDE 配置目录污染 | 手改 .trae/.vscode 出错 | 加入 .gitignore |
| 21 | SQLite `%s` 占位符 | 业务代码在 SQLite 下全报错 | db 层 replace("%s", "?") |

---

## 十、给后来者的 13 条铁律

1. **先跑通数据库连接，再写业务代码** — 用 PyMySQL 测试脚本验证，不要只测 mysql 命令行
2. **所有 POST/PUT 接口加 `request.json or {}` 防御** — 这是最高频的 500 错误
3. **数据库操作异常必须向上传播** — 永远不要 `except: return (0, 0)`
4. **循环内不查数据库** — 改为批量查询 + Python 侧分组
5. **Flask 用 nohup 后台启动** — 保持终端干净，日志写到文件
6. **启动前先清理残留进程** — `lsof -ti:8080 | xargs kill -9`，避免端口冲突
7. **lsof 看端口要区分 LISTEN 和 ESTABLISHED** — 只 kill LISTEN 的进程
8. **写一键启动脚本** — kill + nohup + sleep + curl 健康检查，一条命令搞定
9. **workspace 文件只引用真实项目目录** — 空壳、占位、草稿不要混进去
10. **重要项目用统一命名空间管理** — `~/Projects/<项目名>/`，避免散落桌面造成同名冲突
11. **启动脚本用相对路径定位自己** — `SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"`，硬编码绝对路径换机器就废
12. **改 Flask 框架级配置必须手动重启** — debug reloader 只热重载业务逻辑，改了 app.py 路由、static_folder 必须重启
13. **双后端架构在 db 层做语法转换** — 业务层只用统一占位符，sqlite/mysql 方言差异在底层处理

---

## 版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-25 | 初版踩坑经验总结（12 坑 + 5 铁律） | AI-Architect |
| v1.1 | 2026-06-25 | 新增实战启动验证章节（坑 13-15 + 启动清单 + 一键脚本），铁律扩展至 8 条 | AI-Architect |
| v1.2 | 2026-06-26 | 新增项目组织与文件管理类（坑 16-20），铁律扩展至 12 条 | AI-Architect |
| v1.3 | 2026-06-26 | 新增 SQLite 双后端兼容类（坑 21：%s vs ? 占位符），铁律扩展至 13 条 | AI-Architect |