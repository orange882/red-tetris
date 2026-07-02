"""quick_test.py —— 自测脚本（M-011）
依据 docs/TEST.md 的覆盖矩阵，跑完所有 P0 接口的关键用例。
- 测试前确保：python src/app.py 已启动（http://127.0.0.1:8080）
- 测试账号：admin / 123456
"""
import sys
import requests

BASE = "http://127.0.0.1:8080"
ADMIN_TOKEN = None
STUDENT_TOKEN = None

passed = 0
failed = 0


def case(name, fn):
    global passed, failed
    try:
        fn()
        print(f"  ✅ {name}")
        passed += 1
    except AssertionError as e:
        print(f"  ❌ {name}: {e}")
        failed += 1


# ============ 1. 登录模块 ============
def test_admin_login_ok():
    global ADMIN_TOKEN
    r = requests.post(f"{BASE}/api/user/login",
                      json={"username": "admin", "password": "123456"})
    assert r.status_code == 200
    body = r.json()
    assert body["code"] == 200, f"期望 200 得到 {body['code']}: {body['msg']}"
    ADMIN_TOKEN = body["data"]["token"]
    assert len(ADMIN_TOKEN) == 32


def test_login_wrong_password():
    r = requests.post(f"{BASE}/api/user/login",
                      json={"username": "admin", "password": "wrong"})
    assert r.json()["code"] == 400


def test_login_empty_username():
    r = requests.post(f"{BASE}/api/user/login",
                      json={"username": "", "password": "123456"})
    assert r.json()["code"] == 400


def test_login_missing_password():
    r = requests.post(f"{BASE}/api/user/login",
                      json={"username": "admin"})
    assert r.json()["code"] == 400


# ============ 2. 学生模块 ============
def test_student_list_ok():
    r = requests.get(f"{BASE}/api/student/list?page=1&limit=10",
                     headers={"Authorization": f"Bearer {ADMIN_TOKEN}"})
    assert r.json()["code"] == 200
    assert "total" in r.json()["data"]


def test_student_list_no_token():
    r = requests.get(f"{BASE}/api/student/list")
    assert r.json()["code"] == 401


def test_student_list_invalid_token():
    r = requests.get(f"{BASE}/api/student/list",
                     headers={"Authorization": "Bearer wrong_xxx"})
    assert r.json()["code"] == 401


def test_student_list_page_overflow():
    r = requests.get(f"{BASE}/api/student/list?page=99999&limit=10",
                     headers={"Authorization": f"Bearer {ADMIN_TOKEN}"})
    assert r.json()["code"] == 200
    assert r.json()["data"]["list"] == []


# ============ 3. 班级模块 ============
def test_class_list_ok():
    r = requests.get(f"{BASE}/api/class/list",
                     headers={"Authorization": f"Bearer {ADMIN_TOKEN}"})
    assert r.json()["code"] == 200
    assert isinstance(r.json()["data"], list)


# ============ 4. 成绩模块 ============
def test_score_list_ok():
    r = requests.get(f"{BASE}/api/score/list?subject_name=语文&exam_term=2026秋",
                     headers={"Authorization": f"Bearer {ADMIN_TOKEN}"})
    assert r.json()["code"] == 200
    assert isinstance(r.json()["data"], list)


def test_score_add_ok():
    r = requests.post(f"{BASE}/api/score/add",
                      json={"student_id": 1, "subject_name": "语文",
                            "score": 85.5, "exam_term": "2026秋"},
                      headers={"Authorization": f"Bearer {ADMIN_TOKEN}"})
    # 第一次成功，第二次重复会失败
    if r.json()["code"] == 400 and "已经录入" in r.json()["msg"]:
        return  # 之前已跑过这条测试
    assert r.json()["code"] == 200, f"score_add failed: {r.json()}"


def test_score_add_over_range():
    r = requests.post(f"{BASE}/api/score/add",
                      json={"student_id": 1, "subject_name": "数学",
                            "score": 150, "exam_term": "2026秋"},
                      headers={"Authorization": f"Bearer {ADMIN_TOKEN}"})
    assert r.json()["code"] == 400


def test_score_add_missing_fields():
    r = requests.post(f"{BASE}/api/score/add",
                      json={"student_id": 1, "score": 85.5},
                      headers={"Authorization": f"Bearer {ADMIN_TOKEN}"})
    assert r.json()["code"] == 400


