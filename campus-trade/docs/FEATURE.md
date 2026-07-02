# 校园二手交易平台 - 功能解读文档

> 生成日期：2026-06-26
> 阶段：⑤ /retro
> 阅读对象：新加入项目的开发者、QA、用户

> **如何使用本文档**：按用户故事（US-XXX）顺序阅读，每个故事都包含「PRD 描述 → 代码位置 → 操作步骤 → 验证方法」。

---

## 〇、5 分钟跑起来

### 方式一：源码运行（开发调试）

```bash
# 1. 进入项目目录
cd campus-trade

# 2. 创建虚拟环境并装依赖
python3 -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install Flask flask-cors pymysql

# 3. 启动（SQLite 模式，零配置）
cd src && python3 app.py
# → 自动打开浏览器 http://127.0.0.1:8080/static/index.html

# 4. 用 MySQL 模式（需先启动 MySQL 8.0）
#    修改 src/config.py 中的 DB_PASSWORD
#    DB_ENGINE=mysql python3 app.py
```

### 方式二：打包版运行（分发给别人，无需 Python）

```bash
# macOS
./dist/校园二手交易平台

# Windows
双击 校园二手交易平台.exe
```

启动后访问 `http://127.0.0.1:8080/static/index.html`

### 方式三：PythonAnywhere 云部署

```
https://ouyangrong.pythonanywhere.com/static/index.html
```

详见 [DEPLOY.md](DEPLOY.md)

### 预置账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | `admin` | `admin123` |

普通用户自行注册。

---

## 一、用户故事 US-001/004（游客浏览和搜索商品）

### 1.1 PRD 描述
> 作为游客，我想要浏览和搜索商品，以便了解平台有哪些二手物品。

### 1.2 代码位置
- 前端：[index.html](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/static/index.html) — 商品网格 + 分类筛选 + 搜索栏
- 前端：[detail.html](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/static/detail.html) — 商品详情
- 后端：[goods_api.py](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/src/api/goods_api.py) — `list_goods()` / `search_goods()` / `get_goods()`
- 后端：[category_api.py](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/src/api/category_api.py) — `list_categories()`

### 1.3 操作步骤
1. 浏览器访问 `http://127.0.0.1:8080/static/index.html`
2. 左侧分类栏选择"数码" → 商品网格只显示数码类商品
3. 顶部搜索框输入"iPhone" → 回车 → 显示含 iPhone 的商品
4. 点击商品卡片 → 跳转到商品详情页（查看详情、评论）
5. 排序下拉选择"价格从低到高" → 商品按价格升序排列

### 1.4 curl 验证

```bash
# 商品列表（默认分页）
curl "http://127.0.0.1:8080/api/goods?page=1&limit=10"
# → {"code":200,"data":{"total":4,"list":[...]}}

# 分类筛选
curl "http://127.0.0.1:8080/api/goods?category_id=1"
# → 只返回数码分类下的商品

# 关键词搜索
curl "http://127.0.0.1:8080/api/goods/search?keyword=iPhone"
# → {"code":200,"data":{"total":N,"list":[...]}}

# 商品详情
curl "http://127.0.0.1:8080/api/goods/1"
# → {"code":200,"data":{"id":1,"title":"...","seller_name":"...","view_count":N}}

# 全部分类（含二级分类）
curl "http://127.0.0.1:8080/api/category"
# → {"code":200,"data":[{"id":1,"name":"数码","children":[...]},...]}
```

---

## 二、用户故事 US-002（用户注册/登录）

### 2.1 PRD 描述
> 作为游客，我想要通过账号密码注册，以便成为平台用户参与交易。

### 2.2 代码位置
- 前端：[login.html](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/static/login.html) — 登录/注册双 Tab
- 前端：[app.js](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/static/js/app.js) — `getToken()` / `setToken()` / `logout()` / `updateNav()`
- 后端：[user_api.py](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/src/api/user_api.py) — `register()` / `login()` / `logout()`
- 鉴权：[auth.py](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/src/utils/auth.py) — `generate_token()` / `login_required`

### 2.3 操作步骤
1. 访问 `http://127.0.0.1:8080/static/login.html`
2. 点击"注册"Tab
3. 输入用户名 `testuser`、密码 `123456`、昵称 `测试用户`
4. 点击"注册" → 提示注册成功，自动切换到登录 Tab
5. 输入用户名 `testuser`、密码 `123456`
6. 点击"登录" → 成功后跳转到首页，导航栏显示用户名

