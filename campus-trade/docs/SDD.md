# 校园二手交易平台 - 详细设计文档（SDD）

> 生成日期：2026-06-25
> 阶段：③ /sdd
> 上游：PRD.md + ARCH.md
> 下游：impl（代码实现）

---

## 〇、模块清单总览

| 模块 ID | 名称 | 文件路径 | 行数预估 |
|---|---|---|---|
| M-001 | 配置中心 | `src/config.py` | ~40 |
| M-002 | 数据持久层 | `src/db.py` | ~80 |
| M-003 | 应用工厂 | `src/app.py` | ~60 |
| M-004 | 鉴权装饰器 | `src/utils/auth.py` | ~60 |
| M-005 | 统一响应 | `src/utils/response.py` | ~30 |
| M-006 | 用户模块 | `src/api/user_api.py` | ~120 |
| M-007 | 商品模块 | `src/api/goods_api.py` | ~200 |
| M-008 | 分类模块 | `src/api/category_api.py` | ~120 |
| M-009 | 订单模块 | `src/api/order_api.py` | ~200 |
| M-010 | 评论模块 | `src/api/comment_api.py` | ~80 |
| M-011 | 收藏关注模块 | `src/api/favorite_api.py` | ~120 |
| M-012 | 管理模块 | `src/api/admin_api.py` | ~150 |
| M-013 | 数据库初始化 | `init_db.sql` | ~120 |

---

## 一、模块 M-001 配置中心

### 1.1 类设计

```
class Config:
    DB_HOST = "127.0.0.1"
    DB_PORT = 3306
    DB_USER = "root"
    DB_PASSWORD = "你的密码"       ← 学生必须修改
    DB_NAME = "campus_trade"
    PASSWORD_SALT = "campus_trade_2026_salt_key_32chars!!"
    SECRET_KEY = "campus_trade_2026_secret_32chars!"
    PORT = 8080
```

### 1.2 边界条件
- `DB_PASSWORD` 为空时启动报错「请先在 config.py 中设置数据库密码」
- `PASSWORD_SALT` 必须 ≥16 字符
- `PORT` 范围 1024-65535，默认 8080

---

## 二、模块 M-002 数据持久层

### 2.1 接口签名

```
class Database:
    @staticmethod
    get_connection() -> Connection
        获取 MySQL 连接，设置 charset=utf8mb4

    @staticmethod
    execute_query(sql: str, args: tuple=None) -> list[dict]
        执行 SELECT，返回字典列表

    @staticmethod
    execute_query_one(sql: str, args: tuple=None) -> dict | None
        执行 SELECT，返回单条字典或 None

    @staticmethod
    execute_update(sql: str, args: tuple=None) -> (int, int)
        执行 INSERT/UPDATE/DELETE，返回 (影响行数, last_insert_id)

    @staticmethod
    execute_transaction(sql_list: list[tuple]) -> bool
        执行事务，sql_list 中每项为 (sql, args)，全部成功 commit，任一失败 rollback
```

### 2.2 算法伪代码（execute_query）

```
输入：sql 字符串、args 元组
1. conn = get_connection()
2. cursor = conn.cursor(pymysql.cursors.DictCursor)
3. try:
4.     cursor.execute(sql, args)        ← 参数化查询防注入
5.     result = cursor.fetchall()
6.     return result
7. except pymysql.MySQLError as e:
8.     打印日志 "SQL执行错误: " + str(e)
9.     return []                         ← 失败返回空列表
10. finally:
11.    cursor.close()
12.    conn.close()
```

### 2.3 算法伪代码（execute_transaction）

```
输入：sql_list = [(sql1, args1), (sql2, args2), ...]
1. conn = get_connection()
2. try:
3.     conn.begin()
4.     cursor = conn.cursor()
5.     for sql, args in sql_list:
6.         cursor.execute(sql, args)
7.     conn.commit()
8.     return True
9. except Exception as e:
10.    conn.rollback()
11.    打印日志 "事务失败: " + str(e)
12.    return False
13. finally:
14.    cursor.close()
15.    conn.close()
```

### 2.4 边界条件清单
- sql 为空字符串 → 抛 ValueError("SQL语句不能为空")
- 连接超时（10s）→ 抛 OperationalError
- SQL 语法错 → 抛 ProgrammingError，返回空列表
- args 数量与 `%s` 占位符不一致 → 抛 ProgrammingError

---

## 三、模块 M-003 应用工厂

### 3.1 算法伪代码（create_app）

