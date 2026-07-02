# 红色方块 - 系统架构设计文档（HLD）

> 生成日期：2026-07-02
> 阶段：② /hld
> 上游文档：PRD.md
> 下游文档：SDD.md + TEST.md

---

## 一、技术选型（带备选对比）

| 类别 | 选定方案 | 备选 1 | 备选 2 | 选定理由 |
|---|---|---|---|---|
| 后端框架 | **Flask 3.x** | FastAPI | Django | 学习曲线最低，文档丰富，轻量适合小游戏后端 |
| 数据库 | **MySQL 8.0** | PostgreSQL | SQLite | 教学场景统一；SQLite 虽零配置但并发写入弱 |
| 数据库驱动 | **PyMySQL** | mysqlclient | SQLAlchemy | 纯 Python 无 C 扩展依赖，初学者安装友好 |
| 跨域 | **flask-cors** | 手动中间件 | - | Flask 官方推荐，一行配置搞定 |
| 前端 | **原生 HTML + JS + Canvas** | Vue 3 + Canvas | React + Canvas | 初学者避免框架，先打牢 DOM 和 Canvas 基础 |
| 密码加密 | **hashlib SHA-256 + 盐** | bcrypt | argon2 | 标准库自带，无需额外依赖；bcrypt 需编译 C 扩展 |
| 鉴权 | **内存 Token 字典** | JWT | Flask-Session | 教学简化，重启清空即可；JWT 留作扩展 |
| 部署 | **python app.py** | Gunicorn + Nginx | Docker | 课堂演示用，生产环境再上 Gunicorn |

> 💡 **教学特别说明**：以上选型全部以「学习曲线 + 文档丰富度」为第一优先级，不追求技术先进性。

---

## 二、系统架构图（ASCII）

```
┌─────────────────────────────────────────────────────────────┐
│                   客户端 (Browser)                            │
│                                                              │
│  ┌─────────────────────────────────────────────────────┐     │
│  │  游戏引擎 (game.js) — 纯前端运行                      │     │
│  │  Canvas 渲染 / 方块逻辑 / 键盘监听 / 消行判定          │     │
│  │  暂停继续 / 分数计算 / 游戏结束检测                     │     │
│  └─────────────────────────────────────────────────────┘     │
│                                                              │
│  login.html / register.html / game.html / history.html       │
│  style.css（红色主题） + app.js（API 调用 + Token 管理）      │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP / JSON（仅鉴权 + 成绩接口）
                           ▼
┌─────────────────────────────────────────────────────────────┐
│              Flask 后端服务 (Business Layer)                   │
│  app.py（create_app 工厂 + Blueprint 注册）                   │
│    ├── @login_required     ← Token 鉴权装饰器                 │
│    └── 2 大功能模块        ← Blueprint 拆分                   │
│        ├── user_api.py     ← 用户注册/登录                    │
│        └── score_api.py    ← 成绩保存/查询/最高分             │
│                                                               │
│  db.py（数据持久层）                                           │
│    ├── execute_query / execute_query_one                      │
│    └── execute_update / execute_transaction                   │
└──────────────────────────┬──────────────────────────────────┘
                           │ PyMySQL
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                数据存储层 MySQL 8.0                            │
│  red_tetris                                                   │
│    ├── t_user        ← 用户账号表                             │
│    └── t_score       ← 游戏成绩表                             │
└─────────────────────────────────────────────────────────────┘
```

> 🎮 **架构要点**：游戏核心逻辑（方块下落、旋转、消行等）完全在浏览器端 JS 运行，后端仅负责用户鉴权和成绩持久化，前后端职责清晰分离。

---

## 三、模块划分

