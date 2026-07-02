# 校园二手交易平台 - 测试用例文档

> 生成日期：2026-06-25
> 阶段：③ /sdd
> 上游：SDD.md

> **使用说明**：所有用例采用 Given-When-Then 格式 + 可直接执行的 curl 命令。
> 测试前请确认服务已启动：`cd src && python app.py`

---

## 〇、测试环境

| 项 | 值 |
|---|---|
| 服务地址 | http://127.0.0.1:8080 |
| 管理员账号 | admin / 123456 |
| 测试工具 | curl / Postman |
| 测试顺序 | 先注册登录 → 再商品 → 再订单 → 再管理 |

---

## 一、API-001 用户注册 `POST /api/user/register`

### TC-001-01 正常注册
- **前置**：用户名 13800001111 不存在
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/user/register \
    -H "Content-Type: application/json" \
    -d '{"username":"13800001111","password":"abc123","nickname":"小明"}'
  ```
- **预期**：`code: 200`, `msg: "注册成功"`

### TC-001-02 用户名已存在
- **前置**：13800001111 已注册
- **输入**：同上
- **预期**：`code: 409`, `msg: "用户名已注册"`

### TC-001-03 密码太短
- **输入**：`{"username":"13800002222","password":"12"}`
- **预期**：`code: 400`, `msg: "密码长度不能少于6位"`

### TC-001-04 用户名为空
- **输入**：`{"username":"","password":"abc123"}`
- **预期**：`code: 400`, `msg: "用户名和密码不能为空"`

---

## 二、API-002 用户登录 `POST /api/user/login`

### TC-002-01 正常登录（管理员）
- **前置**：admin 账号存在且密码正确
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/user/login \
    -H "Content-Type: application/json" \
    -d '{"username":"admin","password":"123456"}'
  ```
- **预期**：`code: 200`, `data.token` 为 32 位 hex, `data.user.role_type: 1`

### TC-002-02 密码错误
- **输入**：`{"username":"admin","password":"wrong"}`
- **预期**：`code: 400`, `msg: "用户名或密码错误"`

### TC-002-03 用户名为空
- **输入**：`{"username":"","password":"123456"}`
- **预期**：`code: 400`, `msg: "用户名和密码不能为空"`

### TC-002-04 账户被禁用
- **前置**：手动执行 `UPDATE trade_user SET status=0 WHERE username='13800001111'`
- **输入**：`{"username":"13800001111","password":"abc123"}`
- **预期**：`code: 400`, `msg: "账户已禁用"`

---

## 三、API-003 获取用户信息 `GET /api/user/info`

### TC-003-01 正常获取
- **前置**：已登录获取 TOKEN
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/user/info \
    -H "Authorization: Bearer {{TOKEN}}"
  ```
- **预期**：`code: 200`, `data.id` 存在, `data.nickname` 存在

### TC-003-02 未携带 Token
- **输入**：无 Authorization 头
- **预期**：`code: 401`, `msg: "请先登录"`

### TC-003-03 Token 错误
- **输入**：`Authorization: Bearer invalid_token_xxx`
- **预期**：`code: 401`

---

## 四、API-004 修改个人资料 `PUT /api/user/profile`

### TC-004-01 正常修改昵称
- **前置**：已登录
- **输入**：
  ```bash
  curl -X PUT http://127.0.0.1:8080/api/user/profile \
    -H "Authorization: Bearer {{TOKEN}}" \
    -H "Content-Type: application/json" \
    -d '{"nickname":"新昵称"}'
  ```
- **预期**：`code: 200`, `msg: "修改成功"`

### TC-004-02 未传任何字段
- **输入**：`{}`
- **预期**：`code: 400`, `msg: "至少修改一项"`

### TC-004-03 未登录
- **输入**：无 Authorization 头
- **预期**：`code: 401`

---

## 五、API-005 商品发布 `POST /api/goods`

### TC-005-01 正常发布
- **前置**：已登录
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/goods \
    -H "Authorization: Bearer {{TOKEN}}" \
    -H "Content-Type: application/json" \
    -d '{"title":"iPhone13 9成新","price":2999,"sub_category_id":1,"description":"自用iPhone13，9成新无划痕","original_price":5999,"images":"img1.jpg"}'
  ```
- **预期**：`code: 200`, `data.id` 存在

### TC-005-02 价格为0
- **输入**：`{"title":"测试","price":0,"sub_category_id":1}`
- **预期**：`code: 400`, `msg: "价格必须大于0"`

### TC-005-03 标题为空
- **输入**：`{"title":"","price":100,"sub_category_id":1}`
- **预期**：`code: 400`, `msg: "标题、价格、分类不能为空"`