### 2.4 curl 验证

```bash
# 注册
curl -X POST http://127.0.0.1:8080/api/user/register \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"123456","nickname":"测试用户"}'
# → {"code":200,"msg":"注册成功","data":{"id":N}}

# 登录
curl -X POST http://127.0.0.1:8080/api/user/login \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"123456"}'
# → {"code":200,"msg":"登录成功","data":{"token":"32位hex","user":{...}}}

# 用 token 获取用户信息
TOKEN="替换为上面的token"
curl http://127.0.0.1:8080/api/user/info \
  -H "Authorization: Bearer $TOKEN"
# → {"code":200,"data":{"id":N,"username":"testuser","phone":"****"}}

# 登出
curl -X POST http://127.0.0.1:8080/api/user/logout \
  -H "Authorization: Bearer $TOKEN"
# → {"code":200,"msg":"已退出登录"}
```

### 2.5 常见错误

| 错误 | 原因 | 解决 |
|---|---|---|
| `code:400 用户名和密码不能为空` | 未填写用户名或密码 | 填写完整表单 |
| `code:400 密码长度不能少于6位` | 密码太短 | 输入 >=6 位密码 |
| `code:409 用户名已注册` | 用户名重复 | 换一个用户名 |
| `code:400 用户名或密码错误` | 密码不匹配 | 检查密码 |
| `code:400 账户已禁用` | 管理员禁用了该账号 | 联系管理员 |
| `code:401 请先登录` | 未携带 Token | 先登录获取 Token |

---

## 三、用户故事 US-003（发布商品）

### 3.1 PRD 描述
> 作为卖家，我想要发布二手商品（含图片、价格、分类、描述），以便出售闲置物品。

### 3.2 代码位置
- 前端：[publish.html](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/static/publish.html) — 发布表单
- 后端：[goods_api.py](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/src/api/goods_api.py) — `publish_goods()`

### 3.3 操作步骤
1. 登录后，点击导航栏"发布商品"
2. 选择一级分类 → 自动加载二级分类
3. 填写标题、价格、描述
4. 可选：填写图片链接（多个用逗号分隔）
5. 点击"发布" → 提示成功后跳转到首页

### 3.4 curl 验证

```bash
TOKEN="你的token"

# 发布商品
curl -X POST http://127.0.0.1:8080/api/goods \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Python编程入门","price":25,"sub_category_id":4,"description":"9成新，只用了一学期"}'
# → {"code":200,"msg":"发布成功","data":{"id":N}}

# 参数校验：价格为零
curl -X POST http://127.0.0.1:8080/api/goods \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"测试","price":0,"sub_category_id":1}'
# → {"code":400,"msg":"价格必须大于0"}
```

---

## 四、用户故事 US-005/006/007（下单购买/支付/收货）

### 4.1 PRD 描述
> 作为买家，我想要下单购买商品并完成线上支付，确认收货后完成整个交易流程。

### 4.2 代码位置
- 前端：[detail.html](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/static/detail.html) — "立即购买"按钮
- 前端：[profile.html](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/static/profile.html) — 买家订单/卖家订单 Tab
- 后端：[order_api.py](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/src/api/order_api.py) — 全部订单接口

### 4.3 订单状态流转

```
下单 → 待支付(0) → 支付 → 待发货(1) → 发货 → 待收货(2) → 确认收货 → 已完成(3)
  ↓                  ↓
取消(4)            取消(4)
```

### 4.4 curl 完整交易流程

