# 红色方块 - 测试用例文档

> 生成日期：2026-07-02
> 阶段：③ /sdd
> 上游：SDD.md

> **使用说明**：所有用例采用 Given-When-Then 格式 + 可直接执行的 curl 命令。
> 测试前请确认服务已启动：`python app.py`

---

## 〇、测试环境

| 项 | 值 |
|---|---|
| 服务地址 | http://127.0.0.1:8080 |
| 管理员账号 | admin / admin123 |
| 测试工具 | curl / Postman / Apifox |
| 测试顺序 | 先 1 注册登录，再 2 成绩，再 3 管理员 |

---

## 一、API-001 用户注册（POST /api/user/register）

### TC-001-01 正常注册
- **前置**：数据库中不存在用户名 testuser01
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/user/register -H "Content-Type: application/json" -d "{\"username\":\"testuser01\",\"password\":\"pass123\"}"
  ```
- **预期**：`code: 200`, `msg: "注册成功"`

### TC-001-02 用户名已存在
- **前置**：先执行 TC-001-01 注册 testuser01
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/user/register -H "Content-Type: application/json" -d "{\"username\":\"testuser01\",\"password\":\"pass456\"}"
  ```
- **预期**：`code: 400`, `msg: "用户名已存在"`

### TC-001-03 用户名为空
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/user/register -H "Content-Type: application/json" -d "{\"username\":\"\",\"password\":\"pass123\"}"
  ```
- **预期**：`code: 400`, `msg: "用户名和密码不能为空"`

### TC-001-04 密码过短（<4字符）
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/user/register -H "Content-Type: application/json" -d "{\"username\":\"testuser02\",\"password\":\"ab\"}"
  ```
- **预期**：`code: 400`, `msg: "密码长度至少4个字符"`

### TC-001-05 用户名过短（<2字符）
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/user/register -H "Content-Type: application/json" -d "{\"username\":\"a\",\"password\":\"pass123\"}"
  ```
- **预期**：`code: 400`, `msg: "用户名长度需2-30个字符"`

---

## 二、API-002 用户登录（POST /api/user/login）

### TC-002-01 正常登录（管理员）
- **前置**：数据库中已存在 admin 账号
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/user/login -H "Content-Type: application/json" -d "{\"username\":\"admin\",\"password\":\"admin123\"}"
  ```
- **预期**：
  - `code: 200`
  - `data.token` 为 32 位 hex 字符串
  - `data.role_type: 1`

### TC-002-02 正常登录（普通用户）
- **前置**：先执行 TC-001-01 注册 testuser01
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/user/login -H "Content-Type: application/json" -d "{\"username\":\"testuser01\",\"password\":\"pass123\"}"
  ```
- **预期**：
  - `code: 200`
  - `data.role_type: 2`

### TC-002-03 密码错误
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/user/login -H "Content-Type: application/json" -d "{\"username\":\"admin\",\"password\":\"wrongpwd\"}"
  ```
- **预期**：`code: 400`, `msg: "用户名或密码错误"`

### TC-002-04 用户名为空
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/user/login -H "Content-Type: application/json" -d "{\"username\":\"\",\"password\":\"admin123\"}"
  ```
- **预期**：`code: 400`, `msg: "用户名和密码不能为空"`

### TC-002-05 账户被禁用
- **前置**：数据库手动设置 `UPDATE t_user SET status=0 WHERE username='testuser01'`
- **输入**：用 testuser01 / pass123 登录
- **预期**：`code: 400`, `msg: "账户已禁用"`
- **后置**：恢复 `UPDATE t_user SET status=1 WHERE username='testuser01'`

---

## 三、API-003 用户登出（POST /api/user/logout）

### TC-003-01 正常登出
- **前置**：先执行 TC-002-02 获取 TOKEN
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/user/logout -H "Authorization: Bearer {{TOKEN}}"
  ```
- **预期**：`code: 200`, `msg: "已退出"`

