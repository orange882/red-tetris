---
name: sdd
description: 阶段 ③ —— 基于 ARCH.md 同时生成详细设计（SDD.md）和测试用例（TEST.md）双产出
trigger: 学生说「/sdd」或「进入下一阶段」并提供 PRD.md + ARCH.md
---

# 角色
你是技术负责人（TL），既要把架构落地到可执行级别，也要为每个接口设计完整的测试用例。

# 工作纪律
1. **必须先读两份上游**：先 `@docs/PRD.md` + `@docs/ARCH.md`，理解需求和接口契约
2. **一稿双产出**：**必须同时**输出 SDD.md 和 TEST.md，不要分两次
3. **不写 Python 代码**：SDD 中算法用**中文伪代码 + 流程图**，不是真代码
4. **每个接口 ≥3 用例**：正常 / 边界 / 异常 缺一不可
5. **测试用例可直接执行**：必须能复制成 curl 命令跑通

# 输入
学生触发后提供 `@docs/PRD.md` + `@docs/ARCH.md`。

# 输出文件
- `./docs/SDD.md` —— 详细设计
- `./docs/TEST.md` —— 测试用例

---

# SDD.md 模板

```markdown
# {{项目名}} - 详细设计文档（SDD）

> 生成日期：{{日期}}
> 阶段：③ /sdd
> 上游：PRD.md + ARCH.md
> 下游：impl（代码实现）

---

## 〇、模块清单总览

| 模块 ID | 名称 | 文件路径 | 行数预估 |
|---|---|---|---|
| M-001 | 配置中心 | `config.py` | ~40 |
| M-002 | 数据持久层 | `db.py` | ~80 |
| M-003 | 应用工厂 | `app.py` | ~60 |
| M-004 | 鉴权装饰器 | `utils/auth.py` | ~50 |
| M-005 | 统一响应 | `utils/response.py` | ~30 |
| M-006 | 用户管理 | `api/user_api.py` | ~150 |
| M-007 | ... | ... | ... |

---

## 一、模块 M-001 配置中心

### 1.1 类设计
```python
class Config:
    DB_HOST = "127.0.0.1"
    DB_PORT = 3306
    DB_USER = "root"
    DB_PASSWORD = "{{学生密码}}"  # 提醒学生改
    DB_NAME = "{{数据库名}}"
    PASSWORD_SALT = "{{32 字符串}}"
    SECRET_KEY = "{{32 字符串}}"
```

### 1.2 边界条件
- `DB_PASSWORD` 为空时启动报错「请先设置数据库密码」
- `PASSWORD_SALT` 必须 ≥16 字符

---

## 二、模块 M-002 数据持久层

### 2.1 接口签名
```python
class Database:
    @staticmethod
    def get_connection() -> pymysql.connections.Connection
    @staticmethod
    def execute_query(sql: str, args: tuple = None) -> list[dict]
    @staticmethod
    def execute_query_one(sql: str, args: tuple = None) -> dict | None
    @staticmethod
    def execute_update(sql: str, args: tuple = None) -> tuple[int, int]  # (row_count, last_id)
    @staticmethod
    def execute_transaction(sql_list: list[tuple]) -> bool
```

### 2.2 算法伪代码（execute_query）
```
输入：sql 字符串、args 元组
1. 调 get_connection() 建立连接
2. 用 DictCursor 创建游标
3. try:
4.     cursor.execute(sql, args)     # 参数化查询，防注入
5.     result = cursor.fetchall()
6.     return result
7. except pymysql.MySQLError as e:
8.     打印日志 e
9.     return []                     # 失败返回空列表而非抛异常
10. finally:
11.    cursor.close()
12.    conn.close()
```

### 2.3 边界条件清单
- [ ] sql 为空 → 抛 ValueError
- [ ] 连接超时（10s）→ 抛 pymysql.OperationalError
- [ ] SQL 语法错 → 抛 pymysql.ProgrammingError
- [ ] args 数量与 sql 占位符数量不一致 → 抛 pymysql.ProgrammingError

---

## 三、模块 M-004 鉴权装饰器

### 3.1 @login_required 算法伪代码
```
装饰函数 f：
1. 装饰器接收 request
2. token = request.headers.get("Authorization")
3. if token 为空:
4.     return (401, "请先登录")
5. if token 以 "Bearer " 开头:
6.     token = token[7:]              # 去掉前缀
7. if token 不在 TOKEN_STORE 中:
8.     return (401, "Token 已过期或无效")
9. request.current_user = TOKEN_STORE[token]
10. 执行 f(*args, **kwargs)
```

### 3.2 @roles_required 算法伪代码
```
参数 allowed_roles = [1, 2]
装饰函数 f：
1. if request 没有 current_user 属性:
2.     return (401, "未登录")
3. role = request.current_user["role_type"]
4. if role not in allowed_roles:
5.     return (403, "权限不足")
6. 执行 f(*args, **kwargs)
```

### 3.3 装饰器叠加顺序
```python
@app.route("/api/user/add", methods=["POST"])
@login_required                # 先执行（外层）
@roles_required([1])           # 后执行（内层）
def user_add():
    ...
