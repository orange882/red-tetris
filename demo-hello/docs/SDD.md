# hello-demo - 详细设计文档（SDD）

> 生成日期：2026-06-21
> 阶段：③ /sdd
> 上游：PRD.md + ARCH.md
> 下游：impl

---

## 一、模块清单

| ID | 名称 | 文件 | 行数 |
|---|---|---|---|
| M-001 | 主程序 | `src/app.py` | ~30 |

---

## 二、API-001 服务心跳

### 2.1 接口签名
```python
@app.route("/")
def home() -> Response
```

### 2.2 算法
```
直接返回固定 JSON
```

### 2.3 边界
- 无（GET 无入参）

---

## 三、API-002 计数器自增

### 3.1 接口签名
```python
@app.route("/api/hello")
def hello() -> Response
```

### 3.2 算法（中文伪代码）
```
1. conn = pymysql.connect(**DB_CONFIG)
2. try:
3.   cursor = conn.cursor()
4.   cursor.execute("CREATE TABLE IF NOT EXISTS counter ...")  # 自动建表
5.   cursor.execute("INSERT IGNORE INTO counter ...")           # 初始化一行
6.   cursor.execute("UPDATE counter SET visit_count = visit_count + 1 WHERE id=1")
7.   cursor.execute("SELECT visit_count FROM counter WHERE id=1")
8.   count = cursor.fetchone()[0]
9.   conn.commit()
10. finally:
11.   conn.close()
12. return {"code": 200, "data": {"visit_count": count}}
```

### 3.3 边界条件
- 第一次访问：表自动创建 + 初始化 visit_count=1
- 并发访问：本项目不考虑（教学场景单用户）
- MySQL 未启动：抛 pymysql.OperationalError，不捕获（让前端看到 500）

---

## 四、建表 SQL（自动建，无需 init_db.sql 手工执行）

```sql
CREATE TABLE IF NOT EXISTS counter (
    id INT PRIMARY KEY DEFAULT 1,
    visit_count INT NOT NULL DEFAULT 0
);
```

---

## 五、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-21 | 初稿 | AI-Tech-Lead |
