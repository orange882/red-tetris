import os


class Config:
    DB_ENGINE = os.environ.get("DB_ENGINE", "mysql")
    DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
    DB_PORT = int(os.environ.get("DB_PORT", 3306))
    DB_USER = os.environ.get("DB_USER", "root")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "root@123456")
    DB_NAME = os.environ.get("DB_NAME", "campus_trade")
    DB_SQLITE_PATH = os.environ.get("DB_SQLITE_PATH", os.path.join(os.path.dirname(__file__), "..", "campus_trade.db"))
    PASSWORD_SALT = os.environ.get("PASSWORD_SALT", "campus_trade_2026_salt_key_32chars!!")
    SECRET_KEY = os.environ.get("SECRET_KEY", "campus_trade_2026_secret_32chars!")
    PORT = int(os.environ.get("PORT", 8080))