```
1. app = Flask(__name__)
2. app.config.from_object(Config)
3. CORS(app)                              ← 跨域
4. 注册 7 个 Blueprint:
   app.register_blueprint(user_bp,   url_prefix="/api/user")
   app.register_blueprint(goods_bp,  url_prefix="/api/goods")
   app.register_blueprint(category_bp, url_prefix="/api/category")
   app.register_blueprint(order_bp,  url_prefix="/api/order")
   app.register_blueprint(comment_bp, url_prefix="/api/comment")
   app.register_blueprint(favorite_bp, url_prefix="/api")
   app.register_blueprint(admin_bp,  url_prefix="/api/admin")
5. 添加心跳路由:
   @app.route("/")
   def index(): return ok("校园二手交易平台运行中")
6. return app
```

### 3.2 启动入口

```
if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=Config.PORT, debug=True)
```

---

## 四、模块 M-004 鉴权装饰器

### 4.1 全局 Token 存储

```
TOKEN_STORE = {}    ← key=token字符串, value={"id":1, "username":"xxx", "role_type":2, ...}
```

### 4.2 @login_required 算法伪代码

```
装饰函数 f：
1. token = request.headers.get("Authorization", "")
2. if token 以 "Bearer " 开头:
3.     token = token[7:]                  ← 去掉前缀
4. if token 为空 or token 不在 TOKEN_STORE:
5.     return json响应 (code=401, msg="请先登录")
6. request.current_user = TOKEN_STORE[token]
7. 执行 f(*args, **kwargs)
```

### 4.3 @roles_required 算法伪代码

```
参数 allowed_roles = [1] 或 [1,2]
装饰函数 f：
1. if request 没有 current_user 属性:
2.     return json响应 (code=401, msg="未登录")
3. role = request.current_user["role_type"]
4. if role not in allowed_roles:
5.     return json响应 (code=403, msg="权限不足")
6. 执行 f(*args, **kwargs)
```

### 4.4 装饰器叠加顺序

```
@login_required                ← 外层：先校验登录
@roles_required([1])           ← 内层：再校验角色
def admin_func():
    ...
```

### 4.5 generate_token 算法伪代码

```
输入：user_dict（含 id, username, role_type, status）
1. token = uuid.uuid4().hex       ← 32位随机hex
2. TOKEN_STORE[token] = user_dict
3. return token
```

### 4.6 边界条件
- Authorization 头为空 → 401
- Token 不在 TOKEN_STORE → 401（过期/伪造）
- Token 格式不对（非 Bearer 开头也兼容，直接用原始值查）
- 用户被禁用后 Token 仍有效 → 登录时校验 status，已登录不实时校验（简化）

---

## 五、模块 M-005 统一响应

### 5.1 接口签名

```
ok(msg="操作成功", data=None)       → {"code":200, "msg":msg, "data":data}
bad_request(msg="参数错误")          → {"code":400, "msg":msg}
unauthorized(msg="请先登录")         → {"code":401, "msg":msg}
forbidden(msg="权限不足")            → {"code":403, "msg":msg}
not_found(msg="资源不存在")          → {"code":404, "msg":msg}
conflict(msg="业务冲突")             → {"code":409, "msg":msg}
server_error(msg="服务器错误")       → {"code":500, "msg":msg}
```

### 5.2 实现要点
- 所有函数返回 `jsonify(字典)` + HTTP 200（教学简化，业务状态走 code 字段）

---

## 六、模块 M-006 用户模块

### 6.1 API-001 用户注册 `POST /api/user/register`

**算法伪代码**：
```
1. data = request.json or {}
2. username = data.get("username", "").strip()
3. password = data.get("password", "").strip()
4. nickname = data.get("nickname", "").strip()
5. if username 为空 or password 为空:
6.     return bad_request("用户名和密码不能为空")
7. if len(password) < 6:
8.     return bad_request("密码长度不能少于6位")
9. if username 已存在（查 trade_user）:
10.    return conflict("用户名已注册")
11. pwd_hash = SHA256(password + Config.PASSWORD_SALT)
12. sql = INSERT INTO trade_user (username, password, nickname) VALUES (%s, %s, %s)
13. Database.execute_update(sql, (username, pwd_hash, nickname or "用户" + 随机4位))
14. return ok("注册成功")
```

### 6.2 API-002 用户登录 `POST /api/user/login`

