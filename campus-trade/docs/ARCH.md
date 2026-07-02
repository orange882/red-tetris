# 校园二手交易平台 - 系统架构设计文档（HLD）

> 生成日期：2026-06-25
> 阶段：② /hld
> 上游文档：PRD.md
> 下游文档：SDD.md + TEST.md

---

## 一、技术选型（带备选对比）

| 类别 | 选定方案 | 备选 1 | 备选 2 | 选定理由 |
|---|---|---|---|---|
| 后端框架 | **Flask 3.x** | FastAPI | Django | 学习曲线最低，Blueprint 拆分清晰，文档丰富 |
| 数据库 | **MySQL 8.0** | PostgreSQL | SQLite | 教学场景统一，社区案例多，支持事务和行锁 |
| 数据库驱动 | **PyMySQL** | mysqlclient | SQLAlchemy ORM | 纯 Python 无 C 扩展依赖，初学者 pip install 一次成功 |
| 跨域 | **flask-cors** | 手动中间件 | — | Flask 官方推荐，一行代码搞定 |
| 前端 | **原生 HTML + JS** | Vue 3 | React | 初学者避免框架，先打牢 DOM 和 Fetch API 基础 |
| 密码加密 | **hashlib SHA-256 + 盐** | bcrypt | argon2 | 标准库自带无需额外依赖；bcrypt 需编译 C 扩展 |
| 鉴权 | **内存 Token 字典** | JWT | Flask-Session | 教学简化，Token 逻辑直观可调试；JWT 留作扩展 |
| 部署 | **python app.py** | Gunicorn + Nginx | Docker | 课堂演示用，生产环境再升级 |

---

## 二、系统架构图（ASCII）

```
┌──────────────────────────────────────────────────────────────┐
│                    客户端 (Browser)                            │
│                                                              │
│  login.html / register.html / index.html / detail.html       │
│  publish.html / orders.html / admin.html                     │
│  + style.css + app.js                                        │
│                                                              │
│  职责：页面渲染、表单校验、API 调用、Token 管理                 │
└──────────────────────────┬───────────────────────────────────┘
                           │ HTTP / JSON
                           ▼
┌──────────────────────────────────────────────────────────────┐
│               Flask 后端服务 (Business Layer)                  │
│                                                              │
│  app.py（create_app 工厂 + Blueprint 注册）                    │
│    ├── @login_required      ← Token 鉴权装饰器                │
│    ├── @roles_required      ← 角色权限装饰器                   │
│    └── 7 大 Blueprint 模块                                    │
│         ├── user_api         用户注册/登录/资料                │
│         ├── goods_api        商品发布/浏览/搜索/详情/管理       │
│         ├── category_api     分类查询/管理                     │
│         ├── order_api        下单/支付/发货/收货/取消           │
│         ├── comment_api      留言/评论                         │
│         ├── favorite_api     收藏/关注                         │
│         └── admin_api        举报处理/用户管理/数据统计         │
│                                                              │
│  db.py（数据持久层）                                           │
│    ├── execute_query / execute_query_one                      │
│    └── execute_update / execute_transaction                   │
│                                                              │
│  utils/                                                       │
│    ├── auth.py               Token 生成/校验/角色装饰器        │
│    └── response.py           ok() / bad_request() / ...       │
└──────────────────────────┬───────────────────────────────────┘
                           │ PyMySQL
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                  数据存储层 MySQL 8.0                          │
│                                                              │
│  数据库：campus_trade                                         │
│    ├── trade_user          用户表                             │
│    ├── trade_goods         商品表                             │
│    ├── trade_category      一级分类表                         │
│    ├── trade_sub_category  二级分类表                         │
│    ├── trade_order         订单表                             │
│    ├── trade_comment       留言/评论表                        │
│    ├── trade_favorite      收藏表                             │
│    ├── trade_follow        关注表                             │
│    └── trade_report        举报表                             │
└──────────────────────────────────────────────────────────────┘
```

---

## 三、模块划分

