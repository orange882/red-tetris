import requests
import json
import sys
import time
import hashlib
import sqlite3
import os

BASE = "http://127.0.0.1:8080"
TOKEN = None
ADMIN_TOKEN = None
PASS_COUNT = 0
FAIL_COUNT = 0

PASSWORD_SALT = "red_tetris_2026_salt_key_32ch"


def get_sha256(password):
    return hashlib.sha256((password + PASSWORD_SALT).encode("utf-8")).hexdigest()


def init_test_db():
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "red_tetris.db")
    conn = sqlite3.connect(db_path)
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

    cursor.execute("SELECT COUNT(*) as cnt FROM t_user WHERE username='admin'")
    if cursor.fetchone()["cnt"] == 0:
        admin_hash = get_sha256("admin123")
        cursor.execute(
            "INSERT INTO t_user (username, password, role_type) VALUES (?, ?, ?)",
            ("admin", admin_hash, 1)
        )

    cursor.execute("DELETE FROM t_user WHERE username='testuser01'")
    cursor.execute("DELETE FROM t_user WHERE username='testuser02'")
    conn.commit()
    conn.close()
    print("[init] 测试数据库已初始化")


def case(name, fn):
    global PASS_COUNT, FAIL_COUNT
    try:
        fn()
        PASS_COUNT += 1
        print(f"  PASS  {name}")
    except AssertionError as e:
        FAIL_COUNT += 1
        print(f"  FAIL  {name}: {e}")
    except Exception as e:
        FAIL_COUNT += 1
        print(f"  ERROR {name}: {e}")


def assert_code(res, expected_code, msg=None):
    actual = res.get("code")
    detail = msg or f"expected code={expected_code}, got code={actual}"
    assert actual == expected_code, f"{detail} | response={json.dumps(res, ensure_ascii=False)[:200]}"


def assert_msg(res, expected_msg):
    actual = res.get("msg", "")
    assert expected_msg in actual, f"expected msg contains '{expected_msg}', got '{actual}'"


# === API-001 注册 ===
def test_register_ok():
    r = requests.post(f"{BASE}/api/user/register", json={"username": "testuser01", "password": "pass123"})
    assert_code(r.json(), 200)

def test_register_duplicate():
    r = requests.post(f"{BASE}/api/user/register", json={"username": "testuser01", "password": "pass456"})
    assert_code(r.json(), 400)
    assert_msg(r.json(), "用户名已存在")

def test_register_empty_username():
    r = requests.post(f"{BASE}/api/user/register", json={"username": "", "password": "pass123"})
    assert_code(r.json(), 400)
    assert_msg(r.json(), "用户名和密码不能为空")

def test_register_short_password():
    r = requests.post(f"{BASE}/api/user/register", json={"username": "testuser02", "password": "ab"})
    assert_code(r.json(), 400)
    assert_msg(r.json(), "密码长度至少4个字符")

def test_register_short_username():
    r = requests.post(f"{BASE}/api/user/register", json={"username": "a", "password": "pass123"})
    assert_code(r.json(), 400)
    assert_msg(r.json(), "用户名长度需2-30个字符")


# === API-002 登录 ===
def test_login_admin():
    global ADMIN_TOKEN
    r = requests.post(f"{BASE}/api/user/login", json={"username": "admin", "password": "admin123"})
    data = r.json()
    assert_code(data, 200)
    assert data["data"]["token"], "token should not be empty"
    assert data["data"]["role_type"] == 1, "admin role_type should be 1"
    ADMIN_TOKEN = data["data"]["token"]

def test_login_user():
    global TOKEN
    r = requests.post(f"{BASE}/api/user/login", json={"username": "testuser01", "password": "pass123"})
    data = r.json()
    assert_code(data, 200)
    assert data["data"]["role_type"] == 2, "user role_type should be 2"
    TOKEN = data["data"]["token"]

def test_login_wrong_password():
    r = requests.post(f"{BASE}/api/user/login", json={"username": "admin", "password": "wrongpwd"})
    assert_code(r.json(), 400)
    assert_msg(r.json(), "用户名或密码错误")

def test_login_empty_username():
    r = requests.post(f"{BASE}/api/user/login", json={"username": "", "password": "admin123"})
    assert_code(r.json(), 400)
    assert_msg(r.json(), "用户名和密码不能为空")