**算法伪代码**：
```
1. data = request.json or {}
2. username = data.get("username", "").strip()
3. password = data.get("password", "").strip()
4. if username 为空 or password 为空:
5.     return bad_request("用户名和密码不能为空")
6. pwd_hash = SHA256(password + Config.PASSWORD_SALT)
7. sql = SELECT id, username, nickname, role_type, status FROM trade_user WHERE username=%s AND password=%s
8. user = Database.execute_query_one(sql, (username, pwd_hash))
9. if user 为 None:
10.    return bad_request("用户名或密码错误")
11. if user["status"] == 0:
12.    return bad_request("账户已禁用")
13. token = generate_token(user)
14. return ok("登录成功", {"token": token, "user": user})
```

### 6.3 API-003 获取当前用户信息 `GET /api/user/info`

**算法伪代码**：
```
1. @login_required
2. user_id = request.current_user["id"]
3. sql = SELECT id, username, nickname, avatar, phone, role_type, create_time FROM trade_user WHERE id=%s
4. user = Database.execute_query_one(sql, (user_id,))
5. if user 为 None:
6.     return not_found("用户不存在")
7. user["phone"] = 脱敏(user["phone"])     ← 138****1111
8. return ok(data=user)
```

### 6.4 API-004 修改个人资料 `PUT /api/user/profile`

**算法伪代码**：
```
1. @login_required
2. data = request.json or {}
3. user_id = request.current_user["id"]
4. nickname = data.get("nickname", "").strip()
5. phone = data.get("phone", "").strip()
6. if nickname 为空 and phone 为空:
7.     return bad_request("至少修改一项")
8. updates = []
9. args = []
10. if nickname 不为空: updates.append("nickname=%s"), args.append(nickname)
11. if phone 不为空: updates.append("phone=%s"), args.append(phone)
12. args.append(user_id)
13. sql = UPDATE trade_user SET + 逗号拼接(updates) + WHERE id=%s
14. Database.execute_update(sql, tuple(args))
15. return ok("修改成功")
```

---

## 七、模块 M-007 商品模块

### 7.1 API-005 商品发布 `POST /api/goods`

**算法伪代码**：
```
1. @login_required
2. data = request.json or {}
3. title = data.get("title", "").strip()
4. price = data.get("price")
5. sub_category_id = data.get("sub_category_id")
6. description = data.get("description", "").strip()
7. original_price = data.get("original_price", 0)
8. images = data.get("images", "")
9. if title 为空 or price 为空 or sub_category_id 为空:
10.    return bad_request("标题、价格、分类不能为空")
11. if price <= 0:
12.    return bad_request("价格必须大于0")
13. if original_price < 0:
14.    return bad_request("原价不能为负数")
15. 验证 sub_category_id 是否存在（查 trade_sub_category）
16. if 不存在: return bad_request("分类不存在")
17. if images 中图片数 > 5:
18.    return bad_request("图片最多5张")
19. seller_id = request.current_user["id"]
20. sql = INSERT INTO trade_goods (seller_id, title, description, price, original_price, sub_category_id, images, status)
       VALUES (%s, %s, %s, %s, %s, %s, %s, 1)
21. _, goods_id = Database.execute_update(sql, (...))
22. return ok("发布成功", {"id": goods_id})
```

### 7.2 API-006 商品列表浏览 `GET /api/goods`

**算法伪代码**：
```
1. page = int(request.args.get("page", 1))
2. limit = int(request.args.get("limit", 10))
3. category_id = request.args.get("category_id")       ← 一级分类筛选
4. sort = request.args.get("sort", "time_desc")         ← 排序方式
5. if page < 1: page = 1
6. if limit < 1 or limit > 50: limit = 10
7. offset = (page - 1) * limit
8. 构建查询条件:
   - 基础: WHERE g.status = 1（只显示在售）
   - if category_id 不为空:
       AND g.sub_category_id IN (SELECT id FROM trade_sub_category WHERE category_id=%s)
9. 构建排序:
   - sort="price_asc"  → ORDER BY g.price ASC
   - sort="price_desc" → ORDER BY g.price DESC
   - sort="time_desc"  → ORDER BY g.create_time DESC（默认）
10. sql_count = SELECT COUNT(*) FROM trade_goods g + 条件
11. total = Database.execute_query_one(sql_count)[count]
12. sql_list = SELECT g.*, u.nickname as seller_name FROM trade_goods g
              LEFT JOIN trade_user u ON g.seller_id=u.id + 条件 + 排序 + LIMIT %s OFFSET %s
13. list = Database.execute_query(sql_list, args)
14. return ok(data={"total": total, "list": list})
```