### TC-005-04 分类不存在
- **输入**：`{"title":"测试","price":100,"sub_category_id":9999}`
- **预期**：`code: 400`, `msg: "分类不存在"`

### TC-005-05 未登录
- **输入**：无 Authorization 头
- **预期**：`code: 401`

---

## 六、API-006 商品列表 `GET /api/goods`

### TC-006-01 默认浏览
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/goods?page=1&limit=10
  ```
- **预期**：`code: 200`, `data.total >= 0`, `data.list` 为数组

### TC-006-02 按一级分类筛选
- **输入**：`?page=1&category_id=1`
- **预期**：`code: 200`, 返回数码分类下的商品

### TC-006-03 按价格升序
- **输入**：`?page=1&sort=price_asc`
- **预期**：`code: 200`, list 中价格递增

### TC-006-04 分页超出范围
- **输入**：`?page=99999`
- **预期**：`code: 200`, `data.list: []`

### TC-006-05 limit 过大
- **输入**：`?limit=999`
- **预期**：`code: 200`, 实际 limit 被限制为 10

---

## 七、API-007 商品搜索 `GET /api/goods/search`

### TC-007-01 关键词搜索
- **输入**：
  ```bash
  curl "http://127.0.0.1:8080/api/goods/search?keyword=iPhone&page=1"
  ```
- **预期**：`code: 200`, 返回标题或描述含 iPhone 的商品

### TC-007-02 分类+关键词组合
- **输入**：`?keyword=数学&category_id=2`
- **预期**：`code: 200`, 教材分类下含"数学"的商品

### TC-007-03 无关键词无分类
- **输入**：`?keyword=&category_id=`
- **预期**：`code: 400`, `msg: "请输入搜索关键词或选择分类"`

---

## 八、API-008 商品详情 `GET /api/goods/:id`

### TC-008-01 正常查看
- **前置**：商品 ID=1 存在
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/goods/1
  ```
- **预期**：`code: 200`, `data.title` 存在, `data.seller_name` 存在

### TC-008-02 商品不存在
- **输入**：`/api/goods/99999`
- **预期**：`code: 404`, `msg: "商品不存在"`

### TC-008-03 浏览量自增
- **前置**：连续两次请求同一商品
- **输入**：两次 `curl /api/goods/1`
- **预期**：第二次 view_count 比第一次大 1

---

## 九、API-009 编辑商品 `PUT /api/goods/:id`

### TC-009-01 正常编辑
- **前置**：商品属于当前用户且在售
- **输入**：
  ```bash
  curl -X PUT http://127.0.0.1:8080/api/goods/1 \
    -H "Authorization: Bearer {{TOKEN_SELLER}}" \
    -H "Content-Type: application/json" \
    -d '{"title":"降价了","price":2500}'
  ```
- **预期**：`code: 200`, `msg: "修改成功"`

### TC-009-02 非本人编辑
- **前置**：商品属于用户A，用用户B的 Token
- **预期**：`code: 403`, `msg: "无权操作"`

### TC-009-03 已下架商品编辑
- **前置**：商品 status=0
- **预期**：`code: 409`, `msg: "商品已下架或已售出，无法编辑"`

---

## 十、API-010 下架商品 `PUT /api/goods/:id/off`

### TC-010-01 正常下架
- **前置**：商品在售且属于当前用户
- **输入**：
  ```bash
  curl -X PUT http://127.0.0.1:8080/api/goods/1/off \
    -H "Authorization: Bearer {{TOKEN_SELLER}}"
  ```
- **预期**：`code: 200`, `msg: "已下架"`

### TC-010-02 已下架再下架
- **前置**：商品 status=0
- **预期**：`code: 409`, `msg: "商品不在在售状态"`

### TC-010-03 非本人下架
- **预期**：`code: 403`

---

## 十一、API-011 我的商品 `GET /api/goods/mine`

### TC-011-01 正常查询
- **前置**：已登录且有商品
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/goods/mine?page=1 \
    -H "Authorization: Bearer {{TOKEN_SELLER}}"
  ```
- **预期**：`code: 200`, `data.list` 全部属于当前用户

### TC-011-02 按状态筛选
- **输入**：`?status=1`
- **预期**：`code: 200`, 只返回在售商品

---

## 十二、API-012 获取分类 `GET /api/category`

### TC-012-01 正常获取
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/category
  ```
- **预期**：`code: 200`, `data` 为数组，每项含 `children` 子数组

---

## 十三、API-013~016 分类管理（管理员）

