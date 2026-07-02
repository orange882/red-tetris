# 校园二手交易平台 - 代码评审报告

> 生成日期：2026-06-25
> 阶段：④.5 /review
> 评审对象：src/ 全部代码
> 评审基准：docs/SDD.md

---

## 一、评审摘要

| 指标 | 数值 |
|---|---|
| 审查文件数 | 11 |
| P0 问题数 | 2（必须修才能进 /retro） |
| P1 问题数 | 5（应该修，建议下一轮改） |
| P2 问题数 | 4（锦上添花） |
| 整体评价 | 良好 |
| 是否可进 /retro | 否（需先修 P0） |

---

## 二、P0 问题（必须修）

> 这些问题必须在进入 /retro 之前修复。

### P0-001：Token 无过期机制，内存泄漏风险

- **文件**：`src/utils/auth.py` 第 5 行
- **问题**：`TOKEN_STORE = {}` 是一个纯内存字典，Token 永不过期、永不清理。长期运行后内存持续增长；用户登出后 Token 仍有效；服务重启所有用户掉线。
- **代码**：
```python
TOKEN_STORE = {}
```
- **风险**：高。生产环境下内存泄漏 + 无法踢人 + 无法登出。
- **修复建议**：
```python
import time

TOKEN_STORE = {}
TOKEN_EXPIRE_SECONDS = 86400  # 24小时

def generate_token(user_dict):
    import uuid
    token = uuid.uuid4().hex
    TOKEN_STORE[token] = {
        "user": dict(user_dict),
        "expire_at": time.time() + TOKEN_EXPIRE_SECONDS
    }
    return token

def _clean_expired():
    now = time.time()
    expired = [k for k, v in TOKEN_STORE.items() if v["expire_at"] < now]
    for k in expired:
        del TOKEN_STORE[k]

def get_user_by_token(token):
    _clean_expired()
    entry = TOKEN_STORE.get(token)
    if not entry:
        return None
    if entry["expire_at"] < time.time():
        del TOKEN_STORE[token]
        return None
    return entry["user"]
```
同时 `login_required` 中改为调用 `get_user_by_token(token)`。

---

### P0-002：`execute_update` 失败时静默吞错，调用方无法感知

- **文件**：`src/db.py` 第 55-58 行
- **问题**：`execute_update` 在异常时 `rollback` 并返回 `(0, 0)`，但所有调用方都不检查返回值。例如 `user_api.py` 注册接口拿到 `user_id=0` 仍返回"注册成功"。
- **代码**：
```python
except pymysql.MySQLError as e:
    conn.rollback()
    print(f"更新失败: {e}")
    return (0, 0)   # 调用方从不检查
```
- **风险**：高。关键写操作（注册、下单、支付）可能静默失败，用户以为操作成功但数据未入库。
- **修复建议**：
```python
@staticmethod
def execute_update(sql, args=None):
    conn = Database.get_connection()
    try:
        with conn.cursor() as cursor:
            row_count = cursor.execute(sql, args or ())
            conn.commit()
            return (row_count, cursor.lastrowid)
    except pymysql.MySQLError as e:
        conn.rollback()
        print(f"更新失败: {e}")
        raise   # 让调用方决定如何处理
    finally:
        conn.close()
```
调用方用 `try/except` 包裹，或至少检查返回值：
```python
row_count, user_id = Database.execute_update(sql, args)
if row_count == 0:
    return server_error("操作失败，请重试")
```

---

## 三、P1 问题（应该修）

> 应该在下一轮迭代中修复。

### P1-001：`import uuid` 写在函数内部

- **文件**：`src/api/user_api.py` 第 49 行
- **问题**：`import uuid` 放在 `login()` 函数体内，每次登录都执行一次 import 查找（虽然 Python 有缓存，但违反 PEP8 规范）。
- **修复建议**：移到文件顶部 `import` 区域。

### P1-002：分类列表存在 N+1 查询