### 7.3 API-007 商品搜索 `GET /api/goods/search`

**算法伪代码**：
```
1. keyword = request.args.get("keyword", "").strip()
2. category_id = request.args.get("category_id")
3. page = int(request.args.get("page", 1))
4. limit = int(request.args.get("limit", 10))
5. if keyword 为空 and category_id 为空:
6.     return bad_request("请输入搜索关键词或选择分类")
7. 构建查询条件:
   - 基础: WHERE g.status = 1
   - if keyword 不为空: AND (g.title LIKE %s OR g.description LIKE %s)
   - if category_id 不为空: AND g.sub_category_id IN (子查询)
8. 后续同 API-006 的分页逻辑
```

### 7.4 API-008 商品详情 `GET /api/goods/:id`

**算法伪代码**：
```
1. goods_id = request.view_args["id"]（或从路径提取）
2. sql = SELECT g.*, u.nickname as seller_name, u.id as seller_id
        FROM trade_goods g LEFT JOIN trade_user u ON g.seller_id=u.id
        WHERE g.id=%s
3. goods = Database.execute_query_one(sql, (goods_id,))
4. if goods 为 None:
5.     return not_found("商品不存在")
6. 更新浏览量: UPDATE trade_goods SET view_count=view_count+1 WHERE id=%s
7. goods["view_count"] += 1
8. return ok(data=goods)
```

### 7.5 API-009 编辑商品 `PUT /api/goods/:id`

**算法伪代码**：
```
1. @login_required
2. goods_id = 路径参数
3. 验证商品存在且 seller_id == current_user["id"]（越权校验）
4. if 不存在或不属于当前用户: return forbidden("无权操作")
5. if 商品 status != 1: return conflict("商品已下架或已售出，无法编辑")
6. data = request.json
7. 动态构建 UPDATE 语句（同 profile 修改逻辑）
8. Database.execute_update(sql, args)
9. return ok("修改成功")
```

### 7.6 API-010 下架商品 `PUT /api/goods/:id/off`

**算法伪代码**：
```
1. @login_required
2. goods_id = 路径参数
3. 验证商品存在且属于当前用户
4. if 商品 status != 1: return conflict("商品不在在售状态")
5. UPDATE trade_goods SET status=0 WHERE id=%s
6. return ok("已下架")
```

### 7.7 API-011 我的商品 `GET /api/goods/mine`

**算法伪代码**：
```
1. @login_required
2. seller_id = request.current_user["id"]
3. status = request.args.get("status")    ← 可选筛选
4. 构建查询: WHERE seller_id=%s + 可选 AND status=%s
5. 分页查询（同 API-006）
6. return ok(data={"total": total, "list": list})
```

---

## 八、模块 M-008 分类模块

### 8.1 API-012 获取全部分类 `GET /api/category`

**算法伪代码**：
```
1. sql_cat = SELECT * FROM trade_category ORDER BY sort_order
2. categories = Database.execute_query(sql_cat)
3. for cat in categories:
4.     sql_sub = SELECT * FROM trade_sub_category WHERE category_id=%s ORDER BY sort_order
5.     cat["children"] = Database.execute_query(sql_sub, (cat["id"],))
6. return ok(data=categories)
```

### 8.2 API-013 添加一级分类 `POST /api/category`

**算法伪代码**：
```
1. @login_required + @roles_required([1])
2. name = request.json.get("name", "").strip()
3. if name 为空: return bad_request("分类名不能为空")
4. if name 已存在: return conflict("分类名已存在")
5. INSERT INTO trade_category (name) VALUES (%s)
6. return ok("添加成功")
```

### 8.3 API-014 添加二级分类 `POST /api/category/:id/sub`

**算法伪代码**：
```
1. @login_required + @roles_required([1])
2. category_id = 路径参数
3. name = request.json.get("name", "").strip()
4. 验证一级分类存在
5. if 不存在: return not_found("一级分类不存在")
6. INSERT INTO trade_sub_category (category_id, name) VALUES (%s, %s)
7. return ok("添加成功")
```

### 8.4 API-015 修改分类 `PUT /api/category/:id`

**算法伪代码**：
```
1. @login_required + @roles_required([1])
2. cat_id = 路径参数
3. name = request.json.get("name", "").strip()
4. 先查 trade_category，查不到再查 trade_sub_category
5. UPDATE 对应表 SET name=%s WHERE id=%s
6. return ok("修改成功")
```

