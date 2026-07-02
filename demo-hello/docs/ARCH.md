# hello-demo - 系统架构设计文档（HLD）

> 生成日期：2026-06-21
> 阶段：② /hld
> 上游：PRD.md
> 下游：SDD.md + TEST.md

---

## 一、技术选型

| 类别 | 选定方案 | 选定理由 |
|---|---|---|
| 后端 | Python 3.10+ | 学生已有基础 |
| 框架 | Flask 3.x | 极简，单文件可启动 |
| 数据库 | MySQL 8.0 | 教学统一 |
| 驱动 | PyMySQL | 标准库级简洁 |

> 30 行代码项目，**不需要架构图、模块划分、Blueprint**。

---

## 二、接口契约清单

| 编号 | 方法 | 路径 | 入参 | 出参 |
|---|---|---|---|---|
| API-001 | GET | `/` | 无 | `{"msg": "...", "next": "..."}` |
| API-002 | GET | `/api/hello` | 无 | `{"code": 200, "msg": "hello", "data": {"visit_count": N}}` |

统一响应：`{"code": 200, "msg": "...", "data": {...}}`

---

## 三、数据模型

### counter 表
| 字段 | 类型 | 约束 | 含义 |
|---|---|---|---|
| id | INT | PK DEFAULT 1 | 固定为 1（只有一行） |
| visit_count | INT | NOT NULL DEFAULT 0 | 访问次数 |

---

## 四、本地开发流程

```bash
pip install -r requirements.txt
mysql -uroot -p < init_db.sql
cd src && python app.py
# → 浏览器访问 http://127.0.0.1:5000/
```

---

## 五、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-21 | 初稿 | AI-Architect |
