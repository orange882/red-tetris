import sqlite3
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from src.config import Config

DB_PATH = Config.DB_SQLITE_PATH

SALT = "campus_trade_2026_salt_key_32chars!!"


def get_sha256(password):
    return hashlib.sha256((password + SALT).encode("utf-8")).hexdigest()


def init():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"已删除旧数据库: {DB_PATH}")

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")

    conn.executescript("""
        CREATE TABLE trade_user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            nickname TEXT DEFAULT '',
            avatar TEXT DEFAULT '',
            phone TEXT DEFAULT '',
            role_type INTEGER NOT NULL DEFAULT 2,
            status INTEGER NOT NULL DEFAULT 1,
            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE trade_category (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            sort_order INTEGER DEFAULT 0
        );

        CREATE TABLE trade_sub_category (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            sort_order INTEGER DEFAULT 0,
            FOREIGN KEY (category_id) REFERENCES trade_category(id) ON DELETE CASCADE
        );

        CREATE TABLE trade_goods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            seller_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            original_price REAL DEFAULT 0,
            sub_category_id INTEGER NOT NULL,
            images TEXT DEFAULT '',
            status INTEGER NOT NULL DEFAULT 1,
            view_count INTEGER DEFAULT 0,
            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (seller_id) REFERENCES trade_user(id) ON DELETE CASCADE,
            FOREIGN KEY (sub_category_id) REFERENCES trade_sub_category(id) ON DELETE RESTRICT
        );

        CREATE TABLE trade_order (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_no TEXT NOT NULL UNIQUE,
            goods_id INTEGER NOT NULL,
            buyer_id INTEGER NOT NULL,
            seller_id INTEGER NOT NULL,
            goods_title TEXT NOT NULL,
            goods_price REAL NOT NULL,
            status INTEGER NOT NULL DEFAULT 0,
            delivery_info TEXT DEFAULT '',
            pay_time TIMESTAMP NULL,
            ship_time TIMESTAMP NULL,
            complete_time TIMESTAMP NULL,
            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (goods_id) REFERENCES trade_goods(id) ON DELETE RESTRICT,
            FOREIGN KEY (buyer_id) REFERENCES trade_user(id) ON DELETE RESTRICT,
            FOREIGN KEY (seller_id) REFERENCES trade_user(id) ON DELETE RESTRICT
        );

        CREATE TABLE trade_comment (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            goods_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            reply_to INTEGER DEFAULT NULL,
            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (goods_id) REFERENCES trade_goods(id) ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES trade_user(id) ON DELETE CASCADE
        );

        CREATE TABLE trade_favorite (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            goods_id INTEGER NOT NULL,
            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, goods_id),
            FOREIGN KEY (user_id) REFERENCES trade_user(id) ON DELETE CASCADE,
            FOREIGN KEY (goods_id) REFERENCES trade_goods(id) ON DELETE CASCADE
        );

        CREATE TABLE trade_follow (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            follower_id INTEGER NOT NULL,
            following_id INTEGER NOT NULL,
            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(follower_id, following_id),
            FOREIGN KEY (follower_id) REFERENCES trade_user(id) ON DELETE CASCADE,
            FOREIGN KEY (following_id) REFERENCES trade_user(id) ON DELETE CASCADE
        );

        CREATE TABLE trade_report (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            goods_id INTEGER NOT NULL,
            reporter_id INTEGER NOT NULL,
            reason TEXT NOT NULL,
            status INTEGER NOT NULL DEFAULT 0,
            handler_id INTEGER DEFAULT NULL,
            handle_time TIMESTAMP NULL,
            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (goods_id) REFERENCES trade_goods(id) ON DELETE CASCADE,
            FOREIGN KEY (reporter_id) REFERENCES trade_user(id) ON DELETE CASCADE
        );

        CREATE INDEX idx_user_role_status ON trade_user(role_type, status);
        CREATE INDEX idx_sub_cat ON trade_sub_category(category_id);
        CREATE INDEX idx_goods_seller ON trade_goods(seller_id);
        CREATE INDEX idx_goods_category ON trade_goods(sub_category_id);
        CREATE INDEX idx_goods_status_time ON trade_goods(status, create_time);
        CREATE INDEX idx_order_buyer ON trade_order(buyer_id, status);
        CREATE INDEX idx_order_seller ON trade_order(seller_id, status);
        CREATE INDEX idx_comment_goods ON trade_comment(goods_id);
        CREATE INDEX idx_report_status ON trade_report(status);
    """)

    admin_pwd = get_sha256("admin123")
    conn.execute(
        "INSERT INTO trade_user (username, password, nickname, role_type) VALUES (?, ?, ?, ?)",
        ("admin", admin_pwd, "管理员", 1)
    )

    categories = [("数码", 1), ("教材", 2), ("生活", 3), ("运动", 4), ("其他", 5)]
    for name, sort_order in categories:
        conn.execute("INSERT INTO trade_category (name, sort_order) VALUES (?, ?)", (name, sort_order))

    sub_categories = [
        (1, "手机", 1), (1, "电脑", 2), (1, "配件", 3),
        (2, "专业教材", 1), (2, "通识教材", 2), (2, "考研资料", 3),
        (3, "日用品", 1), (3, "装饰", 2), (3, "小家电", 3),
        (4, "球类", 1), (4, "健身", 2), (4, "户外", 3),
        (5, "其他", 1),
    ]
    for cat_id, name, sort_order in sub_categories:
        conn.execute(
            "INSERT INTO trade_sub_category (category_id, name, sort_order) VALUES (?, ?, ?)",
            (cat_id, name, sort_order)
        )

    conn.commit()
    conn.close()
    print(f"SQLite 数据库初始化完成: {DB_PATH}")
    print("管理员账号: admin / admin123")


if __name__ == "__main__":
    init()