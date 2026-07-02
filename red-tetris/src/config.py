import os

class Config:
    DB_TYPE = "sqlite"
    DB_HOST = "127.0.0.1"
    DB_PORT = 3306
    DB_USER = "root"
    DB_PASSWORD = "root"
    DB_NAME = "red_tetris"
    DB_SQLITE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "red_tetris.db")
    PASSWORD_SALT = "red_tetris_2026_salt_key_32ch"
    SECRET_KEY = "red_tetris_2026_secret_key_32ch"
    PORT = 8080