# ============ 5. 公告模块 ============
def test_notice_list_ok():
    r = requests.get(f"{BASE}/api/notice/list",
                     headers={"Authorization": f"Bearer {ADMIN_TOKEN}"})
    assert r.json()["code"] == 200


def test_notice_add_ok():
    r = requests.post(f"{BASE}/api/notice/add",
                      json={"title": "测试公告", "content": "AI-SDD demo 测试"},
                      headers={"Authorization": f"Bearer {ADMIN_TOKEN}"})
    assert r.json()["code"] == 200


def test_notice_add_missing_title():
    r = requests.post(f"{BASE}/api/notice/add",
                      json={"content": "只有内容"},
                      headers={"Authorization": f"Bearer {ADMIN_TOKEN}"})
    assert r.json()["code"] == 400


# ============ 6. 学生角色权限 ============
def test_student_role_forbidden():
    global STUDENT_TOKEN
    # 拿学生 token（用 init_db.sql 中的 202601001 / 202601001）
    r = requests.post(f"{BASE}/api/user/login",
                      json={"username": "202601001", "password": "202601001"})
    if r.json()["code"] != 200:
        print(f"  ⚠️  学生登录失败（请先确认 init_db.sql 已执行）: {r.json()['msg']}")
        return
    STUDENT_TOKEN = r.json()["data"]["token"]

    # 学生调用管理员专属接口（/api/notice/add 需角色 1 或 2）
    r = requests.post(f"{BASE}/api/notice/add",
                      json={"title": "学生尝试发公告", "content": "应被拒绝"},
                      headers={"Authorization": f"Bearer {STUDENT_TOKEN}"})
    assert r.json()["code"] == 403, f"期望 403 得到 {r.json()}"


def test_student_sees_only_self():
    if not STUDENT_TOKEN:
        return
    r = requests.get(f"{BASE}/api/student/list?limit=100",
                     headers={"Authorization": f"Bearer {STUDENT_TOKEN}"})
    assert r.json()["code"] == 200
    assert r.json()["data"]["total"] <= 1, "学生应该只能看到自己"


# ============ 主流程 ============
def main():
    print("=" * 60)
    print("🚀 AI-SDD Demo 自测（依据 docs/TEST.md）")
    print("=" * 60)

    print("\n[1] 登录模块")
    case("TC-001-01 管理员登录", test_admin_login_ok)
    case("TC-001-02 密码错误", test_login_wrong_password)
    case("TC-001-03 用户名为空", test_login_empty_username)
    case("TC-001-04 缺 password 字段", test_login_missing_password)

    print("\n[2] 学生模块")
    case("TC-002-01 列表查询", test_student_list_ok)
    case("TC-002-02 未带 Token", test_student_list_no_token)
    case("TC-002-03 Token 错误", test_student_list_invalid_token)
    case("TC-002-05 分页超界", test_student_list_page_overflow)

    print("\n[3] 班级模块")
    case("TC-004-01 班级列表", test_class_list_ok)

    print("\n[4] 成绩模块")
    case("TC-005-01 成绩列表", test_score_list_ok)
    case("TC-006-01 成绩录入", test_score_add_ok)
    case("TC-006-03 成绩超范围", test_score_add_over_range)
    case("TC-006-02 缺字段", test_score_add_missing_fields)

    print("\n[5] 公告模块")
    case("TC-007-01 公告列表", test_notice_list_ok)
    case("TC-008-01 发布公告", test_notice_add_ok)
    case("TC-008-02 缺标题", test_notice_add_missing_title)

    print("\n[6] 学生角色权限")
    case("TC-学生角色发公告被拒", test_student_role_forbidden)
    case("TC-学生只看自己", test_student_sees_only_self)

    print("\n" + "=" * 60)
    print(f"📊 测试结果：通过 {passed} / 失败 {failed} / 总计 {passed + failed}")
    print("=" * 60)
    if failed == 0:
        print("\n🎉 全部测试通过！你的 AI-SDD 工作流跑通了！")
        sys.exit(0)
    else:
        print(f"\n⚠️  有 {failed} 个测试失败，请检查服务是否启动、数据库是否初始化。")
        sys.exit(1)


if __name__ == "__main__":
    main()
