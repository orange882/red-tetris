"""demo-hello —— AI-SDD 5 阶段工作流的极简范例
30 行核心代码：1 个 GET API，把数据库 visit_count + 1 后返回
"""
import pymysql
from flask import Flask, jsonify

app = Flask(__name__)

DB_CONFIG = {
    "host": "127.0.0.1", "port": 3306, "user": "root",
    "password": "",  # ⚠️ 改成你的 MySQL 密码
    "database": "hello_demo", "charset": "utf8mb4",
}


@app.route("/")
def home():
    return jsonify({
        "msg": "AI-SDD Demo Hello",
        "next": "GET /api/hello to count a visit",
    })


@app.route("/api/hello")
def hello():
    conn = pymysql.connect(**DB_CONFIG)
    try:
        with conn.cursor() as cur:
            cur.execute("""CREATE TABLE IF NOT EXISTS counter (
                id INT PRIMARY KEY DEFAULT 1,
                visit_count INT NOT NULL DEFAULT 0
            )""")
            cur.execute("INSERT IGNORE INTO counter (id, visit_count) VALUES (1, 0)")
            cur.execute("UPDATE counter SET visit_count = visit_count + 1 WHERE id = 1")
            cur.execute("SELECT visit_count FROM counter WHERE id = 1")
            count = cur.fetchone()[0]
        conn.commit()
    finally:
        conn.close()
    return jsonify({"code": 200, "msg": "hello", "data": {"visit_count": count}})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