| 模块名 | 文件路径 | 职责 | 对外接口前缀 |
|---|---|---|---|
| 配置中心 | `src/config.py` | 数据库连接/密钥/端口 | 无（被其他模块 import） |
| 应用工厂 | `src/app.py` | Flask 初始化 + Blueprint 注册 + CORS | 无 |
| 数据持久层 | `src/db.py` | 封装 SQL 执行，统一连接管理 | 无（被 API 模块调用） |
| 鉴权工具 | `src/utils/auth.py` | Token 生成/校验/角色装饰器 | 无（装饰器供 API 使用） |
| 统一响应 | `src/utils/response.py` | 标准化 JSON 返回 | 无（被 API 模块调用） |
| 用户模块 | `src/api/user_api.py` | 注册/登录/个人资料 | `/api/user/*` |
| 商品模块 | `src/api/goods_api.py` | 商品 CRUD + 搜索 | `/api/goods/*` |
| 分类模块 | `src/api/category_api.py` | 分类查询/管理 | `/api/category/*` |
| 订单模块 | `src/api/order_api.py` | 下单/支付/发货/收货/取消 | `/api/order/*` |
| 评论模块 | `src/api/comment_api.py` | 留言/回复 | `/api/comment/*` |
| 收藏关注模块 | `src/api/favorite_api.py` | 收藏/关注 | `/api/favorite/*` + `/api/follow/*` |
| 管理模块 | `src/api/admin_api.py` | 举报处理/用户管理/统计 | `/api/admin/*` |

---

## 四、数据模型（ER 图）

```
trade_user(1) ──(N)──> trade_goods          买家 ──(N)──> trade_order
     │                    │                                │
     │                    ├──(N:1)──> trade_sub_category   │
     │                    │              │                 │
     │                    │              └──(N:1)──> trade_category
     │                    │                                │
     │                    ├──(N)──> trade_comment          │
     │                    ├──(N)──> trade_favorite         │
     │                    └──(N)──> trade_report           │
     │                                                     │
     ├──(N)──> trade_follow(关注者→被关注者)                │
     └──(N)──> trade_comment                              │
                                     卖家 ──(N)──> trade_order
```

### 4.1 核心表设计

#### 表名：trade_user（用户表）

| 字段 | 类型 | 约束 | 含义 |
|---|---|---|---|
| id | INT UNSIGNED | PK AUTO_INCREMENT | 主键 |
| username | VARCHAR(50) | UNIQUE NOT NULL | 登录账号（手机号/邮箱） |
| password | VARCHAR(100) | NOT NULL | SHA-256 + 盐哈希 |
| nickname | VARCHAR(30) | DEFAULT '' | 昵称 |
| avatar | VARCHAR(200) | DEFAULT '' | 头像 URL |
| phone | VARCHAR(20) | DEFAULT '' | 手机号 |
| role_type | TINYINT | NOT NULL DEFAULT 2 | 1=管理员 2=普通用户（可买可卖） |
| status | TINYINT | NOT NULL DEFAULT 1 | 0=禁用 1=正常 |
| create_time | DATETIME | DEFAULT CURRENT_TIMESTAMP | 注册时间 |

#### 表名：trade_category（一级分类表）

| 字段 | 类型 | 约束 | 含义 |
|---|---|---|---|
| id | INT UNSIGNED | PK AUTO_INCREMENT | 主键 |
| name | VARCHAR(20) | UNIQUE NOT NULL | 分类名（数码/教材/生活/运动/其他） |
| sort_order | INT | DEFAULT 0 | 排序权重 |

#### 表名：trade_sub_category（二级分类表）

| 字段 | 类型 | 约束 | 含义 |
|---|---|---|---|
| id | INT UNSIGNED | PK AUTO_INCREMENT | 主键 |
| category_id | INT UNSIGNED | FK → trade_category.id | 所属一级分类 |
| name | VARCHAR(20) | NOT NULL | 二级分类名 |
| sort_order | INT | DEFAULT 0 | 排序权重 |

#### 表名：trade_goods（商品表）

| 字段 | 类型 | 约束 | 含义 |
|---|---|---|---|
| id | INT UNSIGNED | PK AUTO_INCREMENT | 主键 |
| seller_id | INT UNSIGNED | FK → trade_user.id | 卖家 ID |
| title | VARCHAR(100) | NOT NULL | 商品标题 |
| description | TEXT | | 商品描述 |
| price | DECIMAL(10,2) | NOT NULL | 售价 |
| original_price | DECIMAL(10,2) | DEFAULT 0 | 原价 |
| sub_category_id | INT UNSIGNED | FK → trade_sub_category.id | 二级分类 |
| images | VARCHAR(1000) | DEFAULT '' | 图片路径，逗号分隔（最多5张） |
| status | TINYINT | NOT NULL DEFAULT 1 | 0=下架 1=在售 2=已售出 |
| view_count | INT | DEFAULT 0 | 浏览次数 |
| create_time | DATETIME | DEFAULT CURRENT_TIMESTAMP | 发布时间 |
| update_time | DATETIME | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