### TC-013-01 添加一级分类
- **前置**：管理员登录
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/category \
    -H "Authorization: Bearer {{TOKEN_ADMIN}}" \
    -H "Content-Type: application/json" \
    -d '{"name":"文具"}'
  ```
- **预期**：`code: 200`, `msg: "添加成功"`

### TC-013-02 重复名称
- **输入**：`{"name":"数码"}`
- **预期**：`code: 409`, `msg: "分类名已存在"`

### TC-014-01 添加二级分类
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/category/1/sub \
    -H "Authorization: Bearer {{TOKEN_ADMIN}}" \
    -H "Content-Type: application/json" \
    -d '{"name":"平板"}'
  ```
- **预期**：`code: 200`

### TC-014-02 一级分类不存在
- **输入**：`POST /api/category/9999/sub` + `{"name":"test"}`
- **预期**：`code: 404`

### TC-016-01 删除有商品的分类
- **前置**：分类下有商品
- **预期**：`code: 409`, `msg: "该分类下有商品，无法删除"`

### TC-016-02 删除无商品的分类
- **前置**：分类下无商品
- **预期**：`code: 200`

---

## 十四、API-017 下单 `POST /api/order`

### TC-017-01 正常下单
- **前置**：商品在售，买家已登录
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/order \
    -H "Authorization: Bearer {{TOKEN_BUYER}}" \
    -H "Content-Type: application/json" \
    -d '{"goods_id":1}'
  ```
- **预期**：`code: 200`, `data.order_no` 为 18 位字符串

### TC-017-02 购买自己的商品
- **前置**：商品属于当前用户
- **预期**：`code: 409`, `msg: "不能购买自己的商品"`

### TC-017-03 商品已售出
- **前置**：商品 status=2
- **预期**：`code: 409`, `msg: "商品已售出"`

### TC-017-04 商品不存在
- **输入**：`{"goods_id":99999}`
- **预期**：`code: 404`

### TC-017-05 未登录
- **预期**：`code: 401`

---

## 十五、API-018 支付 `PUT /api/order/:id/pay`

### TC-018-01 正常支付
- **前置**：订单 status=0，买家已登录
- **输入**：
  ```bash
  curl -X PUT http://127.0.0.1:8080/api/order/1/pay \
    -H "Authorization: Bearer {{TOKEN_BUYER}}"
  ```
- **预期**：`code: 200`, `msg: "支付成功"`

### TC-018-02 非买家支付
- **前置**：用卖家的 Token
- **预期**：`code: 403`

### TC-018-03 重复支付
- **前置**：订单 status=1
- **预期**：`code: 409`, `msg: "订单状态不允许支付"`

---

## 十六、API-019 发货 `PUT /api/order/:id/ship`

### TC-019-01 正常发货
- **前置**：订单 status=1，卖家已登录
- **输入**：
  ```bash
  curl -X PUT http://127.0.0.1:8080/api/order/1/ship \
    -H "Authorization: Bearer {{TOKEN_SELLER}}" \
    -H "Content-Type: application/json" \
    -d '{"delivery_info":"菜鸟驿站3号柜"}'
  ```
- **预期**：`code: 200`, `msg: "发货成功"`

### TC-019-02 配送信息为空
- **输入**：`{"delivery_info":""}`
- **预期**：`code: 400`, `msg: "配送信息不能为空"`

### TC-019-03 非卖家发货
- **预期**：`code: 403`

### TC-019-04 订单未支付
- **前置**：订单 status=0
- **预期**：`code: 409`, `msg: "订单状态不允许发货"`

---

## 十七、API-020 确认收货 `PUT /api/order/:id/confirm`

### TC-020-01 正常确认
- **前置**：订单 status=2，买家已登录
- **输入**：
  ```bash
  curl -X PUT http://127.0.0.1:8080/api/order/1/confirm \
    -H "Authorization: Bearer {{TOKEN_BUYER}}"
  ```
- **预期**：`code: 200`, `msg: "确认收货成功"`

### TC-020-02 订单未发货
- **前置**：订单 status=1
- **预期**：`code: 409`

### TC-020-03 非买家确认
- **预期**：`code: 403`

---

## 十八、API-021 取消订单 `PUT /api/order/:id/cancel`

### TC-021-01 买家取消待支付订单
- **前置**：订单 status=0
- **输入**：
  ```bash
  curl -X PUT http://127.0.0.1:8080/api/order/1/cancel \
    -H "Authorization: Bearer {{TOKEN_BUYER}}" \
    -H "Content-Type: application/json" \
    -d '{"reason":"不想要了"}'
  ```
- **预期**：`code: 200`, `msg: "取消成功"`, 商品恢复在售

### TC-021-02 已完成订单取消
- **前置**：订单 status=3
- **预期**：`code: 409`

### TC-021-03 无关用户取消
- **前置**：非买家非卖家
- **预期**：`code: 403`

---

## 十九、API-022/023 订单列表

### TC-022-01 买家查看购买列表
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/order/buy?page=1 \
    -H "Authorization: Bearer {{TOKEN_BUYER}}"
  ```
