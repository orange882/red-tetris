import pymysql

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "",
    "charset": "utf8mb4",
}

SQL_FILE = "init_db.sql"


def main():
    print("正在连接 MySQL...")
    try:
        conn = pymysql.connect(**DB_CONFIG)
    except Exception as e:
        print(f"连接失败: {e}")
        print("\n请确认:")
        print("  1. MySQL 服务已启动")
        print("  2. root 密码是 123456 (如果不是，请修改本脚本 DB_CONFIG)")
        return

    print("连接成功，开始执行 init_db.sql ...")
    with open(SQL_FILE, "r", encoding="utf-8") as f:
        sql_content = f.read()

    statements = [s.strip() for s in sql_content.split(";") if s.strip()]

    cursor = conn.cursor()
    success = 0
    for i, stmt in enumerate(statements, 1):
        try:
            cursor.execute(stmt)
            success += 1
            print(f"  [{i}/{len(statements)}] OK")
        except Exception as e:
            print(f"  [{i}/{len(statements)}] SKIP: {e}")

    conn.commit()
    cursor.close()
    conn.close()
    print(f"\n初始化完成! 成功执行 {success}/{len(statements)} 条语句")
    print("管理员账号: admin / 123456")


if __name__ == "__main__":
    main()