```bash
# 假设：买家 TOKEN_BUYER，卖家 TOKEN_SELLER，商品 ID=1

# 1. 买家下单
curl -X POST http://127.0.0.1:8080/api/order \
  -H "Authorization: Bearer $TOKEN_BUYER" \
  -H "Content-Type: application/json" \
  -d '{"goods_id":1}'
# → {"code":200,"msg":"下单成功","data":{"order_no":"20260625xxxx1234"}}

# 2. 买家支付（假设订单 ID=1）
curl -X PUT http://127.0.0.1:8080/api/order/1/pay \
  -H "Authorization: Bearer $TOKEN_BUYER"
# → {"code":200,"msg":"支付成功"}

# 3. 卖家发货
curl -X PUT http://127.0.0.1:8080/api/order/1/ship \
  -H "Authorization: Bearer $TOKEN_SELLER" \
  -H "Content-Type: application/json" \
  -d '{"delivery_info":"菜鸟驿站3号柜"}'
# → {"code":200,"msg":"发货成功"}

# 4. 买家确认收货
curl -X PUT http://127.0.0.1:8080/api/order/1/confirm \
  -H "Authorization: Bearer $TOKEN_BUYER"
# → {"code":200,"msg":"确认收货成功"}

# 取消订单（仅在待支付/待发货状态可取消）
curl -X PUT http://127.0.0.1:8080/api/order/1/cancel \
  -H "Authorization: Bearer $TOKEN_BUYER" \
  -H "Content-Type: application/json" \
  -d '{"reason":"不想要了"}'
# → {"code":200,"msg":"取消成功"}

# 查看买家订单列表
curl "http://127.0.0.1:8080/api/order/buy?page=1&status=0" \
  -H "Authorization: Bearer $TOKEN_BUYER"

# 查看卖家订单列表
curl "http://127.0.0.1:8080/api/order/sell?page=1" \
  -H "Authorization: Bearer $TOKEN_SELLER"
```

### 4.5 常见错误

| 错误 | 原因 |
|---|---|
| `不能购买自己的商品` | 下单的是自己发布的商品 |
| `商品已售出` | 商品已被别人下单 |
| `订单状态不允许支付` | 订单已支付或已取消 |
| `订单状态不允许发货` | 订单未支付 |
| `订单状态不允许确认收货` | 订单未发货 |
| `无权操作` | 当前用户不是订单的买家/卖家 |

---

## 五、用户故事 US-008（留言/评论）

### 5.1 代码位置
- 前端：[detail.html](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/static/detail.html) — 评论区
- 后端：[comment_api.py](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/src/api/comment_api.py) — `add_comment()` / `list_comments()`

### 5.2 curl 验证

```bash
TOKEN="你的token"

# 发表评论
curl -X POST http://127.0.0.1:8080/api/comment \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"goods_id":1,"content":"还在吗？"}'
# → {"code":200,"msg":"评论成功"}

# 回复评论（reply_to=评论ID）
curl -X POST http://127.0.0.1:8080/api/comment \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"goods_id":1,"content":"在的","reply_to":1}'

# 获取评论列表
curl "http://127.0.0.1:8080/api/comment?goods_id=1&page=1"
# → {"code":200,"data":{"total":N,"list":[...]}}
```

---

## 六、用户故事 US-009（举报商品）

### 6.1 代码位置
- 前端：[detail.html](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/static/detail.html) — "举报"按钮
- 后端：[report_api.py](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/src/api/report_api.py) — `create_report()`

### 6.2 curl 验证

```bash
TOKEN="你的token"

curl -X POST http://127.0.0.1:8080/api/report \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"goods_id":1,"reason":"虚假描述，商品与图片不符"}'
# → {"code":200,"msg":"举报成功"}

# 重复举报
# → {"code":409,"msg":"您已举报过该商品，请等待处理"}
```

---

## 七、用户故事 US-010/014/015（管理员后台）

### 7.1 代码位置
- 前端：[admin.html](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/static/admin.html) — 管理后台（4个Tab）
- 后端：[admin_api.py](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/src/api/admin_api.py) — 全部管理接口
- 后端：[category_api.py](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/src/api/category_api.py) — 分类增删改

### 7.2 curl 验证

```bash
# 管理员登录
ADMIN_TOKEN=$(curl -s -X POST http://127.0.0.1:8080/api/user/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['data']['token'])")

# 数据统计
curl http://127.0.0.1:8080/api/admin/stats \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# → {"code":200,"data":{"user_count":N,"goods_count":N,"order_count":N,"total_sales":N}}

# 举报列表
curl "http://127.0.0.1:8080/api/admin/report?page=1&status=0" \
  -H "Authorization: Bearer $ADMIN_TOKEN"

# 处理举报（下架）
curl -X PUT http://127.0.0.1:8080/api/admin/report/1 \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"action":"take_down"}'
# → {"code":200,"msg":"处理成功"}

# 处理举报（驳回）
curl -X PUT http://127.0.0.1:8080/api/admin/report/1 \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"action":"reject"}'

# 用户列表
curl "http://127.0.0.1:8080/api/admin/user?page=1" \
  -H "Authorization: Bearer $ADMIN_TOKEN"

# 禁用用户
curl -X PUT http://127.0.0.1:8080/api/admin/user/2/status \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status":0}'

# 添加一级分类
curl -X POST http://127.0.0.1:8080/api/category \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"文具"}'

# 添加二级分类
curl -X POST http://127.0.0.1:8080/api/category/1/sub \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"平板"}'

# 删除分类
curl -X DELETE http://127.0.0.1:8080/api/category/6 \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

---

## 八、用户故事 US-011/012（收藏/关注）

### 8.1 代码位置
- 前端：[detail.html](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/static/detail.html) — "收藏"按钮
- 前端：[profile.html](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/static/profile.html) — 收藏/关注 Tab
- 后端：[favorite_api.py](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/src/api/favorite_api.py) — 全部收藏/关注接口

### 8.2 curl 验证

```bash
TOKEN="你的token"

