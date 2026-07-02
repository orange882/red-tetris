# 校园学生管理系统 - 系统架构设计文档（HLD）

> 生成日期：2026-06-21
> 阶段：② /hld
> 上游：PRD.md
> 下游：SDD.md + TEST.md

---

## 一、技术选型

| 类别 | 选定方案 | 备选 1 | 备选 2 | 选定理由 |
|---|---|---|---|---|
| 后端框架 | **Flask 3.x** | FastAPI | Django | 学习曲线最低，文档丰富 |
| 数据库 | **MySQL 8.0** | PostgreSQL | SQLite | 教学统一，配置简单 |
| 数据库驱动 | **PyMySQL** | mysqlclient | SQLAlchemy | 纯 Python，零编译依赖 |
| 跨域 | **flask-cors** | 手动中间件 | - | 一行代码搞定 |
| 鉴权 | **内存 Token** | JWT | Session | 教学简化，重启失效可接受 |
| 密码加密 | **SHA-256 + 盐** | bcrypt | argon2 | 标准库自带，零依赖 |

---

## 二、系统架构图

```
┌─────────────────────────────────────────────────────────┐
│              客户端 (Browser - 本期暂不实现)              │
└──────────────────────────┬──────────────────────────────┘
                           │ HTTP / JSON
                           ▼
┌─────────────────────────────────────────────────────────┐
│           Flask 后端 (Business Layer)                    │
│  app.py (create_app + 8 个 API + 错误兜底)                │
│    ├── /api/user/login                                  │
│    ├── /api/student/*                                   │
│    ├── /api/class/list                                  │
│    ├── /api/score/*                                     │
│    └── /api/notice/*                                    │
│  utils/auth.py  ← @login_required / @roles_required    │
│  utils/response.py ← 统一响应壳                          │
│  db.py ← Database 类                                     │
│  config.py ← Config 类                                  │
└──────────────────────────┬──────────────────────────────┘
                           │ PyMySQL
                           ▼
┌─────────────────────────────────────────────────────────┐
│            MySQL 8.0 (campus_sms_demo)                   │
│  ├── sys_user (系统用户)                                 │
│  ├── class_info (班级)                                   │
│  ├── student_info (学生档案)                             │
│  ├── student_score (成绩)                                │
│  └── sys_notice (公告)                                   │
└─────────────────────────────────────────────────────────┘
```

---

## 三、模块划分

| 模块 | 文件 | 职责 | 对外接口 |
|---|---|---|---|
| 配置 | `config.py` | DB 连接/密钥/端口 | 无 |
| 数据层 | `db.py` | SQL 封装 | `Database.execute_*` |
| 应用工厂 | `app.py` | Flask 初始化+路由 | 无 |
| 鉴权 | `utils/auth.py` | Token/角色 | `@login_required` |
| 响应 | `utils/response.py` | JSON 标准化 | `ok()` 等 |
| 学生 | `api/student_api.py` | 学生 CRUD | `/api/student/*` |
| 成绩 | `api/score_api.py` | 成绩 CRUD | `/api/score/*` |
| 班级 | `api/class_api.py` | 班级查询 | `/api/class/list` |
| 公告 | `api/notice_api.py` | 公告 CRUD | `/api/notice/*` |

---

## 四、数据模型

```
sys_user (1) ──(1)── student_info (N) ──(1)── class_info
   │                       │
   │                       └──(N)── student_score
   └──(N)── sys_notice (create_user)
```

### sys_user
| 字段 | 类型 | 约束 | 含义 |
|---|---|---|---|
| id | INT UNSIGNED | PK AUTO_INCREMENT | 主键 |
| username | VARCHAR(30) | UNIQUE NOT NULL | 登录账号 |
| password | VARCHAR(100) | NOT NULL | SHA-256 哈希 |
| real_name | VARCHAR(20) | NOT NULL | 真实姓名 |
| role_type | TINYINT | DEFAULT 3 | 1=管理员 2=教师 3=学生 |
| status | TINYINT | DEFAULT 1 | 0=禁用 1=正常 |
| create_time | DATETIME | DEFAULT NOW | 创建时间 |

### student_score 索引
- `UNIQUE INDEX idx_student_subject (student_id, subject_name, exam_term)` 防重复录入

---

## 五、接口契约清单

| 编号 | 方法 | 路径 | 鉴权 | 角色 |
|---|---|---|---|---|
| API-001 | POST | `/api/user/login` | 否 | 全部 |
| API-002 | GET | `/api/student/list` | 是 | 全部（学生仅自己） |
| API-003 | POST | `/api/student/add` | 是 | 管理员/教师 |
| API-004 | GET | `/api/class/list` | 是 | 全部 |
| API-005 | GET | `/api/score/list` | 是 | 全部（学生仅自己） |
| API-006 | POST | `/api/score/add` | 是 | 管理员/教师 |
| API-007 | GET | `/api/notice/list` | 是 | 全部 |
| API-008 | POST | `/api/notice/add` | 是 | 管理员/教师 |

统一响应：`{"code": 200/400/401/403/500, "msg": "...", "data": {...}}`
HTTP 状态码固定 200。

---

## 六、本地开发流程

```bash
# 1. 虚拟环境
python -m venv .venv
source .venv/bin/activate

# 2. 装依赖
pip install -r requirements.txt

# 3. 启动 MySQL
brew services start mysql

# 4. 修改 config.py 的 DB_PASSWORD
# 5. 初始化数据库
mysql -uroot -p < init_db.sql

# 6. 启动服务
cd src && python app.py
# → http://127.0.0.1:8080

# 7. 自测
python quick_test.py
```

---

## 七、安全设计

| 风险 | 应对 |
|---|---|
| SQL 注入 | 100% 参数化查询（`%s`） |
| 密码泄露 | SHA-256 + 固定盐 |
| 未授权 | `@login_required` 全覆盖 |
| 角色越权 | `@roles_required([1, 2])` |

---

## 八、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-21 | 初稿 | AI-Architect |