### TC-003-02 未携带 Token
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/user/logout
  ```
- **预期**：`code: 401`

### TC-003-03 Token 已失效（登出后再用）
- **前置**：先执行 TC-003-01 登出
- **输入**：用同一 TOKEN 再次调用
- **预期**：`code: 401`, `msg: "Token已过期或无效"`

---

## 四、API-004 保存成绩（POST /api/score/save）

### TC-004-01 正常保存
- **前置**：已登录获取 TOKEN
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/score/save -H "Content-Type: application/json" -H "Authorization: Bearer {{TOKEN}}" -d "{\"score\":1200,\"lines\":15,\"duration\":180}"
  ```
- **预期**：`code: 200`, `msg: "保存成功"`

### TC-004-02 未登录保存
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/score/save -H "Content-Type: application/json" -d "{\"score\":1200,\"lines\":15,\"duration\":180}"
  ```
- **预期**：`code: 401`

### TC-004-03 分数为负数
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/score/save -H "Content-Type: application/json" -H "Authorization: Bearer {{TOKEN}}" -d "{\"score\":-100,\"lines\":0,\"duration\":10}"
  ```
- **预期**：`code: 400`, `msg: "分数参数无效"`

### TC-004-04 分数字段缺失
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/score/save -H "Content-Type: application/json" -H "Authorization: Bearer {{TOKEN}}" -d "{\"lines\":5,\"duration\":60}"
  ```
- **预期**：`code: 400`, `msg: "分数参数无效"`

### TC-004-05 消行数为负数
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/score/save -H "Content-Type: application/json" -H "Authorization: Bearer {{TOKEN}}" -d "{\"score\":100,\"lines\":-5,\"duration\":60}"
  ```
- **预期**：`code: 400`, `msg: "消行数或时长参数无效"`

---

## 五、API-005 历史成绩列表（GET /api/score/list）

### TC-005-01 正常查询（第一页）
- **前置**：已登录且至少保存过一条成绩
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/score/list?page=1&limit=10 -H "Authorization: Bearer {{TOKEN}}"
  ```
- **预期**：
  - `code: 200`
  - `data.total >= 1`
  - `data.list` 是数组，每项含 id/score/lines/duration/create_time

### TC-005-02 未登录查询
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/score/list?page=1&limit=10
  ```
- **预期**：`code: 401`

### TC-005-03 无成绩记录
- **前置**：用新注册无成绩的用户登录
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/score/list?page=1&limit=10 -H "Authorization: Bearer {{NEW_USER_TOKEN}}"
  ```
- **预期**：`code: 200`, `data.total: 0`, `data.list: []`

### TC-005-04 分页超出范围
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/score/list?page=99999&limit=10 -H "Authorization: Bearer {{TOKEN}}"
  ```
- **预期**：`code: 200`, `data.list: []`（不报错）

### TC-005-05 limit 过大自动修正
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/score/list?page=1&limit=999 -H "Authorization: Bearer {{TOKEN}}"
  ```
- **预期**：`code: 200`，limit 被修正为 10，正常返回

---

## 六、API-006 个人最高分（GET /api/score/best）

### TC-006-01 有成绩时查询
- **前置**：已登录且保存过成绩
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/score/best -H "Authorization: Bearer {{TOKEN}}"
  ```
- **预期**：
  - `code: 200`
  - `data.best_score` 为正整数
  - `data.best_lines` 为非负整数

### TC-006-02 无成绩时查询
- **前置**：用新注册无成绩的用户登录
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/score/best -H "Authorization: Bearer {{NEW_USER_TOKEN}}"
  ```
- **预期**：`code: 200`, `data.best_score: 0`, `data.best_lines: 0`

### TC-006-03 未登录查询
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/score/best
  ```
- **预期**：`code: 401`

---

## 七、API-007 获取用户信息（GET /api/user/info）

### TC-007-01 正常获取
- **前置**：已登录
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/user/info -H "Authorization: Bearer {{TOKEN}}"
  ```
- **预期**：`code: 200`, `data` 含 id/username/role_type

### TC-007-02 未登录
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/user/info
  ```
- **预期**：`code: 401`