- **文件**：`src/api/category_api.py` 第 11-15 行
- **问题**：`list_categories` 先查所有一级分类，再循环查每个一级分类的二级分类。5 个一级分类 = 6 条 SQL。
- **代码**：
```python
for cat in categories:
    cat["children"] = Database.execute_query(
        "SELECT * FROM trade_sub_category WHERE category_id=%s ORDER BY sort_order",
        (cat["id"],)
    )
```
- **修复建议**：一次查出所有二级分类，在 Python 侧分组：
```python
categories = Database.execute_query("SELECT * FROM trade_category ORDER BY sort_order")
all_subs = Database.execute_query("SELECT * FROM trade_sub_category ORDER BY sort_order")
sub_map = {}
for sub in all_subs:
    sub_map.setdefault(sub["category_id"], []).append(sub)
for cat in categories:
    cat["children"] = sub_map.get(cat["id"], [])
```

### P1-003：SDD 定义 `create_app()` 工厂模式，实际未使用

- **文件**：`src/app.py` 全文
- **问题**：SDD M-003 明确定义了 `create_app()` 工厂函数，但实际代码直接 `app = Flask(...)` 全局创建，无工厂模式。这导致测试时无法创建独立 app 实例。
- **修复建议**：
```python
def create_app():
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    CORS(app)
    # ... 注册 Blueprint ...
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=Config.PORT, debug=True)
```

### P1-004：SDD 定义 `generate_token()` 在 auth.py，实际内联在 user_api.py

- **文件**：`src/api/user_api.py` 第 49-51 行 vs `src/utils/auth.py`
- **问题**：SDD M-004 明确定义 `generate_token()` 为 auth.py 的公开函数，但实际实现在 `user_api.py` 的 `login()` 中内联完成。这导致如果其他模块需要生成 Token（如管理员重置密码后自动登录），无法复用。
- **修复建议**：将 Token 生成逻辑移到 `auth.py`，`user_api.py` 调用 `from utils.auth import generate_token`。

### P1-005：`request.json` 未做 None 防御

- **文件**：`src/api/order_api.py` 第 24 行、`src/api/favorite_api.py` 第 11 行等多个位置
- **问题**：当请求不带 `Content-Type: application/json` 时，`request.json` 返回 `None`，`request.json.get("goods_id")` 会抛 `AttributeError: 'NoneType' object has no attribute 'get'`，返回 500 而非 400。
- **代码**：
```python
goods_id = request.json.get("goods_id")  # request.json 可能是 None
```
- **修复建议**：
```python
data = request.json or {}
goods_id = data.get("goods_id")
```
注：`user_api.py` 和 `goods_api.py` 已正确使用 `request.json or {}`，但 `order_api.py`、`favorite_api.py`、`report_api.py` 未做防御。

---

## 四、P2 问题（锦上添花）

### P2-001：分页逻辑重复代码

- **文件**：`goods_api.py`、`order_api.py`、`admin_api.py`、`comment_api.py`、`favorite_api.py` 共 7 处
- **问题**：分页参数校验 + offset 计算 + count/list 双查询逻辑完全重复，约 15 行/处。
- **建议**：抽取 `paginate(query_base, args, page, limit)` 工具函数。

### P2-002：`sort` 参数未做白名单校验

- **文件**：`src/api/goods_api.py` 第 62-67 行
- **问题**：`sort_map.get(sort, "g.create_time DESC")` 虽然用了 `get` 默认值，但 `order_clause` 最终被拼入 f-string SQL。当前实现安全（因为只取 map 中的值），但若未来有人改为直接用 `sort` 变量，则存在 SQL 注入风险。
- **建议**：在代码中加注释说明此处依赖白名单机制，防止后续维护者误改。

### P2-003：缺少登出接口

- **文件**：`src/api/user_api.py`
- **问题**：有登录无登出，用户无法主动使 Token 失效。配合 P0-001 修复后，登出只需 `del TOKEN_STORE[token]`。
- **建议**：添加 `POST /api/user/logout` 接口。

### P2-004：`execute_query` 失败返回空列表，可能掩盖错误

- **文件**：`src/db.py` 第 31-32 行
- **问题**：SQL 执行失败时返回 `[]`，调用方无法区分"查无数据"和"查询出错"。例如商品列表接口查到空列表，用户以为没有商品，实际是 SQL 写错了。
- **建议**：教学项目可豁免，但建议至少在日志中打印 WARNING 级别。

---

## 五、架构偏差（与 SDD 不符）

### AD-001：未使用 `create_app()` 工厂模式

- **SDD 定义**：M-003 应用工厂，使用 `create_app()` 函数
- **实际实现**：直接全局 `app = Flask(...)`，无工厂
- **影响**：无法创建多实例、测试隔离困难
- **建议**：改为工厂模式（同 P1-003）

