# hello-demo - 功能解读文档

> 生成日期：2026-06-21
> 阶段：⑤ /retro
> 阅读对象：新同学

---

## 〇、3 分钟跑起来

```bash
# 1. 装依赖
pip install -r requirements.txt

# 2. 编辑 src/app.py，把 DB_CONFIG["password"] 改成你的 MySQL 密码

# 3. 启动 MySQL
brew services start mysql

# 4. 建库
mysql -uroot -p < init_db.sql

# 5. 启动服务
cd src && python app.py

# 6. 访问
# 浏览器：http://127.0.0.1:5000/  （看到欢迎页）
# 浏览器：http://127.0.0.1:5000/api/hello  （看到 visit_count）
```

---

## 一、用户故事 US-001（计数器自增）

### 1.1 PRD 描述
> 作为访客，我想要通过访问 `/api/hello` 让一个计数器加 1，以便验证服务端能否持久化数据。

### 1.2 代码位置
- 文件：`src/app.py` 的 `hello()` 函数（约第 27 行）
- 数据库：`hello_demo.counter` 表

### 1.3 完整操作步骤
1. 浏览器访问 `http://127.0.0.1:5000/api/hello`
2. 看到 `{"code":200, "msg":"hello", "data":{"visit_count": 1}}`
3. 刷新页面，看到 `visit_count` +1
4. 再刷新，再 +1

### 1.4 curl 验证
```bash
# 第一次
curl http://127.0.0.1:5000/api/hello
# → {"code":200,"msg":"hello","data":{"visit_count":1}}

# 第二次
curl http://127.0.0.1:5000/api/hello
# → {"code":200,"msg":"hello","data":{"visit_count":2}}

# 第十次
curl http://127.0.0.1:5000/api/hello
# → {"code":200,"msg":"hello","data":{"visit_count":10}}
```

### 1.5 内部机制（30 秒看懂）
```python
# 伪代码翻译
conn = 连接 MySQL
cur = conn.cursor()
cur.execute("建表（如果不存在）")
cur.execute("插一行（如果不存在）")
cur.execute("计数 +1")
cur.execute("读出新值")
conn.commit()      # 写入磁盘
conn.close()       # 关连接
return 给前端
```

---

## 二、用户故事 US-002（服务心跳）

### 2.1 代码位置
- 文件：`src/app.py` 的 `home()` 函数（约第 17 行）

### 2.2 curl 验证
```bash
curl http://127.0.0.1:5000/
# → {"msg":"AI-SSD Demo Hello","next":"GET /api/hello to count a visit"}
```

---

## 三、核心代码逐行解读

### 3.1 `src/app.py` 完整 30 行
```python
import pymysql                                    # 1: MySQL 驱动
from flask import Flask, jsonify                  # 2: Flask 框架

app = Flask(__name__)                             # 4: 创建 Flask 实例

DB_CONFIG = {                                     # 6-11: 数据库连接参数
    "host": "127.0.0.1",                          # 7: 本机 MySQL
    "port": 3306,                                  # 8: MySQL 默认端口
    "user": "root",                                # 9: 管理员账号
    "password": "",                                # 10: ⚠️ 学生必须改
    "database": "hello_demo",                      # 11: 数据库名
    "charset": "utf8mb4",
}

@app.route("/")                                    # 14: 注册路由
def home():                                         # 15: 服务心跳
    return jsonify({...})                          # 16: 返回固定 JSON

@app.route("/api/hello")                           # 20: 注册第二个路由
def hello():                                        # 21: 计数器自增
    conn = pymysql.connect(**DB_CONFIG)            # 22: 建连接
    try:                                            # 23: 用 try 保底
        with conn.cursor() as cur:                  # 24: 创建游标
            cur.execute("CREATE TABLE...")          # 25: 自动建表
            cur.execute("INSERT IGNORE...")         # 26: 初始化一行
            cur.execute("UPDATE counter...")        # 27: +1
            cur.execute("SELECT visit_count...")    # 28: 读新值
            count = cur.fetchone()[0]              # 29: 拿到结果
        conn.commit()                              # 31: 写入磁盘
    finally:                                        # 32: 异常也执行
        conn.close()                                # 33: 关连接
    return jsonify({"code": 200, ...})              # 34: 返回给前端

if __name__ == "__main__":                         # 36: 直接启动
    app.run(host="0.0.0.0", port=5000, debug=True) # 37: 监听 5000 端口
```

---

## 四、常见错误速查

| 错误 | 原因 | 解决 |
|---|---|---|
| `ModuleNotFoundError: No module named 'flask'` | 未装依赖 | `pip install -r requirements.txt` |
| `pymysql.err.OperationalError: (1045, ...)` | MySQL 密码错 | 改 `DB_CONFIG["password"]` |
| `Unknown database 'hello_demo'` | 未建库 | `mysql -uroot -p < init_db.sql` |
| `visit_count` 不递增 | 浏览器缓存 | 改用 curl 或加 `?t=时间戳` |
| `Connection refused` | MySQL 未启动 | `brew services start mysql` |

---

## 五、下一步学习

完成本项目后，建议：
1. **加用户系统**：把单一计数器变成「每个用户一个计数器」
2. **加前端**：用浏览器 fetch 调 `/api/hello` 显示在页面上
3. **学 demo-campus-sms**：8 个 API 的真实业务项目

---

## 六、版本历史

| 版本 | 日期 | 变更 | 作者 |
|---|---|---|---|
| v1.0 | 2026-06-21 | 初稿 | AI-Tech-Writer |