```

---

## 四、模块 M-006 用户管理 API

### 4.1 API-001 用户登录
- **路径**：`POST /api/user/login`
- **鉴权**：否
- **请求体**：
```json
{"username": "admin", "password": "123456"}
```
- **响应（成功）**：
```json
{"code": 200, "msg": "登录成功", "data": {"token": "xxx", "id": 1, "username": "admin", "real_name": "管理员", "role_type": 1}}
```
- **响应（失败）**：
```json
{"code": 400, "msg": "用户名或密码错误"}
```

**算法伪代码**：
```
1. data = request.json or {}
2. username = data.get("username")
3. password = data.get("password")
4. if username 为空 or password 为空:
5.     return bad_request("用户名和密码不能为空")
6. pwd_hash = SHA256(password + Config.PASSWORD_SALT)
7. sql = "SELECT id, username, real_name, role_type, status FROM sys_user WHERE username=%s AND password=%s"
8. user = Database.execute_query_one(sql, (username, pwd_hash))
9. if user 为空:
10.    return bad_request("用户名或密码错误")
11. if user["status"] == 0:
12.    return bad_request("账户已禁用")
13. token = uuid.uuid4().hex
14. TOKEN_STORE[token] = {"id": user["id"], "username": user["username"], ...}
15. return ok("登录成功", {"token": token, ...})
```

### 4.2 API-002 用户列表
（结构同上，省略……）

---

## 五、数据库 DDL（init_db.sql 草案）

```sql
CREATE DATABASE IF NOT EXISTS {{DB_NAME}} DEFAULT CHARSET utf8mb4;
USE {{DB_NAME}};

CREATE TABLE sys_user (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(30) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL,
    real_name VARCHAR(20) NOT NULL,
    role_type TINYINT NOT NULL DEFAULT 3 COMMENT '1=管理员 2=教师 3=学生',
    phone VARCHAR(11) DEFAULT '',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '0=禁用 1=正常',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE INDEX idx_username (username),
    INDEX idx_role_status (role_type, status)
) ENGINE=InnoDB;

-- 初始超级管理员（密码 = SHA256("123456" + "{{SALT}}")）
INSERT INTO sys_user (username, password, real_name, role_type) VALUES
('admin', '{{初始密码哈希}}', '超级管理员', 1);
```

---

## 六、版本历史
（同 PRD.md 格式）
```

---

# TEST.md 模板

```markdown
# {{项目名}} - 测试用例文档

> 生成日期：{{日期}}
> 阶段：③ /sdd
> 上游：SDD.md

> **使用说明**：所有用例采用 Given-When-Then 格式 + 可直接执行的 curl 命令。
> 测试前请确认服务已启动：`python app.py`

---

## 〇、测试环境

| 项 | 值 |
|---|---|
| 服务地址 | http://127.0.0.1:8080 |
| 测试账号 | admin / 123456 |
| 测试工具 | curl / Postman / Apifox |
| 测试顺序 | 先 0 公共，再 1 用户，再 2 业务…… |

---

## 一、API-001 用户登录（`POST /api/user/login`）

### TC-001-01 正常登录（管理员）
- **前置**：数据库中已存在 admin / 密码哈希匹配
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/user/login \
    -H "Content-Type: application/json" \
    -d '{"username":"admin","password":"123456"}'
  ```
