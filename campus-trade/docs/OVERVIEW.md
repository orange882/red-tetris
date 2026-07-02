# 校园二手交易平台 - 架构复盘文档

> 生成日期：2026-06-26
> 阶段：⑤ /retro
> 阅读对象：新加入项目的开发者、Code Reviewer、技术 Leader

---

## 一、实际架构图（基于代码重画）

```
┌──────────────────────────────────────────────────────────────────┐
│                    客户端 (Browser)                                │
│                                                                    │
│  static/index.html     ← 首页（商品网格 + 分类筛选 + 搜索）         │
│  static/login.html     ← 登录/注册（双Tab切换）                     │
│  static/detail.html    ← 商品详情（图片 + 购买 + 收藏 + 评论）      │
│  static/publish.html   ← 发布商品（分类选择 + 图片链接）            │
│  static/profile.html   ← 个人中心（6个子页面Tab）                   │
│  static/admin.html     ← 管理后台（统计 + 举报 + 用户 + 分类）      │
│                                                                    │
│  static/css/style.css   ← 17KB 全局样式                            │
│  static/js/app.js       ← API 封装 + Token 管理 + 导航栏更新       │
│  static/img/placeholder.svg ← 商品占位图                           │
└───────────────────────────┬──────────────────────────────────────┘
                            │ HTTP / JSON (fetch / REST)
                            ▼
┌──────────────────────────────────────────────────────────────────┐
│               Flask 后端服务 (src/app.py)                          │
│                                                                    │
│  create_app() 工厂函数                                              │
│    ├── app = Flask(__name__, static_folder, static_url_path)       │
│    ├── CORS(app)                                                   │
│    └── 8 个 Blueprint 注册:                                        │
│         ├── user_api      /api/user      注册/登录/登出/资料       │
│         ├── goods_api     /api/goods      发布/列表/搜索/详情/管理  │
│         ├── category_api  /api/category   分类查询/增删改           │
│         ├── order_api     /api/order      下单/支付/发货/收货/取消  │
│         ├── comment_api   /api/comment    评论/回复                 │
│         ├── favorite_api  /api/favorite, follow  收藏/关注         │
│         ├── admin_api     /api/admin      举报处理/用户管理/统计    │
│         └── report_api    /api/report     商品举报                  │
│                                                                    │
│  utils/auth.py       ← Token 生成/过期/吊销 + @login_required      │
│                        @roles_required 双装饰器叠加                 │
│  utils/response.py   ← ok() / bad_request() + paginate() 通用分页   │
│  db.py               ← Database 双引擎(SQLite/MySQL) 自动适配      │
│  config.py           ← 环境变量驱动的配置中心                       │
│  init_db_sqlite.py   ← SQLite 建表 + 初始数据                      │
└───────────────────────────┬──────────────────────────────────────┘
                            │ DB_ENGINE 环境变量切换
                            ▼
┌──────────────────────────────────────────────────────────────────┐
│                 数据存储层（双引擎）                                 │
│                                                                    │
│  ┌─ SQLite 模式 (DB_ENGINE=sqlite) ──┐  ┌─ MySQL 模式 (默认) ──┐  │
│  │ campus_trade.db (单文件零依赖)      │  │ MySQL 8.0 campus_trade│  │
│  │                                    │  │                       │  │
│  │ trade_user         用户表           │  │ 同上 9 张表            │  │
│  │ trade_category     一级分类表       │  │                       │  │
│  │ trade_sub_category 二级分类表       │  │ PyMySQL 驱动           │  │
│  │ trade_goods        商品表           │  │ DictCursor             │  │
│  │ trade_order        订单表           │  │                       │  │
│  │ trade_comment      评论表           │  │                       │  │
│  │ trade_favorite     收藏表           │  │                       │  │
│  │ trade_follow       关注表           │  │                       │  │
│  │ trade_report       举报表           │  │                       │  │
│  └────────────────────────────────────┘  └───────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

---

## 二、实际技术选型 vs ARCH.md 设计

| 类别 | ARCH.md 设计 | 实际实现 | 差异原因 |
|---|---|---|---|
| Web 框架 | Flask 3.x | Flask 3.x | 一致 |
| 数据库 | MySQL 8.0 | MySQL 8.0 + SQLite 3（双引擎） | 新增 SQLite 支持打包部署，通过 `DB_ENGINE` 环境变量切换 |
| 数据库驱动 | PyMySQL | PyMySQL（延迟导入）+ sqlite3 标准库 | SQLite 模式零外部依赖 |
| 跨域 | flask-cors | flask-cors | 一致 |
| 前端 | 原生 HTML + JS | 原生 HTML + JS（6个页面，CSS 17KB） | 一致 |
| 密码加密 | hashlib SHA-256 + 盐 | hashlib SHA-256 + 盐 | 一致 |
| 鉴权 | 内存 Token 字典 | 内存 Token 字典（24h过期） | 一致，且已实现 Token 过期清理 |
| 工厂模式 | create_app() | create_app() 工厂函数 | 已实现 |
| 部署 | python app.py | python app.py / PyInstaller 打包 / PythonAnywhere | 扩展了打包和云部署 |
| 分页工具 | 未设计 | paginate() 通用函数 | 新增，消除重复代码 |
| 登出 | 未设计 | POST /api/user/logout | 新增 |

---

## 三、模块清单（实际文件路径）

| 模块名 | 文件路径 | 行数 | 职责 | 入口函数 |
|---|---|---|---|---|
| 配置中心 | `src/config.py` | 13 | 数据库/密钥/端口（环境变量驱动） | 无（被 import） |
| 数据持久层 | `src/db.py` | 195 | 双引擎 SQL 封装（SQLite/MySQL） | `Database.execute_*` |
| 应用工厂 | `src/app.py` | 72 | Flask 初始化 + Blueprint 注册 + 自动打开浏览器 | `create_app()` |
| SQLite 初始化 | `src/init_db_sqlite.py` | 157 | 建表 + 初始数据（管理员 + 分类） | `init_db()` |
| 鉴权装饰器 | `src/utils/auth.py` | 67 | Token 生成/过期/吊销/角色校验 | `@login_required` / `@roles_required` |
| 统一响应 | `src/utils/response.py` | 64 | 标准化 JSON + 通用分页函数 | `ok()` / `bad_request()` / `paginate()` |
| 用户模块 | `src/api/user_api.py` | 124 | 注册/登录/登出/资料 | `Blueprint('user_api')` |
| 商品模块 | `src/api/goods_api.py` | 236 | 商品 CRUD + 搜索 + 列表 + 我的商品 | `Blueprint('goods_api')` |
| 分类模块 | `src/api/category_api.py` | 128 | 分类查询 + 增删改（管理员） | `Blueprint('category_api')` |
| 订单模块 | `src/api/order_api.py` | 200 | 下单/支付/发货/收货/取消 + 订单列表 | `Blueprint('order_api')` |
| 评论模块 | `src/api/comment_api.py` | 54 | 发表评论 + 评论列表 | `Blueprint('comment_api')` |
| 收藏关注 | `src/api/favorite_api.py` | 128 | 收藏/取消收藏/关注/取消关注/列表 | `Blueprint('favorite_api')` |
| 管理模块 | `src/api/admin_api.py` | 136 | 举报处理/用户管理/数据统计 | `Blueprint('admin_api')` |
| 举报模块 | `src/api/report_api.py` | 36 | 商品举报 + 重复举报校验 | `Blueprint('report_api')` |
| | | | | |
| **后端总计** | **14 个文件** | **1610** | | |
| | | | | |
| 全局样式 | `static/css/style.css` | ~700 | 所有页面组件样式 | 无 |
| 前端工具库 | `static/js/app.js` | ~200 | API 封装 + Token 管理 | `request()` / `getToken()` / `updateNav()` |
| 首页 | `static/index.html` | ~300 | 商品网格 + 分类筛选 + 搜索 | |
| 登录页 | `static/login.html` | ~200 | 登录/注册双Tab | |
| 商品详情 | `static/detail.html` | ~350 | 商品详情 + 购买 + 收藏 + 评论 | |
| 发布商品 | `static/publish.html` | ~200 | 发布表单 | |
| 个人中心 | `static/profile.html` | ~400 | 6个子页面Tab | |
| 管理后台 | `static/admin.html` | ~400 | 统计 + 举报 + 用户 + 分类 | |
| | | | | |
| **前端总计** | **9 个文件** | **~2750** | | |

---

## 四、关键设计决策（Why 文档）

### 4.1 为什么用 Blueprint 而不是函数式注册？
Flask Blueprint 支持 `url_prefix` 隔离（如 `/api/user`），每个模块独立文件，8 个 API 模块可并行开发，互不干扰。如果改用函数式在 `app.py` 中写所有路由，文件会膨胀到 1000+ 行不可维护。

### 4.2 为什么用 DictCursor（MySQL）/ row_factory（SQLite）而不是默认 Cursor？
默认 Cursor 返回 `list[tuple]`，字段顺序不清，代码中需要 `user[3]` 这种魔法数字。DictCursor 返回 `list[dict]`，代码写 `user["nickname"]`，自文档化且前后端 JSON 对齐。

### 4.3 为什么密码用 SHA-256 + 盐而不是 bcrypt？
bcrypt 需要编译 C 扩展（`pip install bcrypt`），Windows 上经常因缺少 C++ 编译工具而失败。SHA-256 是 Python 标准库自带，零依赖安装，对学生和打包部署都更友好。教学场景中 SHA-256 + 32 位盐已足够。

### 4.4 为什么 Token 存内存字典而不是 Redis？
教学简化——内存字典直观可调试，`print(TOKEN_STORE)` 即可看到所有在线用户。生产环境应改用 JWT 或 Redis。本实现已补充 24 小时过期机制和 `_clean_expired()` 自动清理，避免内存泄漏。

### 4.5 为什么 HTTP 状态码固定 200 而 code 字段区分业务状态？
教学简化——前端只需 `fetch().then(r => r.json())` 统一解析，不用区分 200/400/401/403 等 HTTP 状态码。响应体 `{"code":400,"msg":"参数错误"}` 中 `code` 字段才是业务状态。

### 4.6 为什么手动 conn.close() 而不用连接池？
教学场景并发量低（单用户演示），手动管理可让初学者看清数据库连接生命周期：`get_connection() → execute → close()`。连接池的 `pool.get()` / `conn.release()` 对初学者不透明。

### 4.7 为什么新增双引擎（SQLite/MySQL）而不是只支持 MySQL？
MySQL 需要额外安装和配置，打包成 exe 分发给别人时无法携带 MySQL。SQLite 是单文件数据库，零依赖，PyInstaller 打包后对方双击即可运行。通过 `DB_ENGINE` 环境变量一行切换，业务代码零改动。

### 4.8 为什么 pymysql 用延迟导入（`import pymysql` 写在函数内）？
打包成 exe 时 SQLite 模式不需要 pymysql，但 PyInstaller 会静态分析顶层 `import` 并尝试打包。延迟导入让 SQLite 打包版完全不依赖 pymysql，减小包体积，避免运行时缺少 DLL 报错。

### 4.9 为什么用 `paginate()` 通用函数而不是每个接口重复写分页？
REVIEW 阶段发现 7 个列表接口都有完全相同的分页逻辑（校验 page/limit → 计算 offset → count 查询 → list 查询），约 15 行/处。抽取为 `utils/response.py` 的 `paginate()` 函数，消除 ~100 行重复代码。

### 4.10 为什么用 `sys._MEIPASS` 适配 PyInstaller 打包？
PyInstaller 打包后，`__file__` 不再指向真实文件路径，静态资源被解压到临时目录 `sys._MEIPASS`。`_resolve_static_folder()` 函数自动判断运行环境，开发模式用源码目录，打包模式用临时目录。

---

## 五、与 SDD.md 的偏差清单

| 偏差项 | SDD 设计 | 实际实现 | 是否影响 P0 功能 |
|---|---|---|---|
| 双数据库引擎 | 仅 MySQL | 新增 SQLite 引擎，通过 `DB_ENGINE` 切换 | 不影响，增强可用性 |
| pymysql 顶层导入 | 顶层 `import pymysql` | 改为延迟导入（函数内 import） | 不影响，解决打包问题 |
| create_app 工厂模式 | 定义为工厂但实际未用 | 已实现 `create_app()` 工厂函数 | 符合设计 |
| generate_token 位置 | 定义在 auth.py | 已实现在 auth.py，user_api.py 调用 | 符合设计 |
| Token 过期机制 | 无过期（原始设计） | 已实现 24h 过期 + `_clean_expired()` | 增强安全性 |
| 登出接口 | 未设计 | 新增 `POST /api/user/logout` | 不影响，增强功能 |
| 分页工具函数 | 未设计 | 新增 `paginate()` 通用函数 | 消除重复代码 |
| N+1 分类查询 | 循环查子分类 | 已改为一次查 + Python 侧分组 | 优化性能 |
| 前端页面 | 未设计 | 新增 6 个 HTML 页面 + CSS + JS | 增强可用性 |
| DB_PASSWORD 为空报错 | 启动时检查 | 未检查，空密码直接连接 | 不影响（教学常见） |

---

## 六、可改进项（按 ROI 排序）

| 改进项 | 优先级 | 工作量 | 收益 |
|---|---|---|---|
| 改用 bcrypt 密码加密 | 高 | 0.5 天 | 抗暴力破解能力提升 |
| 改用 JWT 替代内存 Token | 中 | 1 天 | 支持分布式部署 + 无状态 |
| 引入数据库连接池（DBUtils） | 中 | 0.5 天 | 并发性能提升 5-10 倍 |
| 前端用 Vue 3 重构 | 低 | 3 天 | 组件化、响应式数据绑定 |
| 移动端适配（响应式） | 中 | 1 天 | 手机端友好 |
| 加单元测试（pytest） | 中 | 2 天 | 回归保障 |
| 站内私信/即时聊天 | 低 | 3 天 | 增强互动 |
| 图片上传（本地/OSS） | 中 | 1 天 | 替代图片链接 |

---

## 七、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-25 | 初稿（impl 阶段） | AI |
| v1.1 | 2026-06-26 | 更新：双引擎、前端页面、打包、云部署、修复 REVIEW 问题 | AI |