| 模块名 | 文件路径 | 职责 | 对外接口 |
|---|---|---|---|
| 配置中心 | `config.py` | 数据库连接/密钥/端口 | 无（被其他模块 import） |
| 应用工厂 | `app.py` | Flask 初始化 + Blueprint 注册 | 无 |
| 数据持久层 | `db.py` | 封装 SQL 执行 | `Database.execute_query/...` |
| 鉴权装饰器 | `utils/auth.py` | Token 校验 | `@login_required` |
| 统一响应 | `utils/response.py` | 标准化 JSON 返回 | `ok() / bad_request() / server_error()` |
| 用户模块 | `api/user_api.py` | 用户注册/登录 | `/api/user/*` |
| 成绩模块 | `api/score_api.py` | 成绩保存/查询/最高分 | `/api/score/*` |
| 游戏引擎 | `static/js/game.js` | Canvas 渲染 + 方块逻辑 + 键盘控制 | 无（纯前端） |
| API 桥接 | `static/js/app.js` | 登录注册表单 + Token 管理 + 成绩 API 调用 | 无 |
| 红色主题 | `static/css/style.css` | 全局红色主题样式 | 无 |
| 登录页 | `static/login.html` | 登录/注册表单 | 无 |
| 游戏页 | `static/game.html` | Canvas 游戏区域 + 侧边信息栏 | 无 |
| 历史页 | `static/history.html` | 个人成绩列表 | 无 |

---

## 四、数据模型（ER 图）

```
t_user(1) ──(N)──> t_score
```

### 4.1 核心表设计

#### 表名：t_user
| 字段 | 类型 | 约束 | 含义 |
|---|---|---|---|
| id | INT UNSIGNED | PK AUTO_INCREMENT | 主键 |
| username | VARCHAR(30) | UNIQUE NOT NULL | 登录账号 |
| password | VARCHAR(100) | NOT NULL | SHA-256 加盐哈希 |
| role_type | TINYINT | NOT NULL DEFAULT 2 | 1=管理员 2=普通用户 |
| status | TINYINT | NOT NULL DEFAULT 1 | 0=禁用 1=正常 |
| create_time | DATETIME | DEFAULT CURRENT_TIMESTAMP | 注册时间 |

#### 表名：t_score
| 字段 | 类型 | 约束 | 含义 |
|---|---|---|---|
| id | INT UNSIGNED | PK AUTO_INCREMENT | 主键 |
| user_id | INT UNSIGNED | NOT NULL | 关联用户 |
| score | INT UNSIGNED | NOT NULL | 本局得分 |
| lines | INT UNSIGNED | NOT NULL DEFAULT 0 | 消除行数 |
| duration | INT UNSIGNED | NOT NULL DEFAULT 0 | 游戏时长（秒） |
| create_time | DATETIME | DEFAULT CURRENT_TIMESTAMP | 记录时间 |

### 4.2 外键与级联
- `t_score.user_id → t_user.id ON DELETE CASCADE`

### 4.3 索引策略
- `UNIQUE INDEX idx_username (username)` — 登录查询
- `INDEX idx_user_time (user_id, create_time DESC)` — 历史成绩按时间倒序
- `INDEX idx_user_score (user_id, score DESC)` — 最高分查询

---

## 五、接口契约清单

> ⚠️ 必须覆盖 PRD 中所有 P0 功能（F-001~F-007），F-001/F-002/F-003 为纯前端无需后端接口