### 8.5 API-016 删除分类 `DELETE /api/category/:id`

**算法伪代码**：
```
1. @login_required + @roles_required([1])
2. cat_id = 路径参数
3. 先查 trade_category
4. if 是一级分类:
5.     检查是否有商品使用该分类下的二级分类
6.     if 有商品: return conflict("该分类下有商品，无法删除")
7.     DELETE FROM trade_category WHERE id=%s（CASCADE 会删二级分类）
8. else 查 trade_sub_category:
9.     检查是否有商品使用该二级分类
10.    if 有商品: return conflict("该分类下有商品，无法删除")
11.    DELETE FROM trade_sub_category WHERE id=%s
12. return ok("删除成功")
```

---

## 九、模块 M-009 订单模块

### 9.1 API-017 下单 `POST /api/order`

**算法伪代码**：
```
1. @login_required
2. goods_id = request.json.get("goods_id")
3. if goods_id 为空: return bad_request("商品ID不能为空")
4. 查询商品: SELECT * FROM trade_goods WHERE id=%s AND status=1
5. if 商品不存在: return not_found("商品不存在或已下架")
6. if 商品已售出(status=2): return conflict("商品已售出")
7. if 商品是自己的(seller_id==current_user["id"]): return conflict("不能购买自己的商品")
8. 生成订单号: order_no = 时间戳(14位) + 随机4位数字
9. 使用事务执行:
   a. INSERT INTO trade_order (order_no, goods_id, buyer_id, seller_id, goods_title, goods_price, status)
      VALUES (%s, %s, %s, %s, %s, %s, 0)
   b. UPDATE trade_goods SET status=2 WHERE id=%s AND status=1  ← 标记已售出
10. if 事务成功: return ok("下单成功", {"order_no": order_no})
11. else: return conflict("下单失败，商品可能已被他人购买")
```

### 9.2 API-018 支付 `PUT /api/order/:id/pay`

**算法伪代码**：
```
1. @login_required
2. order_id = 路径参数
3. 查询订单: SELECT * FROM trade_order WHERE id=%s
4. if 订单不存在: return not_found("订单不存在")
5. if 订单 buyer_id != current_user["id"]: return forbidden("无权操作")
6. if 订单 status != 0: return conflict("订单状态不允许支付")
7. UPDATE trade_order SET status=1, pay_time=NOW() WHERE id=%s
8. return ok("支付成功")
```

### 9.3 API-019 发货 `PUT /api/order/:id/ship`

**算法伪代码**：
```
1. @login_required
2. order_id = 路径参数
3. delivery_info = request.json.get("delivery_info", "").strip()
4. if delivery_info 为空: return bad_request("配送信息不能为空")
5. 查询订单，校验 seller_id == current_user["id"]
6. if 订单 status != 1: return conflict("订单状态不允许发货")
7. UPDATE trade_order SET status=2, delivery_info=%s, ship_time=NOW() WHERE id=%s
8. return ok("发货成功")
```

### 9.4 API-020 确认收货 `PUT /api/order/:id/confirm`

**算法伪代码**：
```
1. @login_required
2. order_id = 路径参数
3. 查询订单，校验 buyer_id == current_user["id"]
4. if 订单 status != 2: return conflict("订单状态不允许确认收货")
5. UPDATE trade_order SET status=3, complete_time=NOW() WHERE id=%s
6. return ok("确认收货成功")
```

### 9.5 API-021 取消订单 `PUT /api/order/:id/cancel`

**算法伪代码**：
```
1. @login_required
2. order_id = 路径参数
3. reason = request.json.get("reason", "").strip()
4. 查询订单
5. current_id = current_user["id"]
6. if 订单 buyer_id != current_id and 订单 seller_id != current_id:
7.     return forbidden("无权操作")
8. if 订单 status == 3 or 订单 status == 4:
9.     return conflict("订单已完成或已取消")
10. 使用事务:
    a. UPDATE trade_order SET status=4 WHERE id=%s
    b. if 商品状态为已售出(status=2):
       UPDATE trade_goods SET status=1 WHERE id=%s  ← 恢复在售
11. return ok("取消成功")
```

### 9.6 API-022 买家订单列表 `GET /api/order/buy`

**算法伪代码**：
```
1. @login_required
2. buyer_id = current_user["id"]
3. status = request.args.get("status")    ← 可选筛选
4. 构建查询: WHERE buyer_id=%s + 可选 AND status=%s
5. ORDER BY create_time DESC + 分页
6. return ok(data={"total": total, "list": list})
```

