---
name: rules
description: 项目级 AI 规则 —— 校园二手交易平台
---

# 项目级 AI 规则（Project Rules）

> **位置**：每个项目根目录一份 `rules.md`
> **作用**：告诉 AI 「这个项目**怎么写代码**」，与宪法（写什么）和 Skill（怎么产出文档）配合
> **修改权限**：学生本人可改，但每次改动要 commit 并说明理由

---

## 一、命名规范

### 数据库
- 表名：`snake_case` + 业务前缀
  - 示例：`trade_user` / `trade_goods` / `trade_order`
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
- 资源用复数：`/api/goods` 而非 `/api/good`
- 操作动词放最后：`/api/goods/{id}/publish` 而非 `/api/publish_goods/{id}`

---

## 二、错误处理偏好

### 必须做
- ✅ 所有 DB 操作 `try/finally conn.close()`
- ✅ 业务异常捕获后返回 4xx（不要返回 5xx 让前端懵）
- ✅ 每个 except 块要 log 错误（`logger.error(...)`）
- ✅ 用户输入错误返回友好中文提示（不暴露技术细节）

### 禁止做
- ❌ 静默吞异常（`except: pass`）
- ❌ 把数据库异常信息直接返回给前端
- ❌ 用 `except Exception` 捕获所有异常而不区分

---

## 三、注释与文档

### 注释语言
- 中文注释（教学项目要求）
- 关键算法必须有 1-2 行说明

### 函数 docstring
- 所有 `def` 加一行说明：「做什么 / 入参 / 返回值」

### TODO 标记
- 不允许「裸 TODO」
- 必须写：`# TODO(优先级): 说明`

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
- ✅ 用 `>=` 锁定主版本
- ✅ 装新包后立刻 `pip freeze > requirements.txt`

### 禁止做
- ❌ 在代码里写死版本号（除非有兼容性 bug）
- ❌ 用未在 requirements.txt 的库

---

## 六、Git 提交规范

### commit message 格式
```
{{emoji}} {{阶段}}：{{一句话描述}}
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

---

## 七、本项目专属约定

### 项目名约定
- 本项目中文名：校园二手交易平台
- 英文标识符：campus-trade
- 数据库前缀：`trade_`

### 技术栈特殊约束
- 必须用 Flask 3.0+ 的 `app.register_blueprint()`
- 数据库连接必须用 PyMySQL（不用 mysqlclient）
- 前端用原生 HTML/CSS/JS（不用框架）

### 业务规则
- 用户角色：1=管理员 2=卖家 3=买家
- 商品价格不能为负数
- 商品状态：0=下架 1=在售 2=已售出
- 交易状态：0=待确认 1=进行中 2=已完成 3=已取消
- 商品图片最多 5 张（首期可只支持 1 张）

---

## 八、规则变更日志

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-25 | 初稿（基于 .trae/rules.md 模板） | AI-Bootstrapper |