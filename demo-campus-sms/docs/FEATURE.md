# campus_sms_demo - 功能解读文档

> 生成日期：2026-06-21
> 阶段：⑤ /retro
> 阅读对象：新加入项目的开发者、QA、用户

> **如何使用**：按用户故事（US-XXX）顺序阅读，每个故事含 PRD 描述 → 代码位置 → 操作步骤 → 验证方法。

---

## 〇、5 分钟跑起来

```bash
# 1. 启动 MySQL（macOS）
brew services start mysql
# Linux: sudo systemctl start mysql
# Windows: net start mysql

# 2. 装依赖
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. 编辑 src/config.py，把 DB_PASSWORD 改成你的 MySQL 密码

# 4. 初始化数据库
mysql -uroot -p < init_db.sql

# 5. 启动服务
cd src && python app.py
# → 访问 http://127.0.0.1:8080/ 应返回 {"code":200, ...}

# 6. 自测
python quick_test.py
# → 应看到 "🎉 全部测试通过！"
```

---

## 一、用户故事 US-001（管理员登录）

### 1.1 PRD 描述
> 作为管理员，我想要通过账号密码登录系统，以便进入管理后台。

### 1.2 代码实现位置
- `src/app.py` 的 `login()` 函数（约第 25 行）
- 密码哈希：同文件的 `_sha256()` 函数
- Token 存储：`src/utils/auth.py` 的 `TOKEN_STORE` 全局字典

### 1.3 完整操作步骤
1. 终端启动 MySQL：`brew services start mysql`
2. 终端启动服务：`cd src && python app.py`
3. 浏览器访问 `http://127.0.0.1:8080/` 看心跳
4. 用 curl 或 Apifox 调用登录接口（见 1.4）

### 1.4 curl 验证
```bash
# 登录
curl -X POST http://127.0.0.1:8080/api/user/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"123456"}'

# 预期响应
# {"code":200,"msg":"登录成功","data":{"token":"a1b2c3d4...","id":1,"username":"admin","real_name":"超级管理员","role_type":1}}
```

### 1.5 常见错误
| 错误 | 原因 | 解决 |
|---|---|---|
| `code:400 用户名或密码错误` | 密码哈希不匹配 | 确认 `init_db.sql` 已成功执行 |
| `code:401 请先登录` | Token 缺失 | 检查请求头 `Authorization: Bearer xxx` |

---

## 二、用户故事 US-002（管理员维护学生档案）

### 2.1 PRD 描述
> 作为管理员，我想要对学生信息进行增删改查，以便维护学籍档案。

### 2.2 代码实现位置
- `src/api/student_api.py` 的 `list_students()` 和 `add_student()`

### 2.3 完整操作步骤
1. 用 admin 登录拿 TOKEN（见 §1.4）
2. 调用学生列表接口（§2.4）
3. 调用新增学生接口（§2.4）

### 2.4 curl 验证
```bash
TOKEN="<从登录接口拿到>"

# 学生列表
curl "http://127.0.0.1:8080/api/student/list?page=1&limit=10" \
  -H "Authorization: Bearer $TOKEN"

# 新增学生（管理员/教师）
curl -X POST http://127.0.0.1:8080/api/student/add \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"student_no":"202601099","student_name":"测试学生","class_id":1}'
```

### 2.5 行为细节
- 新增学生会自动在 `sys_user` 表建一个**默认密码 = 学号** 的账号
- 用 `execute_transaction()` 保证「建账号 → 建档案」原子性
- 班级 ID 必须在 `class_info` 表中存在（否则返回 400）

---

## 三、用户故事 US-003（教师录入成绩）

### 3.1 代码位置
`src/api/score_api.py` 的 `add_score()`

### 3.2 curl 验证
```bash
TOKEN="<教师/管理员 TOKEN>"

curl -X POST http://127.0.0.1:8080/api/score/add \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"student_id":1,"subject_name":"语文","score":85.5,"exam_term":"2026秋"}'
```

### 3.3 防重复录入机制
数据库表 `student_score` 有 `UNIQUE INDEX idx_student_subject(student_id, subject_name, exam_term)`。重复录入时数据库报错，应用层返回 400 + 中文提示。

### 3.4 成绩范围校验
- `< 0` 或 `> 100` → 返回 400
- 非数字 → 返回 400

---

## 四、用户故事 US-004（学生查自己成绩）

### 4.1 代码位置
`src/api/score_api.py` 的 `list_scores()` + `src/utils/auth.py` 的角色判断

### 4.2 行为细节
**核心安全机制**：学生角色调用 `/api/score/list` 时，自动追加 `WHERE s.student_no = current_user.username`，**学生只能看到自己的成绩**。

