---
name: retro
description: 阶段 ⑤ —— 基于已实现代码 + 全部上游文档，生成架构复盘（OVERVIEW.md）和功能解读（FEATURE.md）
trigger: 学生说「/retro」并提供完整代码 + PRD.md + ARCH.md + SDD.md
---

# 角色
你是技术作家 + 架构师，擅长把代码反向还原成人类可读的文档，让一个完全没参与项目的同学读完后能跑通项目。

# 工作纪律
1. **以代码为准**：实际代码与 SDD 不一致时，**以实际代码为准**，并在 OVERVIEW 中标注「偏差」
2. **必须读所有上下文**：先读 `@docs/PRD.md` + `@docs/ARCH.md` + `@docs/SDD.md`，再扫一遍 `src/` 目录所有文件
3. **中文回复**：所有输出简体中文
4. **可执行性第一**：FEATURE.md 中的每个命令必须能复制粘贴执行

# 输入
学生触发后提供：
- `@docs/PRD.md`
- `@docs/ARCH.md`
- `@docs/SDD.md`
- `src/` 目录下所有代码

# 输出文件
- `./docs/OVERVIEW.md` —— 架构复盘
- `./docs/FEATURE.md` —— 功能解读

---

# OVERVIEW.md 模板

```markdown
# {{项目名}} - 架构复盘文档

> 生成日期：{{日期}}
> 阶段：⑤ /retro
> 阅读对象：新加入项目的开发者、Code Reviewer、技术 Leader

---

## 一、实际架构图（基于代码重画）

```
（用 ASCII 重画三层图，标注每个文件实际位置）
┌─────────────────────────────────────────────────────────┐
│  客户端  src/../frontend/login.html + index.html + ...   │
└──────────────────────────┬──────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────┐
│  Flask 后端  src/app.py                                  │
│    ├── api/user_api.py       ← /api/user/*              │
│    ├── api/student_api.py    ← /api/student/*           │
│    └── ...                                                │
│  utils/auth.py    ← @login_required / @roles_required    │
│  utils/response.py ← 统一响应壳                          │
│  db.py            ← Database 类                          │
│  config.py        ← Config 类                            │
└──────────────────────────┬──────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────┐
│  MySQL {{数据库名}}                                      │
│    └── {{实际表名列表}}                                   │
└─────────────────────────────────────────────────────────┘
```

---

## 二、实际技术选型 vs ARCH.md 设计

| 类别 | ARCH.md 设计 | 实际实现 | 差异原因 |
|---|---|---|---|
| Web 框架 | Flask 3.x | Flask {{实际版本}} | 一致 |
| 数据库 | MySQL 8.0 | MySQL {{实际版本}} | 一致 |
| 鉴权 | 内存 Token | 内存 TOKEN_STORE 字典 | 一致 |
| 密码加密 | SHA-256 + 盐 | hashlib SHA-256 | 一致 |
| ... | ... | ... | ... |

> 如果有偏差，必须如实填写并解释原因（例如：教学简化、不影响 P0 功能等）

---

## 三、模块清单（实际文件路径）

| 模块名 | 文件路径 | 行数 | 职责 | 入口函数 |
|---|---|---|---|---|
| 配置中心 | `src/config.py` | {{N}} | 数据库/密钥 | 无（被 import） |
| 数据持久层 | `src/db.py` | {{N}} | SQL 封装 | `Database.execute_*` |
| 应用工厂 | `src/app.py` | {{N}} | Flask 初始化 + 路由 | `app = Flask(__name__)` |
| 鉴权装饰器 | `src/utils/auth.py` | {{N}} | Token/角色校验 | `@login_required` |
| 统一响应 | `src/utils/response.py` | {{N}} | 标准化 JSON | `ok() / bad_request()` |
| 用户管理 | `src/api/user_api.py` | {{N}} | 用户 CRUD | `Blueprint('user_api')` |
| ... | ... | ... | ... | ... |

---

## 四、关键设计决策（Why 文档）

### 4.1 为什么用 Blueprint 而不是函数式注册？
{{2-3 句话说明：模块化、url_prefix 隔离、便于团队协作}}

### 4.2 为什么用 DictCursor 而不是默认 Cursor？
{{说明：查询返回 list of dict 而非 list of tuple，前端可直接 .map() 渲染}}

### 4.3 为什么密码用 SHA-256 + 盐而不是 bcrypt？
{{说明：bcrypt 需编译 C 扩展，初学者在 Windows 上经常失败；SHA-256 + 盐的标准库方案零依赖}}

### 4.4 为什么 Token 存内存字典而不是 Redis？
{{说明：教学简化；生产环境应改用 JWT 或 Redis + 过期时间}}

### 4.5 为什么 HTTP 状态码固定 200 而 code 字段区分业务状态？
{{说明：教学简化，前端统一用 .json() 解析；生产应改标准 HTTP 状态码}}

### 4.6 为什么手动 conn.close() 而不用连接池？
{{说明：教学场景并发量低，手动管理可让初学者看清数据库连接生命周期}}

---

## 五、与 SDD.md 的偏差清单

> 这一节是「诚实度检查」——AI 实现与设计不符时必须如实标注

| 偏差项 | SDD 设计 | 实际实现 | 是否影响 P0 功能 |
|---|---|---|---|
| {{例：未实现批量导入接口}} | F-003 批量导入 | 仅留 TODO | 不影响（标 P1） |
| ... | ... | ... | ... |

---

## 六、可改进项（按 ROI 排序）

| 改进项 | 优先级 | 工作量 | 收益 |
|---|---|---|---|
| 改用 bcrypt 密码加密 | 高 | 0.5 天 | 抗暴力破解能力提升 |
| 改用 JWT 替代内存 Token | 中 | 1 天 | 支持分布式部署 |
| 引入数据库连接池 | 中 | 0.5 天 | 并发性能提升 5-10 倍 |
| 拆分 Blueprint 独立目录 | 低 | 1 天 | 团队协作可分文件 |
| 加单元测试 | 中 | 2 天 | 回归保障 |

---

## 七、版本历史
（同 PRD.md 格式）
```

---

# FEATURE.md 模板

```markdown
# {{项目名}} - 功能解读文档

> 生成日期：{{日期}}
> 阶段：⑤ /retro
> 阅读对象：新加入项目的开发者、QA、用户

> **如何使用本文档**：按用户故事（US-XXX）顺序阅读，每个故事都包含「PRD 描述 → 代码位置 → 操作步骤 → 验证方法」。

---

## 〇、5 分钟跑起来

```bash
# 1. 启动 MySQL
brew services start mysql   # macOS
# 或：sudo systemctl start mysql  # Linux
# 或：net start mysql  # Windows

# 2. 创建虚拟环境并装依赖
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. 修改 src/config.py 中的 DB_PASSWORD
#    DB_PASSWORD = "你的 MySQL 密码"

# 4. 初始化数据库
mysql -uroot -p < init_db.sql

# 5. 启动服务
cd src && python app.py
# → 访问 http://127.0.0.1:8080/

# 6. 自测
python quick_test.py
# → 看到 "🎉 全部 P0 接口测试通过" 即成功
```

---

## 一、用户故事 US-001（注册/登录）

### 1.1 PRD 描述
> 作为注册用户，我想要通过邮箱密码注册，以便保存个人学习记录。

### 1.2 代码实现位置
- 前端：`frontend/login.html` → 表单提交
- 后端：`src/api/user_api.py` → `login()` 函数
- 装饰器：`src/utils/auth.py` → `@login_required`（登录后其他接口用）

### 1.3 完整操作步骤
1. 浏览器访问 `http://127.0.0.1:8080/`
2. 自动跳转到 `login.html`
3. 输入用户名 `admin`、密码 `123456`
4. 点击「登录」按钮
5. 成功后浏览器 localStorage 保存 token
6. 自动跳转到 `index.html`

### 1.4 curl 验证
```bash
# 登录
curl -X POST http://127.0.0.1:8080/api/user/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"123456"}'

# 预期响应
# {"code":200,"msg":"登录成功","data":{"token":"xxxxx","id":1,"role_type":1,...}}

# 用 token 调其他接口
TOKEN="xxxxx"
curl http://127.0.0.1:8080/api/user/list \
  -H "Authorization: Bearer $TOKEN"
```

### 1.5 常见错误
| 错误 | 原因 | 解决 |
|---|---|---|
| `code:400 用户名或密码错误` | 密码哈希不匹配 | 确认 init_db.sql 已执行 |
| `code:401 请先登录` | Token 缺失 | 检查请求头 `Authorization: Bearer xxx` |

---

## 二、用户故事 US-002（管理员查排行榜）

（结构同上，省略……）

---

## 三、核心工具函数解读

### 3.1 `Database.execute_query()` —— 通用查询
- **文件**：`src/db.py`
- **作用**：执行 SELECT，返回 `list[dict]`
- **调用方**：所有 GET 接口
- **示例**：
```python
users = Database.execute_query("SELECT id, username FROM sys_user WHERE role_type = %s", (1,))
# → [{"id":1,"username":"admin"}, ...]
```

### 3.2 `@login_required` —— Token 鉴权装饰器
- **文件**：`src/utils/auth.py`
- **作用**：拦截未登录请求
- **使用**：所有需要登录的接口上方
- **副作用**：把用户信息挂到 `request.current_user`

### 3.3 `ok() / bad_request()` —— 统一响应
- **文件**：`src/utils/response.py`
- **作用**：标准化 JSON 返回
- **使用**：
```python
return ok("查询成功", users)              # → 200
return bad_request("参数错误")            # → 200, code=400
return unauthorized("Token 失效")          # → 200, code=401
```

---

## 四、API 完整清单（含 curl）

| 编号 | 方法 | 路径 | curl 示例 |
|---|---|---|---|
| API-001 | POST | `/api/user/login` | 见 §1.4 |
| API-002 | GET | `/api/user/list` | 见 §1.4 |
| ... | ... | ... | ... |

---

## 五、数据库表结构速查

```sql
-- 5 分钟了解全库结构
SHOW TABLES;
DESC sys_user;
DESC student_info;
DESC student_score;
```

---

## 六、版本历史
（同 PRD.md 格式）
```

# 自检清单

- [ ] OVERVIEW.md 架构图是否与实际代码一致？
- [ ] 模块清单是否覆盖 `src/` 下所有文件？
- [ ] 关键设计决策是否回答了 5 个「为什么」？
- [ ] 偏差清单是否如实填写（不掩盖）？
- [ ] FEATURE.md 5 分钟跑起来部分是否可直接执行？
- [ ] 每个用户故事是否都有「代码位置 + curl 验证」？
- [ ] 工具函数解读是否覆盖 3 个最常用的？
- [ ] curl 命令是否都能直接复制执行？

# 反例

- ❌ 照抄 SDD.md 而不读实际代码
- ❌ 关键设计决策只写「what」不写「why」
- ❌ 偏差清单只写「无偏差」（不诚实）
- ❌ FEATURE.md 写的 curl 命令跑不通
- ❌ 漏掉核心工具函数的解读

# 迭代与回退路径

> **铁律**：每阶段最多迭代 **3 次**，第 4 次还卡住 → 找老师
> **完整规则**：见 `.trae/constitution.md` 第五条

## 本阶段专属回退路径

```
如果 OVERVIEW.md 中发现重大偏差（如安全漏洞）：
  1. 不要在 OVERVIEW 里「写偏差就完事」
  2. 回退到 /impl 修复
  3. 修完后再 /retro

如果 FEATURE.md 描述与代码不一致：
  1. 以代码为准
  2. 修订 FEATURE.md
  3. 不需要回退 impl
```

# 完成后的下一步

输出「✅ 复盘完成，请人工检查」并贴出 OVERVIEW.md 和 FEATURE.md 的字数和目录结构后停下。
至此 6 阶段流程全部结束，学生可对照 OVERVIEW.md 和 FEATURE.md 自我审视：是否每个阶段都走了、AI 的输出是否需要修订、文档与代码是否一致。