# 收藏商品
curl -X POST http://127.0.0.1:8080/api/favorite \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"goods_id":1}'
# → {"code":200,"msg":"收藏成功"}

# 取消收藏
curl -X DELETE http://127.0.0.1:8080/api/favorite/1 \
  -H "Authorization: Bearer $TOKEN"

# 收藏列表
curl "http://127.0.0.1:8080/api/favorite?page=1" \
  -H "Authorization: Bearer $TOKEN"

# 关注卖家
curl -X POST http://127.0.0.1:8080/api/follow \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"seller_id":2}'
# → {"code":200,"msg":"关注成功"}

# 取消关注
curl -X DELETE http://127.0.0.1:8080/api/follow/2 \
  -H "Authorization: Bearer $TOKEN"

# 关注列表
curl "http://127.0.0.1:8080/api/follow?page=1" \
  -H "Authorization: Bearer $TOKEN"
```

---

## 九、核心工具函数解读

### 9.1 `Database` 双引擎 —— 统一数据访问
- **文件**：[db.py](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/src/db.py)
- **作用**：根据 `Config.DB_ENGINE` 自动路由到 SQLite 或 MySQL，上层 API 代码无需关心底层数据库
- **关键方法**：
  - `execute_query(sql, args)` → `list[dict]`（SELECT 多行）
  - `execute_query_one(sql, args)` → `dict|None`（SELECT 单行）
  - `execute_update(sql, args)` → `(rowcount, lastrowid)`（INSERT/UPDATE/DELETE）
  - `execute_transaction(sql_list)` → `bool`（事务）
- **SQLite 适配**：`_translate_sql_for_sqlite()` 将 MySQL 的 `%s` 占位符自动转为 `?`，业务代码零改动

### 9.2 `@login_required` —— Token 鉴权装饰器
- **文件**：[auth.py](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/src/utils/auth.py)
- **作用**：拦截未登录请求，从 `Authorization: Bearer xxx` 中提取 Token，验证并注入 `request.current_user`
- **副作用**：`request.current_user` 包含 `{"id":1,"username":"admin","role_type":1,...}`
- **使用示例**：
```python
@user_api.route("/info", methods=["GET"])
@login_required
def user_info():
    user_id = request.current_user["id"]  # 装饰器已注入
    ...
```

### 9.3 `@roles_required` —— 角色权限装饰器
- **文件**：[auth.py](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/src/utils/auth.py)
- **作用**：在 `@login_required` 基础上进一步校验角色类型
- **使用示例**：
```python
@admin_api.route("/stats", methods=["GET"])
@login_required
@roles_required([1])  # 只有管理员能访问
def get_stats():
    ...