### 4.3 curl 验证
```bash
# 用学生账号 202601001 登录拿 TOKEN_S
TOKEN_S=$(curl -s -X POST http://127.0.0.1:8080/api/user/login \
  -H "Content-Type: application/json" \
  -d '{"username":"202601001","password":"202601001"}' \
  | python3 -c "import json,sys; print(json.load(sys.stdin)['data']['token'])")

# 学生查询成绩
curl http://127.0.0.1:8080/api/score/list \
  -H "Authorization: Bearer $TOKEN_S"
# → 只返回张三一人的成绩

# 学生尝试发公告（应被拒）
curl -X POST http://127.0.0.1:8080/api/notice/add \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN_S" \
  -d '{"title":"学生发公告","content":"应被拒"}'
# → {"code":403,"msg":"权限不足，拒绝访问"}
```

---

## 五、核心工具函数解读

### 5.1 `Database.execute_query()` —— 通用查询
- **文件**：`src/db.py`
- **作用**：执行 SELECT，返回 `list[dict]`
- **调用方**：所有 GET 接口
- **示例**：
```python
users = Database.execute_query(
    "SELECT id, username FROM sys_user WHERE role_type = %s",
    (1,)
)
# → [{"id":1,"username":"admin"}, ...]
```

### 5.2 `Database.execute_update()` —— 增删改
- **文件**：`src/db.py`
- **作用**：执行 INSERT/UPDATE/DELETE，返回 `(row_count, last_id)`
- **示例**：
```python
row_count, new_id = Database.execute_update(
    "INSERT INTO sys_notice (title, content, create_user) VALUES (%s, %s, %s)",
    ("标题", "内容", 1)
)
# → (1, 1)  # 插入了 1 行，自增 ID 是 1
```

### 5.3 `Database.execute_transaction()` —— 多 SQL 事务
- **文件**：`src/db.py`
- **作用**：多步操作要么全成要么全失败
- **使用场景**：新增学生（建账号 + 建档案）
- **示例**：
```python
success = Database.execute_transaction([
    ("INSERT INTO sys_user (...) VALUES (%s, ...)", ("user1", ...)),
    ("INSERT INTO student_info (...) VALUES (%s, ...)", ("user1", ...)),
])
# True 或 False
```

### 5.4 `@login_required` —— Token 鉴权装饰器
- **文件**：`src/utils/auth.py`
- **作用**：拦截未登录请求
- **使用**：所有需要登录的接口上方
- **副作用**：把用户信息挂到 `request.current_user`

### 5.5 `@roles_required([1, 2])` —— 角色校验装饰器
- **文件**：`src/utils/auth.py`
- **作用**：拦截角色不符请求
- **使用**：必须叠加在 `@login_required` 下方
- **角色码**：1=管理员 2=教师 3=学生

### 5.6 `ok() / bad_request()` —— 统一响应
- **文件**：`src/utils/response.py`
- **作用**：标准化 JSON 返回
- **使用**：
```python
return ok("查询成功", data)              # code:200
return bad_request("参数错误")            # code:400
return unauthorized("Token 失效")          # code:401
```

---

## 六、API 完整清单

| 编号 | 方法 | 路径 | curl 示例 |
|---|---|---|---|
| API-001 | POST | `/api/user/login` | 见 §1.4 |
| API-002 | GET | `/api/student/list` | 见 §2.4 |
| API-003 | POST | `/api/student/add` | 见 §2.4 |
| API-004 | GET | `/api/class/list` | `curl http://127.0.0.1:8080/api/class/list -H "Authorization: Bearer $TOKEN"` |
| API-005 | GET | `/api/score/list` | 见 §4.3 |
| API-006 | POST | `/api/score/add` | 见 §3.2 |
| API-007 | GET | `/api/notice/list` | `curl http://127.0.0.1:8080/api/notice/list -H "Authorization: Bearer $TOKEN"` |
| API-008 | POST | `/api/notice/add` | 同 §4.3 学生版（应返回 403） |

---

## 七、数据库表结构速查

```sql
USE campus_sms_demo;
SHOW TABLES;
-- +------------------------+
-- | class_info             |
-- | student_info           |
-- | student_score          |
-- | sys_notice             |
-- | sys_user               |
-- +------------------------+

DESC sys_user;
DESC student_info;
DESC student_score;
```

5 张表的关键关系：
```
sys_user (1) ──(1)── student_info (N) ──(1)── class_info
sys_user (1) ──(N)── sys_notice
student_info (1) ──(N)── student_score
```

---

## 八、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-21 | 初稿（基于实际代码反向生成） | AI-Tech-Writer |
