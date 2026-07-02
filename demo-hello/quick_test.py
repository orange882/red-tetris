"""demo-hello 自测：3 个核心断言"""
import requests

BASE = "http://127.0.0.1:5000"


def test_home():
    r = requests.get(f"{BASE}/")
    assert r.status_code == 200
    print("✅ TC-001 home 页面")


def test_hello_first():
    r = requests.get(f"{BASE}/api/hello")
    assert r.status_code == 200
    body = r.json()
    assert body["code"] == 200
    assert body["data"]["visit_count"] >= 1
    print(f"✅ TC-002 第一次访问 visit_count = {body['data']['visit_count']}")


def test_hello_increments():
    r1 = requests.get(f"{BASE}/api/hello").json()["data"]["visit_count"]
    r2 = requests.get(f"{BASE}/api/hello").json()["data"]["visit_count"]
    assert r2 == r1 + 1, f"期望 {r1 + 1} 得到 {r2}"
    print(f"✅ TC-003 访问计数递增（{r1} → {r2}）")


if __name__ == "__main__":
    print("🚀 demo-hello 自测")
    test_home()
    test_hello_first()
    test_hello_increments()
    print("\n🎉 全部通过！")
