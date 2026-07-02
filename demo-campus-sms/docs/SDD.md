# 校园学生管理系统 - 详细设计文档（SDD）

> 生成日期：2026-06-21
> 阶段：③ /sdd
> 上游：PRD.md + ARCH.md
> 下游：impl（代码实现）

---

## 〇、模块清单

| ID | 名称 | 文件 | 行数预估 |
|---|---|---|---|
| M-001 | 配置 | `src/config.py` | ~30 |
| M-002 | 数据层 | `src/db.py` | ~80 |
| M-003 | 响应壳 | `src/utils/response.py` | ~30 |
| M-004 | 鉴权 | `src/utils/auth.py` | ~50 |
| M-005 | 应用工厂 | `src/app.py` | ~100 |
| M-006 | 学生 API | `src/api/student_api.py` | ~80 |
| M-007 | 成绩 API | `src/api/score_api.py` | ~80 |
| M-008 | 班级 API | `src/api/class_api.py` | ~30 |
| M-009 | 公告 API | `src/api/notice_api.py` | ~50 |
| M-010 | 建表 | `init_db.sql` | ~80 |
| M-011 | 自测 | `quick_test.py` | ~100 |

---

## 一、M-001 config.py

```python
class Config:
    DB_HOST = "127.0.0.1"
    DB_PORT = 3306
    DB_USER = "root"
    DB_PASSWORD = ""  # 学生必须改
    DB_NAME = "campus_sms_demo"
    PASSWORD_SALT = "sms_demo_salt_2026"
    PORT = 8080
```

边界：
- DB_PASSWORD 为空时启动报错「请先设置 config.py 的 DB_PASSWORD」

---

## 二、M-002 db.py

```python
class Database:
    @staticmethod
    def get_connection() -> Connection
    @staticmethod
    def execute_query(sql, args=None) -> list[dict]
    @staticmethod
    def execute_query_one(sql, args=None) -> dict | None
    @staticmethod
    def execute_update(sql, args=None) -> tuple[int, int]  # (row_count, last_id)
```

伪代码（execute_query）：
```
1. conn = get_connection()
2. try:
3.   cursor = conn.cursor(DictCursor)
4.   cursor.execute(sql, args)        # 参数化，防注入
5.   return cursor.fetchall()
6. except MySQLError as e:
7.   log(e); return []
8. finally:
9.   conn.close()                     # 必须关
```

边界：
- SQL 语法错 → 返回 []（不抛）
- 连接超时 → 返回 []（不抛）
- args 与占位符数量不一致 → 返回 []（不抛）

---

## 三、M-003 utils/response.py

```python
def make_response(code, msg, data=None) -> tuple
def ok(msg="操作成功", data=None) -> tuple
def bad_request(msg="参数错误", data=None) -> tuple
def unauthorized(msg="请先登录", data=None) -> tuple
def forbidden(msg="权限不足", data=None) -> tuple
def server_error(msg="服务器错误", data=None) -> tuple
```

注意：HTTP 状态码永远返回 200，业务状态走 `code` 字段。

---

## 四、M-004 utils/auth.py

```python
TOKEN_STORE = {}

def login_required(f):
    """从 Authorization 头读 Bearer xxx，校验 TOKEN_STORE，挂 request.current_user"""

def roles_required(allowed_roles):
    """校验 request.current_user.role_type 是否在 allowed_roles 中"""
```

伪代码（login_required）：
```
1. token = request.headers.get("Authorization", "")
2. if not token: return unauthorized()
3. if token.startswith("Bearer "): token = token[7:]
4. if token not in TOKEN_STORE: return unauthorized("Token 无效")
5. request.current_user = TOKEN_STORE[token]
6. return f(*args, **kwargs)
```

---

## 五、M-005 app.py 关键逻辑

### 5.1 密码哈希
```python
def get_sha256(password: str) -> str:
    return hashlib.sha256((password + Config.PASSWORD_SALT).encode()).hexdigest()
```