### 9.7 API-023 卖家订单列表 `GET /api/order/sell`

**算法伪代码**：
```
1. @login_required
2. seller_id = current_user["id"]
3. 同 API-022 逻辑，WHERE seller_id=%s
```

---

## 十、模块 M-010 评论模块

### 10.1 API-024 发表评论 `POST /api/comment`

**算法伪代码**：
```
1. @login_required
2. data = request.json
3. goods_id = data.get("goods_id")
4. content = data.get("content", "").strip()
5. reply_to = data.get("reply_to")       ← 可选，回复某条评论
6. if goods_id 为空 or content 为空: return bad_request("商品ID和内容不能为空")
7. if content 长度 > 500: return bad_request("评论内容不能超过500字")
8. 验证商品存在
9. if reply_to 不为空: 验证被回复的评论存在
10. INSERT INTO trade_comment (goods_id, user_id, content, reply_to) VALUES (%s, %s, %s, %s)
11. return ok("评论成功")
```

### 10.2 API-025 获取评论列表 `GET /api/comment`

**算法伪代码**：
```
1. goods_id = request.args.get("goods_id")
2. if goods_id 为空: return bad_request("商品ID不能为空")
3. page = int(request.args.get("page", 1))
4. limit = int(request.args.get("limit", 20))
5. sql = SELECT c.*, u.nickname as user_name
        FROM trade_comment c LEFT JOIN trade_user u ON c.user_id=u.id
        WHERE c.goods_id=%s ORDER BY c.create_time ASC
        LIMIT %s OFFSET %s
6. list = Database.execute_query(sql, (goods_id, limit, offset))
7. return ok(data={"total": total, "list": list})
```

---

## 十一、模块 M-011 收藏关注模块

### 11.1 API-026 收藏商品 `POST /api/favorite`

```
1. @login_required
2. goods_id = request.json.get("goods_id")
3. 验证商品存在
4. 检查是否已收藏（查 trade_favorite UNIQUE 约束）
5. if 已收藏: return conflict("已收藏")
6. INSERT INTO trade_favorite (user_id, goods_id) VALUES (%s, %s)
7. return ok("收藏成功")
```

### 11.2 API-027 取消收藏 `DELETE /api/favorite/:goods_id`

```
1. @login_required
2. goods_id = 路径参数
3. DELETE FROM trade_favorite WHERE user_id=%s AND goods_id=%s
4. return ok("取消收藏")
```

### 11.3 API-028 收藏列表 `GET /api/favorite`

```
1. @login_required
2. user_id = current_user["id"]
3. sql = SELECT f.create_time as fav_time, g.* FROM trade_favorite f
        LEFT JOIN trade_goods g ON f.goods_id=g.id
        WHERE f.user_id=%s ORDER BY f.create_time DESC
        LIMIT %s OFFSET %s
4. return ok(data={"total": total, "list": list})
```

### 11.4 API-029 关注卖家 `POST /api/follow`

```
1. @login_required
2. seller_id = request.json.get("seller_id")
3. if seller_id == current_user["id"]: return bad_request("不能关注自己")
4. 验证被关注用户存在
5. 检查是否已关注
6. if 已关注: return conflict("已关注")
7. INSERT INTO trade_follow (follower_id, following_id) VALUES (%s, %s)
8. return ok("关注成功")
```

### 11.5 API-030 取消关注 `DELETE /api/follow/:seller_id`

```
1. @login_required
2. DELETE FROM trade_follow WHERE follower_id=%s AND following_id=%s
3. return ok("取消关注")
```

### 11.6 API-031 关注列表 `GET /api/follow`

```
1. @login_required
2. sql = SELECT f.create_time as follow_time, u.id, u.nickname, u.avatar
        FROM trade_follow f LEFT JOIN trade_user u ON f.following_id=u.id
        WHERE f.follower_id=%s ORDER BY f.create_time DESC
3. return ok(data={"total": total, "list": list})
```

---

## 十二、模块 M-012 管理模块

### 12.1 API-032 举报列表 `GET /api/admin/report`

```
1. @login_required + @roles_required([1])
2. status = request.args.get("status")    ← 0=待处理 1=已下架 2=已驳回
3. 构建查询: SELECT r.*, g.title as goods_title, u.nickname as reporter_name
   FROM trade_report r LEFT JOIN trade_goods g ON r.goods_id=g.id
   LEFT JOIN trade_user u ON r.reporter_id=u.id
   + 可选 WHERE r.status=%s + 分页
4. return ok(data={"total": total, "list": list})
```

