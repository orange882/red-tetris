"""配置中心（来自 SDD §一 M-001）"""
class Config:
    DB_HOST = "127.0.0.1"
    DB_PORT = 3306
    DB_USER = "root"
    DB_PASSWORD = ""  # ⚠️ 学生必须改成自己的 MySQL 密码
    DB_NAME = "campus_sms_demo"
    DB_CHARSET = "utf8mb4"
    PASSWORD_SALT = "sms_demo_salt_2026"
    PORT = 8080
    DEBUG = True