- **预期**：`code: 200`, `data.list` 全部 buyer_id == 当前用户

### TC-023-01 卖家查看销售列表
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/order/sell?page=1 \
    -H "Authorization: Bearer {{TOKEN_SELLER}}"
  ```
- **预期**：`code: 200`, `data.list` 全部 seller_id == 当前用户

### TC-022-02 按状态筛选
- **输入**：`?status=0`
- **预期**：只返回待支付订单

---

## 二十、API-024/025 评论

### TC-024-01 正常评论
- **前置**：已登录
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/comment \
    -H "Authorization: Bearer {{TOKEN}}" \
    -H "Content-Type: application/json" \
    -d '{"goods_id":1,"content":"还在吗？"}'
  ```
- **预期**：`code: 200`, `msg: "评论成功"`

### TC-024-02 回复评论
- **输入**：`{"goods_id":1,"content":"是的还在","reply_to":1}`
- **预期**：`code: 200`

### TC-024-03 内容为空
- **输入**：`{"goods_id":1,"content":""}`
- **预期**：`code: 400`

### TC-024-04 内容超500字
- **输入**：`{"goods_id":1,"content":"x".repeat(501)}`
- **预期**：`code: 400`

### TC-025-01 获取评论列表
- **输入**：
  ```bash
  curl "http://127.0.0.1:8080/api/comment?goods_id=1&page=1"
  ```
- **预期**：`code: 200`, `data.list` 为数组

---

## 二十一、API-026~028 收藏

### TC-026-01 正常收藏
- **前置**：已登录，未收藏过
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/favorite \
    -H "Authorization: Bearer {{TOKEN_BUYER}}" \
    -H "Content-Type: application/json" \
    -d '{"goods_id":1}'
  ```
- **预期**：`code: 200`, `msg: "收藏成功"`

### TC-026-02 重复收藏
- **前置**：已收藏
- **预期**：`code: 409`, `msg: "已收藏"`

### TC-027-01 取消收藏
- **输入**：
  ```bash
  curl -X DELETE http://127.0.0.1:8080/api/favorite/1 \
    -H "Authorization: Bearer {{TOKEN_BUYER}}"
  ```
- **预期**：`code: 200`

### TC-028-01 收藏列表
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/favorite?page=1 \
    -H "Authorization: Bearer {{TOKEN_BUYER}}"
  ```
- **预期**：`code: 200`

---

## 二十二、API-029~031 关注

### TC-029-01 正常关注
- **前置**：已登录，未关注过
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/follow \
    -H "Authorization: Bearer {{TOKEN_BUYER}}" \
    -H "Content-Type: application/json" \
    -d '{"seller_id":2}'
  ```
- **预期**：`code: 200`

### TC-029-02 关注自己
- **输入**：`{"seller_id": 当前用户ID}`
- **预期**：`code: 400`, `msg: "不能关注自己"`

### TC-029-03 重复关注
- **前置**：已关注
- **预期**：`code: 409`

### TC-030-01 取消关注
- **输入**：
  ```bash
  curl -X DELETE http://127.0.0.1:8080/api/follow/2 \
    -H "Authorization: Bearer {{TOKEN_BUYER}}"
  ```
- **预期**：`code: 200`

### TC-031-01 关注列表
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/follow?page=1 \
    -H "Authorization: Bearer {{TOKEN_BUYER}}"
  ```
- **预期**：`code: 200`

---

## 二十三、API-037 用户举报 `POST /api/report`

### TC-037-01 正常举报
- **前置**：已登录
- **输入**：
  ```bash
  curl -X POST http://127.0.0.1:8080/api/report \
    -H "Authorization: Bearer {{TOKEN}}" \
    -H "Content-Type: application/json" \
    -d '{"goods_id":1,"reason":"虚假描述，商品与图片不符"}'
  ```
- **预期**：`code: 200`, `msg: "举报成功"`

### TC-037-02 重复举报
- **前置**：已举报且未处理
- **预期**：`code: 409`, `msg: "您已举报过该商品，请等待处理"`

### TC-037-03 原因为空
- **输入**：`{"goods_id":1,"reason":""}`
- **预期**：`code: 400`