# === API-003 登出 ===
def test_logout_ok():
    r = requests.post(f"{BASE}/api/user/logout", headers={"Authorization": f"Bearer {TOKEN}"})
    assert_code(r.json(), 200)

def test_logout_no_token():
    r = requests.post(f"{BASE}/api/user/logout")
    assert_code(r.json(), 401)

def test_logout_invalid_token():
    r = requests.post(f"{BASE}/api/user/logout", headers={"Authorization": "Bearer invalid_token_xxx"})
    assert_code(r.json(), 401)


# === API-004 保存成绩 ===
def test_save_score_ok():
    global TOKEN
    TOKEN = requests.post(f"{BASE}/api/user/login", json={"username": "testuser01", "password": "pass123"}).json()["data"]["token"]
    r = requests.post(f"{BASE}/api/score/save",
                       json={"score": 1200, "lines": 15, "duration": 180},
                       headers={"Authorization": f"Bearer {TOKEN}"})
    assert_code(r.json(), 200)

def test_save_score_no_auth():
    r = requests.post(f"{BASE}/api/score/save", json={"score": 100, "lines": 0, "duration": 10})
    assert_code(r.json(), 401)

def test_save_score_negative():
    r = requests.post(f"{BASE}/api/score/save",
                       json={"score": -100, "lines": 0, "duration": 10},
                       headers={"Authorization": f"Bearer {TOKEN}"})
    assert_code(r.json(), 400)
    assert_msg(r.json(), "分数参数无效")

def test_save_score_missing_score():
    r = requests.post(f"{BASE}/api/score/save",
                       json={"lines": 5, "duration": 60},
                       headers={"Authorization": f"Bearer {TOKEN}"})
    assert_code(r.json(), 400)

def test_save_score_negative_lines():
    r = requests.post(f"{BASE}/api/score/save",
                       json={"score": 100, "lines": -5, "duration": 60},
                       headers={"Authorization": f"Bearer {TOKEN}"})
    assert_code(r.json(), 400)


# === API-005 成绩列表 ===
def test_score_list_ok():
    r = requests.get(f"{BASE}/api/score/list?page=1&limit=10",
                      headers={"Authorization": f"Bearer {TOKEN}"})
    data = r.json()
    assert_code(data, 200)
    assert data["data"]["total"] >= 1, "should have at least 1 score"

def test_score_list_no_auth():
    r = requests.get(f"{BASE}/api/score/list?page=1&limit=10")
    assert_code(r.json(), 401)

def test_score_list_empty_user():
    requests.post(f"{BASE}/api/user/register", json={"username": "emptyuser", "password": "pass123"})
    t = requests.post(f"{BASE}/api/user/login", json={"username": "emptyuser", "password": "pass123"}).json()["data"]["token"]
    r = requests.get(f"{BASE}/api/score/list?page=1&limit=10", headers={"Authorization": f"Bearer {t}"})
    data = r.json()
    assert_code(data, 200)
    assert data["data"]["total"] == 0, "new user should have 0 scores"

def test_score_list_page_overflow():
    r = requests.get(f"{BASE}/api/score/list?page=99999&limit=10",
                      headers={"Authorization": f"Bearer {TOKEN}"})
    assert_code(r.json(), 200)


# === API-006 最高分 ===
def test_best_score_ok():
    r = requests.get(f"{BASE}/api/score/best", headers={"Authorization": f"Bearer {TOKEN}"})
    data = r.json()
    assert_code(data, 200)
    assert data["data"]["best_score"] >= 0

def test_best_score_no_auth():
    r = requests.get(f"{BASE}/api/score/best")
    assert_code(r.json(), 401)

def test_best_score_empty_user():
    t = requests.post(f"{BASE}/api/user/login", json={"username": "emptyuser", "password": "pass123"}).json()["data"]["token"]
    r = requests.get(f"{BASE}/api/score/best", headers={"Authorization": f"Bearer {t}"})
    data = r.json()
    assert_code(data, 200)
    assert data["data"]["best_score"] == 0


# === API-007 用户信息 ===
def test_user_info_ok():
    r = requests.get(f"{BASE}/api/user/info", headers={"Authorization": f"Bearer {TOKEN}"})
    data = r.json()
    assert_code(data, 200)
    assert data["data"]["username"] == "testuser01"

def test_user_info_no_auth():
    r = requests.get(f"{BASE}/api/user/info")
    assert_code(r.json(), 401)