### 5.2 API-001 用户登录
```
1. data = request.json or {}
2. username, password = data.get("username"), data.get("password")
3. if 两者任一为空: return bad_request("用户名和密码不能为空")
4. pwd_hash = get_sha256(password)
5. user = Database.execute_query_one(
       "SELECT id, username, real_name, role_type, status FROM sys_user WHERE username=%s AND password=%s",
       (username, pwd_hash))
6. if user 为空: return bad_request("用户名或密码错误")
7. if user["status"] == 0: return bad_request("账户已禁用")
8. token = uuid.uuid4().hex
9. TOKEN_STORE[token] = {...user 信息...}
10. return ok("登录成功", {"token": token, ...user})
```

### 5.3 API-005 成绩列表（学生自动过滤）
```
1. current_user = request.current_user
2. where = ["1=1"]; args = []
3. subject_name = request.args.get("subject_name", "")
4. exam_term = request.args.get("exam_term", "")
5. if subject_name: where.append("sc.subject_name = %s"); args.append(subject_name)
6. if exam_term: where.append("sc.exam_term = %s"); args.append(exam_term)
7. if current_user["role_type"] == 3:
8.   where.append("s.student_no = %s")
9.   args.append(current_user["username"])  # 学生只能看自己
10. where_str = " AND ".join(where)
11. sql = f"""
12.   SELECT sc.id, sc.subject_name, sc.score, sc.exam_term,
13.          s.student_name, s.student_no
14.   FROM student_score sc
15.   INNER JOIN student_info s ON sc.student_id = s.id
16.   WHERE {where_str}
17.   ORDER BY sc.id DESC LIMIT 50
18. """
19. data = Database.execute_query(sql, tuple(args))
20. return ok("查询成功", data)
```

---

## 六、M-006 学生 API

### API-002 学生列表
- 输入：`?page=1&limit=10&student_name=&class_id=`
- 输出：`{"total": 100, "list": [...]}`
- 学生角色：自动追加 `student_no = current_user.username`

### API-003 新增学生
- 必填：student_no, student_name, class_id
- 自动建 sys_user 账号（密码 = student_no）
- 用 `execute_transaction` 保证两步原子性

---

## 七、M-010 init_db.sql 草案

```sql
CREATE DATABASE IF NOT EXISTS campus_sms_demo DEFAULT CHARSET utf8mb4;
USE campus_sms_demo;

CREATE TABLE sys_user (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(30) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL,
    real_name VARCHAR(20) NOT NULL,
    role_type TINYINT NOT NULL DEFAULT 3,
    status TINYINT NOT NULL DEFAULT 1,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE class_info (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    class_name VARCHAR(50) NOT NULL,
    class_no VARCHAR(20) NOT NULL UNIQUE,
    teacher_id INT UNSIGNED
);

CREATE TABLE student_info (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    student_no VARCHAR(20) NOT NULL UNIQUE,
    student_name VARCHAR(20) NOT NULL,
    class_id INT UNSIGNED,
    user_id INT UNSIGNED,
    FOREIGN KEY (class_id) REFERENCES class_info(id),
    FOREIGN KEY (user_id) REFERENCES sys_user(id) ON DELETE CASCADE
);

CREATE TABLE student_score (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    student_id INT UNSIGNED NOT NULL,
    subject_name VARCHAR(20) NOT NULL,
    score DECIMAL(5,1) NOT NULL,
    exam_term VARCHAR(20) NOT NULL,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES student_info(id) ON DELETE CASCADE,
    UNIQUE INDEX idx_student_subject (student_id, subject_name, exam_term)
);

CREATE TABLE sys_notice (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(100) NOT NULL,
    content TEXT NOT NULL,
    create_user INT UNSIGNED,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 初始数据：admin / 123456
INSERT INTO sys_user (username, password, real_name, role_type) VALUES
('admin', '<填入 SHA256("123456" + "sms_demo_salt_2026") 的哈希>', '超级管理员', 1);
```

---

## 八、版本历史
| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-21 | 初稿 | AI-Tech-Lead |