```

### 9.4 `paginate()` —— 通用分页函数
- **文件**：[response.py](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/src/utils/response.py)
- **作用**：统一处理分页参数（page/limit）、防御非法值、自动 count + list 双查询
- **使用示例**：
```python
base_sql = "SELECT * FROM trade_goods WHERE status=1"
result = paginate(request, base_sql, args=None, default_limit=10)
# → {"total": 50, "list": [...]}
```

### 9.5 `ok() / bad_request()` —— 统一响应
- **文件**：[response.py](file:///Users/topsee/Desktop/AI-SDD-Workflow-Pack/campus-trade/src/utils/response.py)
- **作用**：标准化 JSON 返回格式 `{"code":N,"msg":"...","data":...}`
- **使用示例**：
```python
return ok("登录成功", {"token": token, "user": user})       # code=200
return bad_request("用户名和密码不能为空")                    # code=400
return unauthorized("请先登录")                              # code=401
return forbidden("权限不足")                                 # code=403
return not_found("商品不存在")                               # code=404
return conflict("用户名已注册")                              # code=409
```

---

## 十、API 完整清单（含 curl）

| 编号 | 方法 | 路径 | 鉴权 | 说明 |
|------|------|------|------|------|
| API-001 | POST | `/api/user/register` | 否 | 用户注册 |
| API-002 | POST | `/api/user/login` | 否 | 用户登录 |
| API-003 | POST | `/api/user/logout` | 是 | 用户登出 |
| API-004 | GET | `/api/user/info` | 是 | 获取当前用户信息 |
| API-005 | PUT | `/api/user/profile` | 是 | 修改个人资料 |
| API-006 | POST | `/api/goods` | 是 | 发布商品 |
| API-007 | GET | `/api/goods` | 否 | 商品列表（分页+排序+筛选） |
| API-008 | GET | `/api/goods/search` | 否 | 商品搜索 |
| API-009 | GET | `/api/goods/:id` | 否 | 商品详情 |
| API-010 | PUT | `/api/goods/:id` | 是 | 编辑商品 |
| API-011 | PUT | `/api/goods/:id/off` | 是 | 下架商品 |
| API-012 | GET | `/api/goods/mine` | 是 | 我的商品 |
| API-013 | GET | `/api/category` | 否 | 获取全部分类 |
| API-014 | POST | `/api/category` | 是(管理员) | 添加一级分类 |
| API-015 | POST | `/api/category/:id/sub` | 是(管理员) | 添加二级分类 |
| API-016 | PUT | `/api/category/:id` | 是(管理员) | 修改分类 |
| API-017 | DELETE | `/api/category/:id` | 是(管理员) | 删除分类 |
| API-018 | POST | `/api/order` | 是 | 下单 |
| API-019 | PUT | `/api/order/:id/pay` | 是 | 支付 |
| API-020 | PUT | `/api/order/:id/ship` | 是 | 发货 |
| API-021 | PUT | `/api/order/:id/confirm` | 是 | 确认收货 |
| API-022 | PUT | `/api/order/:id/cancel` | 是 | 取消订单 |
| API-023 | GET | `/api/order/buy` | 是 | 买家订单列表 |
| API-024 | GET | `/api/order/sell` | 是 | 卖家订单列表 |
| API-025 | POST | `/api/comment` | 是 | 发表评论 |
| API-026 | GET | `/api/comment` | 否 | 评论列表 |
| API-027 | POST | `/api/favorite` | 是 | 收藏商品 |
| API-028 | DELETE | `/api/favorite/:goods_id` | 是 | 取消收藏 |
| API-029 | GET | `/api/favorite` | 是 | 收藏列表 |
| API-030 | POST | `/api/follow` | 是 | 关注卖家 |
| API-031 | DELETE | `/api/follow/:seller_id` | 是 | 取消关注 |
| API-032 | GET | `/api/follow` | 是 | 关注列表 |
| API-033 | POST | `/api/report` | 是 | 举报商品 |
| API-034 | GET | `/api/admin/report` | 是(管理员) | 举报列表 |
| API-035 | PUT | `/api/admin/report/:id` | 是(管理员) | 处理举报 |
| API-036 | GET | `/api/admin/user` | 是(管理员) | 用户列表 |
| API-037 | PUT | `/api/admin/user/:id/status` | 是(管理员) | 禁用/启用用户 |
| API-038 | GET | `/api/admin/stats` | 是(管理员) | 数据统计 |

---

## 十一、数据库表结构速查

```sql
-- 9 张核心表
trade_user          -- 用户（id, username, password, nickname, role_type, status）
trade_category      -- 一级分类（id, name, sort_order）
trade_sub_category  -- 二级分类（id, category_id, name, sort_order）
trade_goods         -- 商品（id, seller_id, title, price, sub_category_id, status, view_count）
trade_order         -- 订单（id, order_no, goods_id, buyer_id, seller_id, status 0-4）
trade_comment       -- 评论（id, goods_id, user_id, content, reply_to）
trade_favorite      -- 收藏（id, user_id, goods_id, UNIQUE）
trade_follow        -- 关注（id, follower_id, following_id, UNIQUE）
trade_report        -- 举报（id, goods_id, reporter_id, reason, status 0-2）
```

---

## 十二、版本历史

| 版本 | 日期 | 变更 | 作者 |
|------|------|------|------|
| v1.0 | 2026-06-25 | 初稿（impl 阶段） | AI |
| v1.1 | 2026-06-26 | 更新：补充前端页面、双引擎、打包部署、完整 curl 示例 | AI |