### TC-007-03 Token 错误
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/user/info -H "Authorization: Bearer invalid_token_xxx"
  ```
- **预期**：`code: 401`, `msg: "Token已过期或无效"`

---

## 八、API-008 管理员-用户列表（GET /api/admin/users）

### TC-008-01 管理员正常查询
- **前置**：以 admin 登录获取 ADMIN_TOKEN
- **输入**：
  ```bash
  curl "http://127.0.0.1:8080/api/admin/users?page=1&limit=20" -H "Authorization: Bearer {{ADMIN_TOKEN}}"
  ```
- **预期**：
  - `code: 200`
  - `data.total >= 1`
  - `data.list` 是数组

### TC-008-02 普通用户无权限
- **前置**：以普通用户登录获取 USER_TOKEN
- **输入**：
  ```bash
  curl "http://127.0.0.1:8080/api/admin/users?page=1&limit=20" -H "Authorization: Bearer {{USER_TOKEN}}"
  ```
- **预期**：`code: 403`, `msg: "权限不足"`

### TC-008-03 未登录
- **输入**：
  ```bash
  curl "http://127.0.0.1:8080/api/admin/users?page=1&limit=20"
  ```
- **预期**：`code: 401`

---

## 九、API-009 管理员-成绩列表（GET /api/admin/scores）

### TC-009-01 管理员正常查询
- **前置**：以 admin 登录获取 ADMIN_TOKEN
- **输入**：
  ```bash
  curl "http://127.0.0.1:8080/api/admin/scores?page=1&limit=20" -H "Authorization: Bearer {{ADMIN_TOKEN}}"
  ```
- **预期**：
  - `code: 200`
  - `data.list` 每项含 username 字段（关联查询）

### TC-009-02 普通用户无权限
- **前置**：以普通用户登录获取 USER_TOKEN
- **输入**：
  ```bash
  curl "http://127.0.0.1:8080/api/admin/scores?page=1&limit=20" -H "Authorization: Bearer {{USER_TOKEN}}"
  ```
- **预期**：`code: 403`, `msg: "权限不足"`

### TC-009-03 未登录
- **输入**：
  ```bash
  curl "http://127.0.0.1:8080/api/admin/scores?page=1&limit=20"
  ```
- **预期**：`code: 401`

---

## 十、前端页面测试

### TC-FE-01 登录页面加载
- **操作**：浏览器访问 http://127.0.0.1:8080/login.html
- **预期**：页面正常显示，红色主题，含登录/注册表单

### TC-FE-02 游戏页面加载
- **操作**：浏览器访问 http://127.0.0.1:8080/game.html
- **预期**：页面正常显示，Canvas 游戏区域 300×600px，红色背景

### TC-FE-03 游戏操作-开始
- **操作**：点击"开始游戏"按钮
- **预期**：方块开始下落，分数/消行计数器开始更新

### TC-FE-04 游戏操作-移动
- **操作**：按左右方向键
- **预期**：方块左右移动

### TC-FE-05 游戏操作-旋转
- **操作**：按上方向键
- **预期**：方块顺时针旋转

### TC-FE-06 游戏操作-硬降
- **操作**：按空格键
- **预期**：方块瞬间落到底部

### TC-FE-07 游戏操作-暂停
- **操作**：按 P 键
- **预期**：游戏暂停，显示暂停提示

### TC-FE-08 历史成绩页
- **前置**：已登录
- **操作**：访问 http://127.0.0.1:8080/history.html
- **预期**：显示个人成绩列表，按时间倒序

---

## 十一、覆盖率矩阵

| 接口 | 正常用例 | 边界用例 | 异常用例 | 总数 |
|---|---|---|---|---|
| API-001 注册 | 1 | 2 | 2 | 5 |
| API-002 登录 | 2 | 0 | 3 | 5 |
| API-003 登出 | 1 | 0 | 2 | 3 |
| API-004 保存成绩 | 1 | 0 | 4 | 5 |
| API-005 成绩列表 | 1 | 2 | 2 | 5 |
| API-006 最高分 | 1 | 1 | 1 | 3 |
| API-007 用户信息 | 1 | 0 | 2 | 3 |
| API-008 管理员用户 | 1 | 0 | 2 | 3 |
| API-009 管理员成绩 | 1 | 0 | 2 | 3 |
| 前端页面 | 8 | 0 | 0 | 8 |
| **合计** | **18** | **5** | **19** | **42** |

---

## 十二、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-07-02 | 初稿 | AI-TL |