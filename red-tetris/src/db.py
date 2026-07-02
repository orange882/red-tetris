import re
import sqlite3
from config import Config

try:
    import pymysql
    from pymysql.cursors import DictCursor
except ImportError:
    pymysql = None
    DictCursor = None


def _convert_sql(sql):
    if Config.DB_TYPE == "sqlite":
        return re.sub(r'%s', '?', sql)
    return sql


class Database:

    @staticmethod
    def _get_sqlite_conn():
        conn = sqlite3.connect(Config.DB_SQLITE_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    @staticmethod
    def _get_mysql_conn():
        return pymysql.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            charset="utf8mb4",
            cursorclass=DictCursor,
            connect_timeout=10
        )

    @staticmethod
    def get_connection():
        if Config.DB_TYPE == "sqlite":
            return Database._get_sqlite_conn()
        return Database._get_mysql_conn()

    @staticmethod
    def execute_query(sql, args=None):
        if not sql:
            raise ValueError("SQL语句不能为空")
        sql = _convert_sql(sql)
        conn = Database.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(sql, args or ())
            rows = cursor.fetchall()
            if Config.DB_TYPE == "sqlite":
                result = [dict(row) for row in rows]
            else:
                result = rows
            return result
        except Exception as e:
            print(f"[DB] 查询失败: {e}")
            return []
        finally:
            conn.close()

    @staticmethod
    def execute_query_one(sql, args=None):
        if not sql:
            raise ValueError("SQL语句不能为空")
        sql = _convert_sql(sql)
        conn = Database.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(sql, args or ())
            row = cursor.fetchone()
            if row is None:
                return None
            if Config.DB_TYPE == "sqlite":
                return dict(row)
            return row
        except Exception as e:
            print(f"[DB] 查询失败: {e}")
            return None
        finally:
            conn.close()

    @staticmethod
    def execute_update(sql, args=None):
        if not sql:
            raise ValueError("SQL语句不能为空")
        sql = _convert_sql(sql)
        conn = Database.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(sql, args or ())
            conn.commit()
            row_count = cursor.rowcount
            last_id = cursor.lastrowid
            return (row_count, last_id)
        except Exception as e:
            conn.rollback()
            print(f"[DB] 更新失败: {e}")
            return (0, 0)
        finally:
            conn.close()

    @staticmethod
    def execute_transaction(sql_list):
        conn = Database.get_connection()
        try:
            cursor = conn.cursor()
            for sql, args in sql_list:
                sql = _convert_sql(sql)
                cursor.execute(sql, args or ())
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            print(f"[DB] 事务失败: {e}")
            return False
        finally:
            conn.close()