#### 表名：trade_order（订单表）

| 字段 | 类型 | 约束 | 含义 |
|---|---|---|---|
| id | INT UNSIGNED | PK AUTO_INCREMENT | 主键 |
| order_no | VARCHAR(32) | UNIQUE NOT NULL | 订单号（时间戳+随机数） |
| goods_id | INT UNSIGNED | FK → trade_goods.id | 商品 ID |
| buyer_id | INT UNSIGNED | FK → trade_user.id | 买家 ID |
| seller_id | INT UNSIGNED | FK → trade_user.id | 卖家 ID |
| goods_title | VARCHAR(100) | NOT NULL | 商品标题快照 |
| goods_price | DECIMAL(10,2) | NOT NULL | 成交价格快照 |
| status | TINYINT | NOT NULL DEFAULT 0 | 0=待支付 1=待发货 2=待收货 3=已完成 4=已取消 |
| delivery_info | VARCHAR(200) | DEFAULT '' | 配送信息（卖家填写） |
| pay_time | DATETIME | | 支付时间 |
| ship_time | DATETIME | | 发货时间 |
| complete_time | DATETIME | | 完成时间 |
| create_time | DATETIME | DEFAULT CURRENT_TIMESTAMP | 下单时间 |

#### 表名：trade_comment（留言/评论表）

| 字段 | 类型 | 约束 | 含义 |
|---|---|---|---|
| id | INT UNSIGNED | PK AUTO_INCREMENT | 主键 |
| goods_id | INT UNSIGNED | FK → trade_goods.id | 商品 ID |
| user_id | INT UNSIGNED | FK → trade_user.id | 评论者 ID |
| content | VARCHAR(500) | NOT NULL | 评论内容 |
| reply_to | INT UNSIGNED | DEFAULT NULL | 回复的评论 ID（NULL=顶级评论） |
| create_time | DATETIME | DEFAULT CURRENT_TIMESTAMP | 评论时间 |

#### 表名：trade_favorite（收藏表）

| 字段 | 类型 | 约束 | 含义 |
|---|---|---|---|
| id | INT UNSIGNED | PK AUTO_INCREMENT | 主键 |
| user_id | INT UNSIGNED | FK → trade_user.id | 收藏者 ID |
| goods_id | INT UNSIGNED | FK → trade_goods.id | 商品 ID |
| create_time | DATETIME | DEFAULT CURRENT_TIMESTAMP | 收藏时间 |

#### 表名：trade_follow（关注表）

| 字段 | 类型 | 约束 | 含义 |
|---|---|---|---|
| id | INT UNSIGNED | PK AUTO_INCREMENT | 主键 |
| follower_id | INT UNSIGNED | FK → trade_user.id | 关注者 ID |
| following_id | INT UNSIGNED | FK → trade_user.id | 被关注者 ID |
| create_time | DATETIME | DEFAULT CURRENT_TIMESTAMP | 关注时间 |

#### 表名：trade_report（举报表）

| 字段 | 类型 | 约束 | 含义 |
|---|---|---|---|
| id | INT UNSIGNED | PK AUTO_INCREMENT | 主键 |
| goods_id | INT UNSIGNED | FK → trade_goods.id | 被举报商品 ID |
| reporter_id | INT UNSIGNED | FK → trade_user.id | 举报者 ID |
| reason | VARCHAR(500) | NOT NULL | 举报原因 |
| status | TINYINT | NOT NULL DEFAULT 0 | 0=待处理 1=已下架 2=已驳回 |
| handler_id | INT UNSIGNED | DEFAULT NULL | 处理人 ID（管理员） |
| handle_time | DATETIME | | 处理时间 |
| create_time | DATETIME | DEFAULT CURRENT_TIMESTAMP | 举报时间 |

### 4.2 外键与级联

