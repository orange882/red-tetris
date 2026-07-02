import hashlib
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "red_tetris.db")
PASSWORD_SALT = "red_tetris_2026_salt_key_32ch"


def get_sha256(password):
    return hashlib.sha256((password + PASSWORD_SALT).encode("utf-8")).hexdigest()


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS t_user (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        role_type INTEGER NOT NULL DEFAULT 2,
        status INTEGER NOT NULL DEFAULT 1,
        create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS t_score (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        score INTEGER NOT NULL,
        lines INTEGER NOT NULL DEFAULT 0,
        duration INTEGER NOT NULL DEFAULT 0,
        create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES t_user(id) ON DELETE CASCADE
    )
    """)

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_user_time ON t_score(user_id, create_time DESC)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_user_score ON t_score(user_id, score DESC)")

    cursor.execute("SELECT COUNT(*) as cnt FROM t_user WHERE username='admin'")
    if cursor.fetchone()["cnt"] == 0:
        admin_hash = get_sha256("admin123")
        cursor.execute(
            "INSERT INTO t_user (username, password, role_type) VALUES (?, ?, ?)",
            ("admin", admin_hash, 1)
        )
        print(f"[init] 管理员账号已创建: admin / admin123 (hash={admin_hash})")
    else:
        print("[init] 管理员账号已存在，跳过")

    conn.commit()
    conn.close()
    print(f"[init] 数据库初始化完成: {DB_PATH}")


if __name__ == "__main__":
    init_db()