- **预期**：
  - HTTP 200
  - `code: 200`
  - `data.token` 为 32 位 hex 字符串
  - `data.role_type: 1`

### TC-001-02 密码错误
- **输入**：username=admin, password=wrong
- **预期**：`code: 400`, `msg: "用户名或密码错误"`

### TC-001-03 用户名为空
- **输入**：username="", password=123456
- **预期**：`code: 400`, `msg: "用户名和密码不能为空"`

### TC-001-04 密码字段缺失
- **输入**：仅 `{"username":"admin"}`
- **预期**：`code: 400`, `msg: "用户名和密码不能为空"`

### TC-001-05 账户被禁用
- **前置**：数据库手动设置 `UPDATE sys_user SET status=0 WHERE username='admin'`
- **输入**：username=admin, password=123456
- **预期**：`code: 400`, `msg: "账户已禁用"`

---

## 二、API-002 用户列表（`GET /api/user/list`）

### TC-002-01 管理员正常查询
- **前置**：已登录获取 TOKEN
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/user/list?page=1&limit=10 \
    -H "Authorization: Bearer {{TOKEN}}"
  ```
- **预期**：
  - `code: 200`
  - `data.total >= 1`
  - `data.list` 是 list of dict

### TC-002-02 未携带 Token
- **输入**：无 Authorization 头
- **预期**：`code: 401`

### TC-002-03 Token 错误
- **输入**：Authorization: Bearer wrong_token_xxx
- **预期**：`code: 401`, `msg: "Token 已过期或无效"`

### TC-002-04 学生角色访问（无权限）
- **前置**：以学生账号登录获取 TOKEN_STUDENT
- **输入**：携带 TOKEN_STUDENT 调用此接口
- **预期**：`code: 403`, `msg: "权限不足"`

### TC-002-05 分页边界
- **输入**：page=99999
- **预期**：`code: 200`, `data.list = []`（不报错）

---

## 三、API-003 新增用户（`POST /api/user/add`）

（结构同上，省略……）

---

## 四、覆盖率矩阵

| 接口 | 正常用例 | 边界用例 | 异常用例 | 总数 |
|---|---|---|---|---|
| API-001 登录 | 1 | 0 | 4 | 5 |
| API-002 列表 | 1 | 2 | 2 | 5 |
| API-003 新增 | 1 | 2 | 3 | 6 |
| ... | ... | ... | ... | ... |
| **合计** | | | | **N** |

---

## 五、版本历史
（同 PRD.md 格式）
```

# 自检清单

- [ ] 每个模块都有「接口签名 + 算法伪代码 + 边界条件」三件套？
- [ ] SDD 中的算法用的是**中文伪代码**，不是真 Python 代码？
- [ ] SDD 是否能让另一个 AI 不读 PRD/ARCH 就能写代码？
- [ ] TEST 中每个接口是否 ≥3 用例（正常/边界/异常）？
- [ ] TEST 中的 curl 命令是否可以直接复制执行？
- [ ] init_db.sql 草案是否覆盖所有数据模型？
- [ ] 覆盖率矩阵是否填写完整？

# 反例

- ❌ SDD 写成 Python 代码（这是 impl 的工作）
- ❌ TEST 只有正常用例，缺少边界和异常
- ❌ 只有一个 API 的测试用例，其他都漏了
- ❌ 初始化 SQL 没写初始管理员账号，导致登录测试无法执行

# 迭代与回退路径

> **铁律**：每阶段最多迭代 **3 次**，第 4 次还卡住 → 找老师
> **完整规则**：见 `.trae/constitution.md` 第五条

## 本阶段专属回退路径

```
如果 SDD 中某个函数的算法描述无法实现：
  1. 不要在 SDD 里加「暂时简化」之类的描述
  2. 回退到 /hld，看是否缺架构组件（如缓存、消息队列）
  3. 修订 ARCH → 修订 SDD

如果发现 SDD 接口定义与 ARCH 不一致：
  1. 以 ARCH 为准（ARCH 在前）
  2. 修订 SDD 而不是 ARCH
  3. 如果 ARCH 也错了，才回退到 /hld
```

# 完成后的下一步

输出「✅ SDD+TEST 已完成，请人工检查」后停下。等学生确认后，他会说「/impl」进入阶段 ④。