| 外键 | 关系 | 级联 |
|---|---|---|
| trade_sub_category.category_id → trade_category.id | N:1 | ON DELETE CASCADE |
| trade_goods.seller_id → trade_user.id | N:1 | ON DELETE CASCADE |
| trade_goods.sub_category_id → trade_sub_category.id | N:1 | ON DELETE RESTRICT |
| trade_order.goods_id → trade_goods.id | N:1 | ON DELETE RESTRICT |
| trade_order.buyer_id → trade_user.id | N:1 | ON DELETE RESTRICT |
| trade_order.seller_id → trade_user.id | N:1 | ON DELETE RESTRICT |
| trade_comment.goods_id → trade_goods.id | N:1 | ON DELETE CASCADE |
| trade_comment.user_id → trade_user.id | N:1 | ON DELETE CASCADE |
| trade_favorite.user_id → trade_user.id | N:1 | ON DELETE CASCADE |
| trade_favorite.goods_id → trade_goods.id | N:1 | ON DELETE CASCADE |
| trade_follow.follower_id → trade_user.id | N:1 | ON DELETE CASCADE |
| trade_follow.following_id → trade_user.id | N:1 | ON DELETE CASCADE |
| trade_report.goods_id → trade_goods.id | N:1 | ON DELETE CASCADE |
| trade_report.reporter_id → trade_user.id | N:1 | ON DELETE CASCADE |

### 4.3 索引策略

| 索引名 | 表 | 字段 | 类型 |
|---|---|---|---|
| uk_username | trade_user | username | UNIQUE |
| idx_user_role_status | trade_user | role_type, status | NORMAL |
| idx_goods_seller | trade_goods | seller_id | NORMAL |
| idx_goods_category | trade_goods | sub_category_id | NORMAL |
| idx_goods_status_time | trade_goods | status, create_time | NORMAL |
| idx_goods_title | trade_goods | title | FULLTEXT |
| uk_order_no | trade_order | order_no | UNIQUE |
| idx_order_buyer | trade_order | buyer_id, status | NORMAL |
| idx_order_seller | trade_order | seller_id, status | NORMAL |
| idx_comment_goods | trade_comment | goods_id | NORMAL |
| uk_favorite | trade_favorite | user_id, goods_id | UNIQUE |
| uk_follow | trade_follow | follower_id, following_id | UNIQUE |
| idx_report_status | trade_report | status | NORMAL |

---

## 五、接口契约清单

> ⚠️ 覆盖 PRD 中全部 16 个 P0 功能 + 7 个 P1 功能

### 5.1 用户模块 `/api/user`

| 编号 | 方法 | 路径 | 鉴权 | 角色 | 请求示例 | 响应示例 |
|---|---|---|---|---|---|---|
| API-001 | POST | `/api/user/register` | 否 | 全部 | `{"username":"13800001111","password":"abc123","nickname":"小明"}` | `{"code":200,"msg":"注册成功"}` |
| API-002 | POST | `/api/user/login` | 否 | 全部 | `{"username":"13800001111","password":"abc123"}` | `{"code":200,"data":{"token":"xxx","user":{}}}` |
| API-003 | GET | `/api/user/info` | 是 | 全部 | — | `{"code":200,"data":{"id":1,"nickname":"小明",...}}` |
| API-004 | PUT | `/api/user/profile` | 是 | 全部 | `{"nickname":"新昵称","phone":"13800002222"}` | `{"code":200,"msg":"修改成功"}` |

### 5.2 商品模块 `/api/goods`

| 编号 | 方法 | 路径 | 鉴权 | 角色 | 请求示例 | 响应示例 |
|---|---|---|---|---|---|---|
| API-005 | POST | `/api/goods` | 是 | 卖家 | `{"title":"iPhone13","price":2999,"sub_category_id":2,"description":"9成新","images":"a.jpg,b.jpg"}` | `{"code":200,"msg":"发布成功","data":{"id":1}}` |
| API-006 | GET | `/api/goods` | 否 | 全部 | `?page=1&limit=10&category_id=1&sort=price_asc` | `{"code":200,"data":{"total":50,"list":[...]}}` |
| API-007 | GET | `/api/goods/search` | 否 | 全部 | `?keyword=iPhone&category_id=1&page=1` | `{"code":200,"data":{"total":10,"list":[...]}}` |
| API-008 | GET | `/api/goods/:id` | 否 | 全部 | — | `{"code":200,"data":{"id":1,"title":"iPhone13",...}}` |
| API-009 | PUT | `/api/goods/:id` | 是 | 卖家(本人) | `{"title":"新标题","price":2500}` | `{"code":200,"msg":"修改成功"}` |
| API-010 | PUT | `/api/goods/:id/off` | 是 | 卖家(本人) | — | `{"code":200,"msg":"已下架"}` |
| API-011 | GET | `/api/goods/mine` | 是 | 卖家 | `?page=1&status=1` | `{"code":200,"data":{"total":5,"list":[...]}}` |

