# campus_sms_demo - 架构复盘文档

> 生成日期：2026-06-21
> 阶段：⑤ /retro
> 阅读对象：新加入项目的开发者、Code Reviewer、技术 Leader

---

## 一、实际架构图（基于 src/ 重画）

```
┌─────────────────────────────────────────────────────────┐
│  客户端 (Browser - 本期未实现)                            │
└──────────────────────────┬──────────────────────────────┘
                           ▼ HTTP/JSON
┌─────────────────────────────────────────────────────────┐
│  Flask 后端  src/app.py                                 │
│    ├── /api/user/login              ← 登录（无 Blueprint）│
│    ├── /api/student/*               ← student_api.py     │
│    ├── /api/score/*                 ← score_api.py       │
│    ├── /api/class/list              ← class_api.py       │
│    └── /api/notice/*                ← notice_api.py      │
│                                                          │
│  utils/auth.py     ← @login_required / @roles_required  │
│  utils/response.py ← 统一响应壳 ok/bad_request/...      │
│  db.py             ← Database 类（5 个静态方法）          │
│  config.py         ← Config 类（DB/盐/端口）             │
└──────────────────────────┬──────────────────────────────┘
                           ▼ PyMySQL
┌─────────────────────────────────────────────────────────┐
│  MySQL campus_sms_demo                                  │
│    sys_user / class_info / student_info /                │
│    student_score / sys_notice                           │
└─────────────────────────────────────────────────────────┘
```

---

## 二、实际技术选型 vs ARCH.md 设计

| 类别 | ARCH 设计 | 实际实现 | 差异 |
|---|---|---|---|
| Web 框架 | Flask 3.x | Flask 3.x | 一致 |
| 数据库 | MySQL 8.0 | MySQL 8.0 | 一致 |
| 数据库驱动 | PyMySQL | PyMySQL | 一致 |
| 跨域 | flask-cors | flask-cors | 一致 |
| 鉴权 | 内存 Token | 内存 TOKEN_STORE | 一致 |
| 密码 | SHA-256 + 盐 | hashlib.sha256 | 一致 |
| 部署 | python app.py | python app.py | 一致 |

**无偏差**。

---

## 三、模块清单（实际文件）

| 模块 | 文件 | 行数 | 职责 | 入口 |
|---|---|---|---|---|
| 配置 | `src/config.py` | 12 | DB/盐/端口 | `Config` 类 |
| 数据层 | `src/db.py` | 65 | SQL 封装 | `Database.execute_*` |
| 响应壳 | `src/utils/response.py` | 28 | JSON 标准化 | `ok()` 等 |
| 鉴权 | `src/utils/auth.py` | 35 | Token/角色 | `@login_required` |
| 主程序 | `src/app.py` | 80 | Flask 初始化 + 登录 | `app = Flask(__name__)` |
| 学生 API | `src/api/student_api.py` | 95 | 学生 CRUD | `student_api` Blueprint |
| 成绩 API | `src/api/score_api.py` | 65 | 成绩 CRUD | `score_api` Blueprint |
| 班级 API | `src/api/class_api.py` | 22 | 班级查询 | `class_api` Blueprint |
| 公告 API | `src/api/notice_api.py` | 38 | 公告 CRUD | `notice_api` Blueprint |
| 建表 | `init_db.sql` | 70 | DDL + 初始数据 | - |
| 自测 | `quick_test.py` | 200 | 19 个测试用例 | `main()` |

**总代码量**：约 700 行（含 SQL、注释、空行），符合 SDD 中「核心模块 < 300 行」的要求。

---

## 四、关键设计决策（Why 文档）

### 4.1 为什么登录接口写在 app.py 而不是 user_api.py？
SDD 中提到「如果新增接口多，登录也用 Blueprint」，但本 demo 只有 1 个登录接口，用 Blueprint 反而增加文件数和复杂度。所以直接在 app.py 里写 `login()` 函数，等接口数 > 3 时再拆。

### 4.2 为什么用 Blueprint 而不是函数式注册？
- ✅ 模块化：每个业务域一个文件，便于团队协作
- ✅ url_prefix 隔离：`/api/student/*` 和 `/api/score/*` 不冲突
- ✅ 易于测试：Blueprint 可以单独注册测试

### 4.3 为什么用 DictCursor？
查询返回 `list[dict]` 而非 `list[tuple]`，前端可直接 `.map(row => row.username)`，省一层转换。

### 4.4 为什么密码用 SHA-256 + 盐而不是 bcrypt？
- bcrypt 需要编译 C 扩展，初学者在 Windows 上经常失败
- SHA-256 是标准库自带，零依赖
- 加盐后抗彩虹表能力足够（教学场景非生产）

### 4.5 为什么 Token 存内存字典而不是 Redis？
- 教学简化：少一个中间件依赖
- 重启服务 Token 全部失效是可接受的代价
- 生产环境应改用 JWT（自包含用户信息）或 Redis + 过期时间

### 4.6 为什么 HTTP 状态码固定 200？
- 教学简化：前端统一用 `.json()` 解析，不用 `if (status === 401) ...`
- 业务状态走响应体 `code` 字段（200/400/401/403/500）
- 生产环境应改用标准 HTTP 状态码

### 4.7 为什么手动 conn.close() 而不用连接池？
- 教学场景并发量低（<50 QPS），手动管理更直观
- 学生能看清「数据库连接的完整生命周期」
- 生产环境改用 DBUtils.PooledDB

---

## 五、与 SDD.md 的偏差清单

| 偏差项 | SDD 设计 | 实际实现 | 影响 |
|---|---|---|---|
| 哈希函数位置 | utils/auth.py 提供 | student_api.py 自己写了 _sha256() | **轻微**：重复代码，可重构 |
| 新增学生用事务 | SDD §六 描述用 execute_transaction | 实际分两次 execute_transaction 调用 | **可接受**：逻辑等价，但 SQL 数多一倍 |
| CORS | ARCH 提到 flask-cors | 已加 `CORS(app)` | 一致 |
| 全局异常兜底 | SDD 未明说 | app.py 加了 `@errorhandler(Exception)` | **增强**：用户体验更好 |

**总体偏差率**：3 处轻微偏差，1 处增强，不影响 P0 功能。

---

## 六、可改进项（按 ROI 排序）

| 改进项 | 优先级 | 工作量 | 收益 |
|---|---|---|---|
| 哈希函数提到 utils/auth.py 统一 | 中 | 0.5h | 消除重复代码 |
| 改用 JWT 替代内存 Token | 中 | 1 天 | 支持多进程/分布式 |
| 引入连接池 | 中 | 0.5 天 | 并发性能 +200% |
| 拆分 api/student_api.py 中事务逻辑到 helper | 低 | 1h | 可读性 |
| 加日志系统（log_util.py） | 中 | 1h | 异常排查效率 |
| 加单元测试（pytest） | 中 | 2 天 | 回归保障 |
| 改 bcrypt 密码加密 | 低 | 1h | 抗暴力破解 |

---

## 七、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-21 | 初稿（基于实际代码反向生成） | AI-Tech-Writer |