---

## 二十四、API-032~033 管理员-举报处理

### TC-032-01 查看举报列表
- **前置**：管理员登录
- **输入**：
  ```bash
  curl "http://127.0.0.1:8080/api/admin/report?page=1&status=0" \
    -H "Authorization: Bearer {{TOKEN_ADMIN}}"
  ```
- **预期**：`code: 200`, `data.list` 为数组

### TC-033-01 下架违规商品
- **输入**：
  ```bash
  curl -X PUT http://127.0.0.1:8080/api/admin/report/1 \
    -H "Authorization: Bearer {{TOKEN_ADMIN}}" \
    -H "Content-Type: application/json" \
    -d '{"action":"take_down"}'
  ```
- **预期**：`code: 200`, 商品被下架(status=0)

### TC-033-02 驳回举报
- **输入**：`{"action":"reject"}`
- **预期**：`code: 200`, 举报 status=2

### TC-033-03 重复处理
- **前置**：举报已处理
- **预期**：`code: 409`

### TC-033-04 非管理员处理
- **前置**：普通用户 Token
- **预期**：`code: 403`

---

## 二十五、API-034~035 管理员-用户管理

### TC-034-01 查看用户列表
- **输入**：
  ```bash
  curl "http://127.0.0.1:8080/api/admin/user?page=1" \
    -H "Authorization: Bearer {{TOKEN_ADMIN}}"
  ```
- **预期**：`code: 200`, 手机号已脱敏

### TC-035-01 禁用用户
- **输入**：
  ```bash
  curl -X PUT http://127.0.0.1:8080/api/admin/user/2/status \
    -H "Authorization: Bearer {{TOKEN_ADMIN}}" \
    -H "Content-Type: application/json" \
    -d '{"status":0}'
  ```
- **预期**：`code: 200`

### TC-035-02 禁用自己
- **输入**：`{"status":0}` 操作自己的 ID
- **预期**：`code: 400`, `msg: "不能禁用自己"`

### TC-035-03 非管理员操作
- **预期**：`code: 403`

---

## 二十六、API-036 数据统计

### TC-036-01 正常获取
- **输入**：
  ```bash
  curl http://127.0.0.1:8080/api/admin/stats \
    -H "Authorization: Bearer {{TOKEN_ADMIN}}"
  ```
- **预期**：`code: 200`, `data` 含 user_count / goods_count / order_count / total_sales

### TC-036-02 非管理员访问
- **预期**：`code: 403`

---

## 二十七、覆盖率矩阵

| 接口 | 正常用例 | 边界用例 | 异常用例 | 总数 |
|---|---|---|---|---|
| API-001 注册 | 1 | 1 | 2 | 4 |
| API-002 登录 | 1 | 0 | 3 | 4 |
| API-003 用户信息 | 1 | 0 | 2 | 3 |
| API-004 修改资料 | 1 | 1 | 1 | 3 |
| API-005 商品发布 | 1 | 1 | 3 | 5 |
| API-006 商品列表 | 1 | 2 | 0 | 3 |
| API-007 商品搜索 | 1 | 0 | 2 | 3 |
| API-008 商品详情 | 1 | 1 | 0 | 2 |
| API-009 编辑商品 | 1 | 0 | 2 | 3 |
| API-010 下架商品 | 1 | 1 | 1 | 3 |
| API-011 我的商品 | 1 | 1 | 0 | 2 |
| API-012 获取分类 | 1 | 0 | 0 | 1 |
| API-013~016 分类管理 | 3 | 0 | 2 | 5 |
| API-017 下单 | 1 | 0 | 4 | 5 |
| API-018 支付 | 1 | 0 | 2 | 3 |
| API-019 发货 | 1 | 1 | 2 | 4 |
| API-020 确认收货 | 1 | 0 | 2 | 3 |
| API-021 取消订单 | 1 | 0 | 2 | 3 |
| API-022/023 订单列表 | 2 | 1 | 0 | 3 |
| API-024/025 评论 | 2 | 1 | 2 | 5 |
| API-026~028 收藏 | 2 | 0 | 1 | 3 |
| API-029~031 关注 | 2 | 0 | 1 | 3 |
| API-037 举报 | 1 | 0 | 2 | 3 |
| API-032/033 举报处理 | 2 | 0 | 2 | 4 |
| API-034/035 用户管理 | 2 | 0 | 1 | 3 |
| API-036 数据统计 | 1 | 0 | 1 | 2 |
| **合计** | **33** | **11** | **40** | **84** |

---

## 二十八、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-25 | 初稿 | AI-TL |