### 5.3 分类模块 `/api/category`

| 编号 | 方法 | 路径 | 鉴权 | 角色 | 请求示例 | 响应示例 |
|---|---|---|---|---|---|---|
| API-012 | GET | `/api/category` | 否 | 全部 | — | `{"code":200,"data":[{"id":1,"name":"数码","children":[...]},...]}` |
| API-013 | POST | `/api/category` | 是 | 管理员 | `{"name":"数码"}` | `{"code":200,"msg":"添加成功"}` |
| API-014 | POST | `/api/category/:id/sub` | 是 | 管理员 | `{"name":"手机"}` | `{"code":200,"msg":"添加成功"}` |
| API-015 | PUT | `/api/category/:id` | 是 | 管理员 | `{"name":"新名称"}` | `{"code":200,"msg":"修改成功"}` |
| API-016 | DELETE | `/api/category/:id` | 是 | 管理员 | — | `{"code":200,"msg":"删除成功"}` |

### 5.4 订单模块 `/api/order`

| 编号 | 方法 | 路径 | 鉴权 | 角色 | 请求示例 | 响应示例 |
|---|---|---|---|---|---|---|
| API-017 | POST | `/api/order` | 是 | 买家 | `{"goods_id":1}` | `{"code":200,"data":{"order_no":"20260625xxx"}}` |
| API-018 | PUT | `/api/order/:id/pay` | 是 | 买家(本人) | — | `{"code":200,"msg":"支付成功"}` |
| API-019 | PUT | `/api/order/:id/ship` | 是 | 卖家(本人) | `{"delivery_info":"菜鸟驿站3号柜"}` | `{"code":200,"msg":"发货成功"}` |
| API-020 | PUT | `/api/order/:id/confirm` | 是 | 买家(本人) | — | `{"code":200,"msg":"确认收货"}` |
| API-021 | PUT | `/api/order/:id/cancel` | 是 | 买家/卖家 | `{"reason":"不想要了"}` | `{"code":200,"msg":"取消成功"}` |
| API-022 | GET | `/api/order/buy` | 是 | 买家 | `?page=1&status=0` | `{"code":200,"data":{"total":3,"list":[...]}}` |
| API-023 | GET | `/api/order/sell` | 是 | 卖家 | `?page=1&status=1` | `{"code":200,"data":{"total":2,"list":[...]}}` |

### 5.5 评论模块 `/api/comment`

| 编号 | 方法 | 路径 | 鉴权 | 角色 | 请求示例 | 响应示例 |
|---|---|---|---|---|---|---|
| API-024 | POST | `/api/comment` | 是 | 全部 | `{"goods_id":1,"content":"还在吗？","reply_to":null}` | `{"code":200,"msg":"评论成功"}` |
| API-025 | GET | `/api/comment` | 否 | 全部 | `?goods_id=1&page=1` | `{"code":200,"data":{"total":5,"list":[...]}}` |

### 5.6 收藏/关注模块

| 编号 | 方法 | 路径 | 鉴权 | 角色 | 请求示例 | 响应示例 |
|---|---|---|---|---|---|---|
| API-026 | POST | `/api/favorite` | 是 | 买家 | `{"goods_id":1}` | `{"code":200,"msg":"收藏成功"}` |
| API-027 | DELETE | `/api/favorite/:goods_id` | 是 | 买家 | — | `{"code":200,"msg":"取消收藏"}` |
| API-028 | GET | `/api/favorite` | 是 | 买家 | `?page=1` | `{"code":200,"data":{"total":8,"list":[...]}}` |
| API-029 | POST | `/api/follow` | 是 | 买家 | `{"seller_id":2}` | `{"code":200,"msg":"关注成功"}` |
| API-030 | DELETE | `/api/follow/:seller_id` | 是 | 买家 | — | `{"code":200,"msg":"取消关注"}` |
| API-031 | GET | `/api/follow` | 是 | 买家 | `?page=1` | `{"code":200,"data":{"total":3,"list":[...]}}` |