### 12.2 API-033 处理举报 `PUT /api/admin/report/:id`

```
1. @login_required + @roles_required([1])
2. report_id = 路径参数
3. action = request.json.get("action")    ← "take_down" 或 "reject"
4. if action 不在 ["take_down", "reject"]: return bad_request("操作无效")
5. 查询举报记录
6. if 举报 status != 0: return conflict("举报已处理")
7. 使用事务:
   a. UPDATE trade_report SET status=处理结果, handler_id=当前用户, handle_time=NOW() WHERE id=%s
   b. if action=="take_down": UPDATE trade_goods SET status=0 WHERE id=商品ID
8. return ok("处理成功")
```

### 12.3 API-034 用户列表 `GET /api/admin/user`

```
1. @login_required + @roles_required([1])
2. status = request.args.get("status")    ← 可选筛选
3. SELECT id, username, nickname, role_type, status, create_time FROM trade_user
   + 可选 WHERE status=%s + 分页
4. 手机号脱敏
5. return ok(data={"total": total, "list": list})
```

### 12.4 API-035 禁用/启用用户 `PUT /api/admin/user/:id/status`

```
1. @login_required + @roles_required([1])
2. user_id = 路径参数
3. new_status = request.json.get("status")    ← 0=禁用 1=启用
4. if new_status not in [0, 1]: return bad_request("状态值无效")
5. if user_id == current_user["id"]: return bad_request("不能禁用自己")
6. UPDATE trade_user SET status=%s WHERE id=%s
7. return ok("操作成功")
```

### 12.5 API-036 数据统计 `GET /api/admin/stats`

```
1. @login_required + @roles_required([1])
2. user_count = SELECT COUNT(*) FROM trade_user WHERE status=1
3. goods_count = SELECT COUNT(*) FROM trade_goods WHERE status=1
4. order_count = SELECT COUNT(*) FROM trade_order WHERE status=3
5. total_sales = SELECT IFNULL(SUM(goods_price), 0) FROM trade_order WHERE status=3
6. return ok(data={"user_count": user_count, "goods_count": goods_count,
                    "order_count": order_count, "total_sales": total_sales})
```

### 12.6 API-037 用户举报 `POST /api/report`

```
1. @login_required
2. goods_id = request.json.get("goods_id")
3. reason = request.json.get("reason", "").strip()
4. if goods_id 为空 or reason 为空: return bad_request("商品ID和举报原因不能为空")
5. 验证商品存在
6. 检查是否已举报同一商品且未处理
7. if 已举报: return conflict("您已举报过该商品，请等待处理")
8. INSERT INTO trade_report (goods_id, reporter_id, reason) VALUES (%s, %s, %s)
9. return ok("举报成功")
```

---

## 十三、模块 M-013 数据库初始化 SQL

### 13.1 init_db.sql 草案