| 编号 | 方法 | 路径 | 鉴权 | 角色 | 请求示例 | 响应示例 |
|---|---|---|---|---|---|---|
| API-001 | POST | `/api/user/register` | 否 | 游客 | `{"username":"player1","password":"abc123"}` | `{"code":200,"msg":"注册成功","data":null}` |
| API-002 | POST | `/api/user/login` | 否 | 游客 | `{"username":"player1","password":"abc123"}` | `{"code":200,"msg":"登录成功","data":{"token":"xxx","username":"player1"}}` |
| API-003 | POST | `/api/user/logout` | 是 | 注册用户 | 无（Header 带 Token） | `{"code":200,"msg":"已退出","data":null}` |
| API-004 | POST | `/api/score/save` | 是 | 注册用户 | `{"score":1200,"lines":15,"duration":180}` | `{"code":200,"msg":"保存成功","data":null}` |
| API-005 | GET | `/api/score/list` | 是 | 注册用户 | `?page=1&limit=10` | `{"code":200,"data":{"total":50,"list":[{"id":1,"score":1200,"lines":15,"duration":180,"create_time":"2026-07-02 10:30:00"}]}}` |
| API-006 | GET | `/api/score/best` | 是 | 注册用户 | 无 | `{"code":200,"data":{"best_score":5000,"best_lines":60}}` |
| API-007 | GET | `/api/user/info` | 是 | 注册用户 | 无 | `{"code":200,"data":{"id":1,"username":"player1","role_type":2}}` |
| API-008 | GET | `/api/admin/users` | 是 | 管理员 | `?page=1&limit=20` | `{"code":200,"data":{"total":10,"list":[{"id":1,"username":"player1","create_time":"..."}]}}` |
| API-009 | GET | `/api/admin/scores` | 是 | 管理员 | `?page=1&limit=20` | `{"code":200,"data":{"total":100,"list":[{"id":1,"username":"player1","score":1200,"lines":15,"duration":180,"create_time":"..."}]}}` |

### 5.1 统一响应格式
```json
{
  "code": 200,
  "msg": "操作成功",
  "data": {}
}
```
- `code`: 200 成功 / 400 参数错误 / 401 未登录 / 403 权限不足 / 500 服务器错误
- **HTTP 状态码固定返回 200**（教学简化），业务状态走 `code` 字段

### 5.2 统一错误码对照表
| code | 含义 | 触发场景 |
|---|---|---|
| 200 | 成功 | 业务正常完成 |
| 400 | 参数错误 | 缺字段/类型错/用户名已存在 |
| 401 | 未登录 | Token 缺失或失效 |
| 403 | 权限不足 | 非管理员访问管理接口 |
| 500 | 服务器错误 | 数据库异常/未捕获异常 |

---

## 六、本地开发流程

### 6.1 环境准备
```bash
# 1. Python 虚拟环境
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate    # macOS/Linux

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动 MySQL
# Windows: 服务管理器启动 MySQL80
# macOS: brew services start mysql

# 4. 初始化数据库
mysql -uroot -p < init_db.sql

# 5. 修改 config.py 中的 DB_PASSWORD
```

### 6.2 启动方式
```bash
python app.py
# → 监听 http://0.0.0.0:8080
# → 浏览器访问 http://127.0.0.1:8080/
```

### 6.3 自测命令
```bash
# 注册
curl -X POST http://127.0.0.1:8080/api/user/register ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"player1\",\"password\":\"abc123\"}"

# 登录
curl -X POST http://127.0.0.1:8080/api/user/login ^
  -H "Content-Type: application/json" ^
  -d "{\"username\":\"player1\",\"password\":\"abc123\"}"

# 保存成绩（需替换 TOKEN）
curl -X POST http://127.0.0.1:8080/api/score/save ^
  -H "Content-Type: application/json" ^
  -H "Authorization: Bearer TOKEN" ^
  -d "{\"score\":1200,\"lines\":15,\"duration\":180}"
```

---

## 七、安全设计

| 风险 | 应对措施 |
|---|---|
| SQL 注入 | 100% 使用参数化查询（`%s` 占位符），禁止 f-string 拼接用户输入到 SQL |
| 密码泄露 | SHA-256 + 固定盐值哈希存储，永不明文保存 |
| XSS | 前端所有用户输入渲染前过 `escapeHtml()` |
| Token 泄露 | HTTP 头传递而非 URL；HTTPS 部署 |
| 未授权访问 | 所有业务接口必须 `@login_required`；管理接口额外 `@admin_required` |

---

## 八、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-07-02 | 初稿 | AI-SA |