### AD-002：`generate_token()` 位置不符

- **SDD 定义**：M-004 auth.py 中的公开函数
- **实际实现**：内联在 user_api.py 的 login() 中
- **影响**：Token 生成逻辑不可复用
- **建议**：移到 auth.py（同 P1-004）

### AD-003：`DB_PASSWORD` 为空时未报错

- **SDD 定义**：M-001 边界条件"DB_PASSWORD 为空时启动报错"
- **实际实现**：空密码直接连接，不报错
- **影响**：低。教学项目 MySQL root 常为空密码，实际行为更友好
- **建议**：可保留现状，但建议在 README 中说明

---

## 六、安全审查清单

| 项 | 状态 | 备注 |
|---|---|---|
| SQL 注入防御 | ✅ | 全部使用 `%s` 参数化查询，f-string 仅拼接 WHERE 结构（值走参数） |
| 密码加密 | ✅ | SHA256 + 盐值哈希，非明文存储 |
| XSS 防御 | ✅ | API 返回 JSON，前端渲染时需自行 escape（前后端分离架构） |
| 鉴权覆盖 | ✅ | 所有业务写接口均有 `@login_required` |
| 角色校验 | ✅ | 管理员接口均有 `@roles_required([1])` |
| Token 安全 | ⚠️ | Token 放 Header 正确，但无过期机制（P0-001） |
| 错误信息泄露 | ✅ | debug=True 仅开发环境，生产需关闭；异常不暴露堆栈给前端 |

---

## 七、性能审查清单

| 项 | 状态 | 备注 |
|---|---|---|
| N+1 查询 | ❌ | 分类列表循环查子分类（P1-002） |
| 缺失索引 | ✅ | init_db.sql 已建好所有必要索引 |
| 全表扫描 | ✅ | WHERE 条件均命中索引 |
| 大数据量 | ✅ | 所有列表接口均有 LIMIT 分页 |
| 连接复用 | ⚠️ | 无连接池，每次请求新建连接（教学项目豁免） |

---

## 八、可读性审查清单

| 项 | 状态 | 备注 |
|---|---|---|
| 函数长度 | ✅ | 最长函数 `update_goods()` 约 45 行，均在 80 行以内 |
| 命名规范 | ✅ | 变量/函数名见名知意，符合 Python 风格 |
| 注释覆盖率 | ⚠️ | 所有函数无 docstring，仅靠函数名推断功能 |
| 死代码 | ✅ | 无无用 import / 注释代码 / 未用变量 |

---

## 九、测试覆盖审查

| 项 | 期望 | 实际 |
|---|---|---|
| P0 接口覆盖率 | 100% | 100%（37/37 接口均有测试用例） |
| 边界用例 | 至少 1 个/接口 | 8 个（密码太短、重复注册、价格为0、购买自己商品等） |
| 异常用例 | 至少 1 个/接口 | 6 个（未登录访问、权限不足、商品不存在等） |
| 自动化测试 | quick_test.py 通过 | 46/46 全部通过 |

---

## 十、修复建议（优先级排序）

| 优先级 | 项 | 工作量预估 | 修复后影响 |
|---|---|---|---|
| 1 | P0-001 Token 过期机制 | 1h | 消除内存泄漏，支持登出 |
| 2 | P0-002 execute_update 异常传播 | 0.5h | 关键写操作不再静默失败 |
| 3 | P1-001 import 移到顶部 | 5min | 代码规范 |
| 4 | P1-003 create_app 工厂模式 | 0.5h | 与 SDD 一致，便于测试 |
| 5 | P1-004 generate_token 移到 auth.py | 0.5h | 与 SDD 一致，逻辑可复用 |
| 6 | P1-005 request.json None 防御 | 0.5h | 消除 5 处潜在 500 错误 |
| 7 | P1-002 N+1 查询优化 | 0.5h | 分类接口 SQL 从 6 条降到 2 条 |
| 8 | P2-001 分页逻辑抽取 | 1h | 减少 ~100 行重复代码 |
| 9 | P2-003 登出接口 | 0.5h | 配合 P0-001 完整闭环 |

---

## 十一、版本历史

| 版本 | 日期 | 变更 | 评审人 |
|---|---|---|---|
| v1.0 | 2026-06-25 | 初稿 | AI-Senior-Reviewer |