def test_user_info_invalid_token():
    r = requests.get(f"{BASE}/api/user/info", headers={"Authorization": "Bearer invalid_token_xxx"})
    assert_code(r.json(), 401)


# === API-008 管理员-用户列表 ===
def test_admin_users_ok():
    r = requests.get(f"{BASE}/api/admin/users?page=1&limit=20",
                      headers={"Authorization": f"Bearer {ADMIN_TOKEN}"})
    data = r.json()
    assert_code(data, 200)
    assert data["data"]["total"] >= 1

def test_admin_users_forbidden():
    r = requests.get(f"{BASE}/api/admin/users?page=1&limit=20",
                      headers={"Authorization": f"Bearer {TOKEN}"})
    assert_code(r.json(), 403)

def test_admin_users_no_auth():
    r = requests.get(f"{BASE}/api/admin/users?page=1&limit=20")
    assert_code(r.json(), 401)


# === API-009 管理员-成绩列表 ===
def test_admin_scores_ok():
    r = requests.get(f"{BASE}/api/admin/scores?page=1&limit=20",
                      headers={"Authorization": f"Bearer {ADMIN_TOKEN}"})
    data = r.json()
    assert_code(data, 200)

def test_admin_scores_forbidden():
    r = requests.get(f"{BASE}/api/admin/scores?page=1&limit=20",
                      headers={"Authorization": f"Bearer {TOKEN}"})
    assert_code(r.json(), 403)

def test_admin_scores_no_auth():
    r = requests.get(f"{BASE}/api/admin/scores?page=1&limit=20")
    assert_code(r.json(), 401)


if __name__ == "__main__":
    print("=" * 60)
    print("红色方块 - P0 接口自测")
    print("=" * 60)

    init_test_db()
    time.sleep(1)

    print("\n--- API-001 用户注册 ---")
    case("正常注册", test_register_ok)
    case("用户名已存在", test_register_duplicate)
    case("用户名为空", test_register_empty_username)
    case("密码过短", test_register_short_password)
    case("用户名过短", test_register_short_username)

    print("\n--- API-002 用户登录 ---")
    case("管理员登录", test_login_admin)
    case("普通用户登录", test_login_user)
    case("密码错误", test_login_wrong_password)
    case("用户名为空", test_login_empty_username)

    print("\n--- API-003 用户登出 ---")
    case("正常登出", test_logout_ok)
    case("未携带Token", test_logout_no_token)
    case("Token无效", test_logout_invalid_token)

    print("\n--- API-004 保存成绩 ---")
    case("正常保存", test_save_score_ok)
    case("未登录保存", test_save_score_no_auth)
    case("分数为负", test_save_score_negative)
    case("分数缺失", test_save_score_missing_score)
    case("消行数为负", test_save_score_negative_lines)

    print("\n--- API-005 成绩列表 ---")
    case("正常查询", test_score_list_ok)
    case("未登录查询", test_score_list_no_auth)
    case("无成绩用户", test_score_list_empty_user)
    case("分页超出", test_score_list_page_overflow)

    print("\n--- API-006 最高分 ---")
    case("有成绩查询", test_best_score_ok)
    case("未登录查询", test_best_score_no_auth)
    case("无成绩查询", test_best_score_empty_user)

    print("\n--- API-007 用户信息 ---")
    case("正常获取", test_user_info_ok)
    case("未登录", test_user_info_no_auth)
    case("Token错误", test_user_info_invalid_token)

    print("\n--- API-008 管理员-用户列表 ---")
    case("管理员查询", test_admin_users_ok)
    case("普通用户无权限", test_admin_users_forbidden)
    case("未登录", test_admin_users_no_auth)

    print("\n--- API-009 管理员-成绩列表 ---")
    case("管理员查询", test_admin_scores_ok)
    case("普通用户无权限", test_admin_scores_forbidden)
    case("未登录", test_admin_scores_no_auth)

    print("\n" + "=" * 60)
    print(f"结果: PASS={PASS_COUNT}  FAIL={FAIL_COUNT}  TOTAL={PASS_COUNT + FAIL_COUNT}")
    if FAIL_COUNT == 0:
        print("全部 P0 接口测试通过！")
    else:
        print(f"有 {FAIL_COUNT} 个用例失败，请检查！")
        sys.exit(1)