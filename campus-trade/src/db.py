import logging
import sqlite3
from config import Config

logger = logging.getLogger(__name__)


def _row_factory(cursor, row):
    columns = [desc[0] for desc in cursor.description]
    return dict(zip(columns, row))


class Database:
    @staticmethod
    def _is_sqlite():
        return Config.DB_ENGINE == "sqlite"

    @staticmethod
    def _translate_sql_for_sqlite(sql):
        """MySQL 风格的 %s 占位符 → SQLite 风格的 ?，业务代码零改动。"""
        return sql.replace("%s", "?")

    @staticmethod
    def _get_sqlite_conn():
        conn = sqlite3.connect(Config.DB_SQLITE_PATH)
        conn.row_factory = _row_factory
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    @staticmethod
    def _get_mysql_conn():
        import pymysql
        from pymysql.cursors import DictCursor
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
        if Database._is_sqlite():
            return Database._get_sqlite_conn()
        return Database._get_mysql_conn()

    @staticmethod
    def execute_query(sql, args=None):
        if Database._is_sqlite():
            return Database._sqlite_query(sql, args)
        return Database._mysql_query(sql, args)

    @staticmethod
    def execute_query_one(sql, args=None):
        if Database._is_sqlite():
            return Database._sqlite_query_one(sql, args)
        return Database._mysql_query_one(sql, args)

    @staticmethod
    def execute_update(sql, args=None):
        if Database._is_sqlite():
            return Database._sqlite_update(sql, args)
        return Database._mysql_update(sql, args)

    @staticmethod
    def execute_transaction(sql_list):
        if Database._is_sqlite():
            return Database._sqlite_transaction(sql_list)
        return Database._mysql_transaction(sql_list)

    # ---- SQLite implementations ----

    @staticmethod
    def _sqlite_query(sql, args=None):
        sql = Database._translate_sql_for_sqlite(sql)
        conn = Database._get_sqlite_conn()
        try:
            cursor = conn.execute(sql, args or ())
            return cursor.fetchall()
        except Exception as e:
            logger.warning("SQLite查询失败: %s | SQL: %s", e, sql)
            return []
        finally:
            conn.close()

    @staticmethod
    def _sqlite_query_one(sql, args=None):
        sql = Database._translate_sql_for_sqlite(sql)
        conn = Database._get_sqlite_conn()
        try:
            cursor = conn.execute(sql, args or ())
            return cursor.fetchone()
        except Exception as e:
            logger.warning("SQLite查询失败: %s | SQL: %s", e, sql)
            return None
        finally:
            conn.close()

    @staticmethod
    def _sqlite_update(sql, args=None):
        sql = Database._translate_sql_for_sqlite(sql)
        conn = Database._get_sqlite_conn()
        try:
            cursor = conn.execute(sql, args or ())
            conn.commit()
            return (cursor.rowcount, cursor.lastrowid)
        except Exception as e:
            conn.rollback()
            logger.error("SQLite更新失败: %s | SQL: %s", e, sql)
            raise
        finally:
            conn.close()

    @staticmethod
    def _sqlite_transaction(sql_list):
        sql_list = [(Database._translate_sql_for_sqlite(s), a) for s, a in sql_list]
        conn = Database._get_sqlite_conn()
        try:
            for sql, args in sql_list:
                conn.execute(sql, args or ())
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            logger.error("SQLite事务失败: %s", e)
            return False
        finally:
            conn.close()

    # ---- MySQL implementations ----

    @staticmethod
    def _mysql_query(sql, args=None):
        import pymysql
        conn = Database._get_mysql_conn()
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, args or ())
                return cursor.fetchall()
        except pymysql.MySQLError as e:
            logger.warning("查询失败: %s | SQL: %s", e, sql)
            return []
        finally:
            conn.close()

    @staticmethod
    def _mysql_query_one(sql, args=None):
        import pymysql
        conn = Database._get_mysql_conn()
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, args or ())
                return cursor.fetchone()
        except pymysql.MySQLError as e:
            logger.warning("查询失败: %s | SQL: %s", e, sql)
            return None
        finally:
            conn.close()

    @staticmethod
    def _mysql_update(sql, args=None):
        import pymysql
        conn = Database._get_mysql_conn()
        try:
            with conn.cursor() as cursor:
                row_count = cursor.execute(sql, args or ())
                conn.commit()
                return (row_count, cursor.lastrowid)
        except pymysql.MySQLError as e:
            conn.rollback()
            logger.error("更新失败: %s | SQL: %s", e, sql)
            raise
        finally:
            conn.close()

    @staticmethod
    def _mysql_transaction(sql_list):
        conn = Database._get_mysql_conn()
        try:
            conn.begin()
            with conn.cursor() as cursor:
                for sql, args in sql_list:
                    cursor.execute(sql, args or ())
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            logger.error("事务失败: %s", e)
            return False
        finally:
            conn.close()