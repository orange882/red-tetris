"""数据持久层（来自 SDD §二 M-002）
- 100% 参数化查询，杜绝 SQL 注入
- 每次连接用完即关（教学简化，无连接池）
"""
import pymysql
from pymysql.cursors import DictCursor
from config import Config


class Database:
    """SQL 工具类，所有方法静态化 + try/finally 释放连接"""

    @staticmethod
    def get_connection():
        return pymysql.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            charset=Config.DB_CHARSET,
            cursorclass=DictCursor,
            connect_timeout=10,
        )

    @staticmethod
    def execute_query(sql, args=None):
        conn = Database.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, args or ())
                return cursor.fetchall()
        except pymysql.MySQLError as e:
            print(f"[DB] 查询失败: {e}")
            return []
        finally:
            conn.close()

    @staticmethod
    def execute_query_one(sql, args=None):
        conn = Database.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, args or ())
                return cursor.fetchone()
        except pymysql.MySQLError as e:
            print(f"[DB] 查询失败: {e}")
            return None
        finally:
            conn.close()

    @staticmethod
    def execute_update(sql, args=None):
        """返回 (受影响行数, 自增 ID)"""
        conn = Database.get_connection()
        try:
            with conn.cursor() as cursor:
                row_count = cursor.execute(sql, args or ())
                conn.commit()
                return (row_count, cursor.lastrowid)
        except pymysql.MySQLError as e:
            conn.rollback()
            print(f"[DB] 更新失败: {e}")
            return (0, 0)
        finally:
            conn.close()

    @staticmethod
    def execute_transaction(sql_list):
        """多 SQL 事务：任一失败全部回滚
        sql_list: [(sql, args), ...]
        """
        conn = Database.get_connection()
        try:
            with conn.cursor() as cursor:
                for sql, args in sql_list:
                    cursor.execute(sql, args or ())
                conn.commit()
                return True
        except pymysql.MySQLError as e:
            conn.rollback()
            print(f"[DB] 事务失败: {e}")
            return False
        finally:
            conn.close()
