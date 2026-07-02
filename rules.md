---
name: rules
description: 项目级 AI 规则模板 —— 每个项目根目录一份，定义本项目的 AI 协作偏好
---

# 项目级 AI 规则（Project Rules）

> **位置**：每个项目根目录一份 `rules.md`
> **作用**：告诉 AI 「这个项目**怎么写代码**」，与宪法（写什么）和 Skill（怎么产出文档）配合
> **修改权限**：学生本人可改，但每次改动要 commit 并说明理由

---

## 一、命名规范（按本项目调整）

### 数据库
- 表名：`snake_case` + 业务前缀
  - 示例：`t_user` / `sys_user` / `student_info`
- 字段名：`snake_case`
- 索引名：`idx_<表>_<字段>` 或 `uk_<表>_<字段>`（唯一）
- 外键名：`fk_<子表>_<父表>`

### Python
- 文件名：`snake_case.py`
- 类名：`PascalCase`
- 函数/变量：`snake_case`
- 常量：`UPPER_SNAKE_CASE`
- 私有方法/变量：前缀 `_`（如 `_validate_input`）

### API 路径
- 全部小写，路径段用连字符 `-`
- 资源用复数：`/api/users` 而非 `/api/user`
- 操作动词放最后：`/api/users/{id}/activate` 而非 `/api/activate_user/{id}`

---

## 二、错误处理偏好

### 必须做
- ✅ 所有 DB 操作 `try/finally conn.close()`
- ✅ 业务异常捕获后返回 4xx（不要返回 5xx 让前端懵）
- ✅ 每个 except 块要 log 错误（`logger.error(...)`）
- ✅ 用户输入错误返回友好中文提示（不暴露技术细节）

### 禁止做
- ❌ 静默吞异常（`except: pass`）
- ❌ 把数据库异常信息直接返回给前端（如「Duplicate entry 'xxx' for key 'yyy'」）
- ❌ 用 `except Exception` 捕获所有异常而不区分

---

## 三、注释与文档

### 注释语言
- 中文注释（教学项目要求）
- 关键算法必须有 1-2 行说明

### 函数 docstring
- 所有 `def` 加一行说明：「做什么 / 入参 / 返回值」
- 示例：
```python
def calculate_score(answers: list) -> int:
    """根据答题列表计算总分
    入参：answers 是 list of bool（对/错）
    返回：int 总分（每题 1 分）
    """
```

### TODO 标记
- 不允许「裸 TODO」
- 必须写：`# TODO(优先级): 说明`
  - `# TODO(P1): 加批量导入接口`
  - `# TODO(P2): 重构成连接池`

---

## 四、测试覆盖偏好

### 必须测试
- ✅ 所有 P0 接口至少有 1 个正常 + 1 个异常用例
- ✅ 数据库约束（UNIQUE 索引、外键 CASCADE）必须有对应测试

### 可豁免
- 教学 demo 项目可不做边界值测试
- 单文件 < 100 行的工具可不单测

---

## 五、依赖管理

### 必须做
- ✅ 所有第三方库进 `requirements.txt`
- ✅ 用 `>=` 锁定主版本（避免破坏性升级）
- ✅ 装新包后立刻 `pip freeze > requirements.txt`

### 禁止做
- ❌ 在代码里写死版本号（如 `flask==3.0.1`），除非有兼容性 bug
- ❌ 用未在 requirements.txt 的库

---

## 六、Git 提交规范

### commit message 格式
```
{{emoji}} {{阶段}}：{{一句话描述}}

{{可选：详细说明}}
```

### 阶段 emoji 对照
| 阶段 | emoji |
|---|---|
| /init | 🎯 |
| /prd | 📋 |
| /hld | 🏗️ |
| /sdd | 📐 |
| /impl | 💻 |
| /review | 🔍 |
| /retro | 📚 |
| 修复 bug | 🐛 |
| 重构 | ♻️ |
| 文档 | 📝 |

### 示例
```bash
git commit -m "📋 /prd：完成图书管理系统 PRD"

git commit -m "💻 /impl：实现 8 个 API，quick_test 通过"

git commit -m "🐛 修复：SQL 注入风险（P0-001）"
```

---

## 七、本项目专属约定

> 在这里写本项目**独有**的规则，不要重复上面的通用规则

### 例如：项目名约定
- 本项目中文名：{{项目名}}
- 英文标识符：{{project_slug}}
- 包名 / 命名空间：{{package}}

### 例如：技术栈特殊约束
- 必须用 Flask 3.0+ 的新特性 `app.register_blueprint()`
- 数据库连接必须用 PyMySQL（不用 mysqlclient）

### 例如：业务规则
- 学生账号默认密码 = 学号（首期）
- 成绩不能为负，不能超过 100
- 公告置顶功能必须放在列表第一位

---

## 八、规则变更日志

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | {{日期}} | 初稿（基于 .trae/rules.md 模板） | {{学生名}} |