### 5.7 管理模块 `/api/admin`

| 编号 | 方法 | 路径 | 鉴权 | 角色 | 请求示例 | 响应示例 |
|---|---|---|---|---|---|---|
| API-032 | GET | `/api/admin/report` | 是 | 管理员 | `?page=1&status=0` | `{"code":200,"data":{"total":10,"list":[...]}}` |
| API-033 | PUT | `/api/admin/report/:id` | 是 | 管理员 | `{"action":"take_down"}` 或 `{"action":"reject"}` | `{"code":200,"msg":"处理成功"}` |
| API-034 | GET | `/api/admin/user` | 是 | 管理员 | `?page=1&status=1` | `{"code":200,"data":{"total":100,"list":[...]}}` |
| API-035 | PUT | `/api/admin/user/:id/status` | 是 | 管理员 | `{"status":0}` | `{"code":200,"msg":"操作成功"}` |
| API-036 | GET | `/api/admin/stats` | 是 | 管理员 | — | `{"code":200,"data":{"user_count":100,"goods_count":500,"order_count":200}}` |

### 5.8 举报（用户侧）

| 编号 | 方法 | 路径 | 鉴权 | 角色 | 请求示例 | 响应示例 |
|---|---|---|---|---|---|---|
| API-037 | POST | `/api/report` | 是 | 全部 | `{"goods_id":1,"reason":"虚假描述"}` | `{"code":200,"msg":"举报成功"}` |

### 5.9 统一响应格式

```json
{
  "code": 200,
  "msg": "操作成功",
  "data": {}
}
```

### 5.10 统一错误码对照表

| code | 含义 | 触发场景 |
|---|---|---|
| 200 | 成功 | 业务正常完成 |
| 400 | 参数错误 | 缺字段/类型错/价格≤0 |
| 401 | 未登录 | Token 缺失或失效 |
| 403 | 权限不足 | 角色不匹配/非本人操作 |
| 404 | 资源不存在 | 商品/订单/用户 ID 无效 |
| 409 | 业务冲突 | 商品已售出/订单状态不允许操作/已收藏 |
| 500 | 服务器错误 | 数据库异常/未捕获异常 |

---

## 六、本地开发流程

### 6.1 环境准备

```bash
# 1. Python 虚拟环境
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动 MySQL（macOS）
brew services start mysql

# 4. 初始化数据库
mysql -uroot -p < init_db.sql

# 5. 修改 src/config.py 中的 DB_PASSWORD
```

### 6.2 启动方式

```bash
cd src && python app.py
# → 监听 http://0.0.0.0:8080
# → 浏览器访问 http://127.0.0.1:8080/
```

### 6.3 自测命令

```bash
# 心跳
curl http://127.0.0.1:8080/

# 注册
curl -X POST http://127.0.0.1:8080/api/user/register \
  -H "Content-Type: application/json" \
  -d '{"username":"13800001111","password":"abc123","nickname":"小明"}'

# 登录
curl -X POST http://127.0.0.1:8080/api/user/login \
  -H "Content-Type: application/json" \
  -d '{"username":"13800001111","password":"abc123"}'

# 浏览商品
curl http://127.0.0.1:8080/api/goods?page=1&limit=10
```

---

## 七、安全设计

| 风险 | 应对措施 |
|---|---|
| SQL 注入 | 100% 参数化查询（`%s` 占位符），禁止 f-string 拼接用户输入到 SQL |
| 密码泄露 | SHA-256 + 固定盐值哈希存储，永不明文保存 |
| XSS | 前端所有用户输入渲染前过 `escapeHtml()` |
| Token 泄露 | HTTP Header 传递而非 URL 参数；生产环境 HTTPS |
| 未授权访问 | 所有业务接口必须 `@login_required`，管理接口加 `@roles_required(1)` |
| 越权操作 | 商品/订单操作校验当前用户是否为资源拥有者 |
| 手机号泄露 | 列表接口中手机号脱敏展示（138****1111） |

---

## 八、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-25 | 初稿 | AI-SA |