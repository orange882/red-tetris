# campus_sms_demo —— AI-SDD 5 阶段工作流范例

> 这是配合 `教学文档/06_AI辅助SDD五阶段工作流.md` 的完整 demo。
> 5 个 docs 文件展示了 /prd → /hld → /sdd → /impl → /retro 五个阶段的产出物格式。

## 5 分钟跑起来

```bash
# 1. 装依赖
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. 启动 MySQL（macOS）
brew services start mysql

# 3. 编辑 src/config.py，把 DB_PASSWORD 改成你的密码

# 4. 初始化数据库
mysql -uroot -p < init_db.sql

# 5. 启动服务（新终端）
cd src && python app.py
# → 看到 "====== 启动 campus_sms_demo on port 8080 ======" 即可
# → 浏览器访问 http://127.0.0.1:8080/ 应返回 {"code":200,...}

# 6. 跑自测（再开一个终端）
python quick_test.py
# → 应看到 "🎉 全部测试通过！"
```

## 测试账号

| 账号 | 密码 | 角色 |
|---|---|---|
| admin | 123456 | 管理员 |
| 202601001 | 202601001 | 学生 |

## 项目结构

```
demo-campus-sms/
├── docs/
│   ├── PRD.md          ← 阶段 ① 产物（产品经理 Agent 写）
│   ├── ARCH.md         ← 阶段 ② 产物（架构师 Agent 写）
│   ├── SDD.md          ← 阶段 ③ 产物（技术负责人 Agent 写）
│   ├── TEST.md         ← 阶段 ③ 产物（同上，一稿双产出）
│   ├── OVERVIEW.md     ← 阶段 ⑤ 产物（技术作家 Agent 写）
│   └── FEATURE.md      ← 阶段 ⑤ 产物（同上）
├── src/
│   ├── config.py       ← M-001 配置中心
│   ├── db.py           ← M-002 数据持久层
│   ├── app.py          ← M-005 Flask 主程序 + 登录接口
│   ├── utils/
│   │   ├── auth.py     ← M-004 鉴权装饰器
│   │   └── response.py ← M-003 统一响应壳
│   └── api/
│       ├── student_api.py   ← M-006
│       ├── score_api.py     ← M-007
│       ├── class_api.py     ← M-008
│       └── notice_api.py    ← M-009
├── init_db.sql         ← M-010 建表 + 初始数据
├── requirements.txt
├── quick_test.py       ← M-011 自测脚本
└── README.md           ← 本文件
```

## 8 个 API 速查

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

## 对应课程讲义

- 流程学习：`教学文档/06_AI辅助SDD五阶段工作流.md`
- TRAE 配置：`配置说明.md`
- 技术栈详解：`01_AI辅助前后端综合编程实战教学文档.md`

## 常见错误

| 错误 | 原因 | 解决 |
|---|---|---|
| `ModuleNotFoundError: No module named 'flask'` | 未装依赖 | `pip install -r requirements.txt` |
| `pymysql.err.OperationalError: (2003, ...)` | MySQL 未启动 | `brew services start mysql` |
| `Access denied for user 'root'@'localhost'` | 密码错 | 改 `src/config.py` |
| `Unknown database 'campus_sms_demo'` | 未建库 | `mysql -uroot -p < init_db.sql` |
| self-test 全失败 | 服务未启动 | `cd src && python app.py` |
| `code:401` | Token 失效 | 重启服务后 Token 全部失效，重新登录 |
