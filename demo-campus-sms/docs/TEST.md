# 校园学生管理系统 - 测试用例文档

> 生成日期：2026-06-21
> 阶段：③ /sdd
> 上游：SDD.md

> 使用说明：所有用例 Given-When-Then 格式 + 可执行 curl。
> 测试前：`python src/app.py` 已启动

---

## 〇、测试环境

| 项 | 值 |
|---|---|
| 服务地址 | http://127.0.0.1:8080 |
| 初始账号 | admin / 123456 |
| 测试顺序 | 0 公共 → 1 登录 → 2 业务 |

---

## 一、API-001 用户登录（`POST /api/user/login`）

### TC-001-01 管理员正常登录
```bash
curl -X POST http://127.0.0.1:8080/api/user/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"123456"}'
```
- 期望：`code: 200`, `data.token` 为 32 位 hex

### TC-001-02 密码错误
```bash
curl -X POST http://127.0.0.1:8080/api/user/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"wrong"}'
```
- 期望：`code: 400`, `msg: "用户名或密码错误"`

### TC-001-03 用户名为空
```bash
curl -X POST http://127.0.0.1:8080/api/user/login \
  -H "Content-Type: application/json" \
  -d '{"username":"","password":"123456"}'
```
- 期望：`code: 400`

### TC-001-04 缺 password 字段
```bash
curl -X POST http://127.0.0.1:8080/api/user/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin"}'
```
- 期望：`code: 400`

---

## 二、API-002 学生列表（`GET /api/student/list`）

### TC-002-01 管理员正常查询
```bash
curl http://127.0.0.1:8080/api/student/list?page=1&limit=10 \
  -H "Authorization: Bearer $TOKEN"
```
- 期望：`code: 200`, `data.total >= 0`

### TC-002-02 未带 Token
```bash
curl http://127.0.0.1:8080/api/student/list
```
- 期望：`code: 401`

### TC-002-03 Token 错误
```bash
curl http://127.0.0.1:8080/api/student/list \
  -H "Authorization: Bearer wrong_token_xxx"
```
- 期望：`code: 401`

### TC-002-04 学生角色自动过滤
- 前置：以学生账号登录拿 TOKEN_S
- 输入：`curl .../api/student/list?limit=100 -H "Authorization: Bearer $TOKEN_S"`
- 期望：`data.total <= 1`（仅自己）

### TC-002-05 分页超界
```bash
curl "http://127.0.0.1:8080/api/student/list?page=99999&limit=10" \
  -H "Authorization: Bearer $TOKEN"
```
- 期望：`code: 200`, `data.list = []`（不报错）

---

## 三、API-003 新增学生（`POST /api/student/add`）

### TC-003-01 正常新增
```bash
curl -X POST http://127.0.0.1:8080/api/student/add \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"student_no":"202601099","student_name":"测试学生","class_id":1}'
```
- 期望：`code: 200`, `msg: "学生建档成功"`

### TC-003-02 缺 student_no
```bash
curl -X POST http://127.0.0.1:8080/api/student/add \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"student_name":"张三","class_id":1}'
```
- 期望：`code: 400`

### TC-003-03 学号重复
- 前置：上一条用 202601099 已建档
- 输入：再发一次同样请求
- 期望：`code: 400`, `msg: "该学号已录入"`

### TC-003-04 学生角色无权限
- 前置：以学生账号登录
- 输入：携带学生 TOKEN 调用此接口
- 期望：`code: 403`

---

## 四、API-005 成绩列表（`GET /api/score/list`）

### TC-005-01 管理员查所有
```bash
curl "http://127.0.0.1:8080/api/score/list?subject_name=语文&exam_term=2026秋" \
  -H "Authorization: Bearer $TOKEN"
```
- 期望：`code: 200`, `data` 是 list

### TC-005-02 学生自动只看自己
- 前置：以学生 TOKEN 调用
- 期望：`data` 中只包含当前学生

### TC-005-03 无筛选条件
```bash
curl http://127.0.0.1:8080/api/score/list \
  -H "Authorization: Bearer $TOKEN"
```
- 期望：`code: 200`

---

## 五、API-006 录入成绩（`POST /api/score/add`）

### TC-006-01 正常录入
```bash
curl -X POST http://127.0.0.1:8080/api/score/add \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"student_id":1,"subject_name":"语文","score":85.5,"exam_term":"2026秋"}'
```
- 期望：`code: 200`

### TC-006-02 缺字段
```bash
curl -X POST http://127.0.0.1:8080/api/score/add \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"student_id":1,"score":85.5}'
```
- 期望：`code: 400`

### TC-006-03 成绩超范围
```bash
curl -X POST http://127.0.0.1:8080/api/score/add \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"student_id":1,"subject_name":"数学","score":150,"exam_term":"2026秋"}'
```
- 期望：`code: 400`, `msg: "成绩必须在 0 到 100 之间"`

### TC-006-04 重复录入
- 前置：上一条已录过 (student_id=1, 数学, 2026秋)
- 输入：再发一次同样请求
- 期望：`code: 400`, `msg: "该生该学期的科目成绩已经录入"`

---

## 六、API-004 班级列表（`GET /api/class/list`）

### TC-004-01 正常查询
```bash
curl http://127.0.0.1:8080/api/class/list \
  -H "Authorization: Bearer $TOKEN"
```
- 期望：`code: 200`, `data` 是 list

---

## 七、API-007 公告列表（`GET /api/notice/list`）

### TC-007-01 正常查询
```bash
curl http://127.0.0.1:8080/api/notice/list \
  -H "Authorization: Bearer $TOKEN"
```
- 期望：`code: 200`

---

## 八、API-008 发布公告（`POST /api/notice/add`）

### TC-008-01 正常发布
```bash
curl -X POST http://127.0.0.1:8080/api/notice/add \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"title":"测试公告","content":"这是测试内容"}'
```
- 期望：`code: 200`

### TC-008-02 缺 title
```bash
curl -X POST http://127.0.0.1:8080/api/notice/add \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"content":"只有内容"}'
```
- 期望：`code: 400`

---

## 九、覆盖率矩阵

| 接口 | 正常 | 边界 | 异常 | 总数 |
|---|---|---|---|---|
| API-001 | 1 | 0 | 3 | 4 |
| API-002 | 1 | 2 | 2 | 5 |
| API-003 | 1 | 0 | 3 | 4 |
| API-004 | 1 | 0 | 0 | 1 |
| API-005 | 1 | 1 | 0 | 2 |
| API-006 | 1 | 1 | 2 | 4 |
| API-007 | 1 | 0 | 0 | 1 |
| API-008 | 1 | 0 | 1 | 2 |
| **合计** | **8** | **4** | **11** | **23** |

---

## 十、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-21 | 初稿 | AI-Tech-Lead |