```sql
CREATE DATABASE IF NOT EXISTS campus_trade DEFAULT CHARSET utf8mb4 COLLATE utf8mb4_general_ci;
USE campus_trade;

-- 用户表
CREATE TABLE trade_user (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL,
    nickname VARCHAR(30) DEFAULT '',
    avatar VARCHAR(200) DEFAULT '',
    phone VARCHAR(20) DEFAULT '',
    role_type TINYINT NOT NULL DEFAULT 2 COMMENT '1=管理员 2=普通用户',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '0=禁用 1=正常',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE INDEX uk_username (username),
    INDEX idx_role_status (role_type, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 一级分类表
CREATE TABLE trade_category (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(20) NOT NULL UNIQUE,
    sort_order INT DEFAULT 0,
    UNIQUE INDEX uk_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 二级分类表
CREATE TABLE trade_sub_category (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    category_id INT UNSIGNED NOT NULL,
    name VARCHAR(20) NOT NULL,
    sort_order INT DEFAULT 0,
    INDEX idx_category_id (category_id),
    FOREIGN KEY (category_id) REFERENCES trade_category(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 商品表
CREATE TABLE trade_goods (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    seller_id INT UNSIGNED NOT NULL,
    title VARCHAR(100) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    original_price DECIMAL(10,2) DEFAULT 0,
    sub_category_id INT UNSIGNED NOT NULL,
    images VARCHAR(1000) DEFAULT '',
    status TINYINT NOT NULL DEFAULT 1 COMMENT '0=下架 1=在售 2=已售出',
    view_count INT DEFAULT 0,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_seller (seller_id),
    INDEX idx_category (sub_category_id),
    INDEX idx_status_time (status, create_time),
    FULLTEXT INDEX idx_title (title),
    FOREIGN KEY (seller_id) REFERENCES trade_user(id) ON DELETE CASCADE,
    FOREIGN KEY (sub_category_id) REFERENCES trade_sub_category(id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 订单表
CREATE TABLE trade_order (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    order_no VARCHAR(32) NOT NULL UNIQUE,
    goods_id INT UNSIGNED NOT NULL,
    buyer_id INT UNSIGNED NOT NULL,
    seller_id INT UNSIGNED NOT NULL,
    goods_title VARCHAR(100) NOT NULL,
    goods_price DECIMAL(10,2) NOT NULL,
    status TINYINT NOT NULL DEFAULT 0 COMMENT '0=待支付 1=待发货 2=待收货 3=已完成 4=已取消',
    delivery_info VARCHAR(200) DEFAULT '',
    pay_time DATETIME DEFAULT NULL,
    ship_time DATETIME DEFAULT NULL,
    complete_time DATETIME DEFAULT NULL,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE INDEX uk_order_no (order_no),
    INDEX idx_buyer (buyer_id, status),
    INDEX idx_seller (seller_id, status),
    FOREIGN KEY (goods_id) REFERENCES trade_goods(id) ON DELETE RESTRICT,
    FOREIGN KEY (buyer_id) REFERENCES trade_user(id) ON DELETE RESTRICT,
    FOREIGN KEY (seller_id) REFERENCES trade_user(id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 评论表
CREATE TABLE trade_comment (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    goods_id INT UNSIGNED NOT NULL,
    user_id INT UNSIGNED NOT NULL,
    content VARCHAR(500) NOT NULL,
    reply_to INT UNSIGNED DEFAULT NULL,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_goods (goods_id),
    FOREIGN KEY (goods_id) REFERENCES trade_goods(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES trade_user(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 收藏表
CREATE TABLE trade_favorite (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    user_id INT UNSIGNED NOT NULL,
    goods_id INT UNSIGNED NOT NULL,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE INDEX uk_user_goods (user_id, goods_id),
    FOREIGN KEY (user_id) REFERENCES trade_user(id) ON DELETE CASCADE,
    FOREIGN KEY (goods_id) REFERENCES trade_goods(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 关注表
CREATE TABLE trade_follow (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    follower_id INT UNSIGNED NOT NULL,
    following_id INT UNSIGNED NOT NULL,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE INDEX uk_follower_following (follower_id, following_id),
    FOREIGN KEY (follower_id) REFERENCES trade_user(id) ON DELETE CASCADE,
    FOREIGN KEY (following_id) REFERENCES trade_user(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 举报表
CREATE TABLE trade_report (
    id INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
    goods_id INT UNSIGNED NOT NULL,
    reporter_id INT UNSIGNED NOT NULL,
    reason VARCHAR(500) NOT NULL,
    status TINYINT NOT NULL DEFAULT 0 COMMENT '0=待处理 1=已下架 2=已驳回',
    handler_id INT UNSIGNED DEFAULT NULL,
    handle_time DATETIME DEFAULT NULL,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_status (status),
    FOREIGN KEY (goods_id) REFERENCES trade_goods(id) ON DELETE CASCADE,
    FOREIGN KEY (reporter_id) REFERENCES trade_user(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 初始管理员（密码 = SHA256("123456" + SALT)）
-- SALT = "campus_trade_2026_salt_key_32chars!!"
-- SHA256("123456campus_trade_2026_salt_key_32chars!!") 需要实际计算
INSERT INTO trade_user (username, password, nickname, role_type) VALUES
('admin', '实际哈希值', '管理员', 1);

-- 初始分类数据
INSERT INTO trade_category (name, sort_order) VALUES
('数码', 1), ('教材', 2), ('生活', 3), ('运动', 4), ('其他', 5);

INSERT INTO trade_sub_category (category_id, name, sort_order) VALUES
(1, '手机', 1), (1, '电脑', 2), (1, '配件', 3),
(2, '专业教材', 1), (2, '通识教材', 2), (2, '考研资料', 3),
(3, '日用品', 1), (3, '装饰', 2), (3, '小家电', 3),
(4, '球类', 1), (4, '健身', 2), (4, '户外', 3),
(5, '其他', 1);
```

---

## 十四、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-25 | 初稿 | AI-TL |