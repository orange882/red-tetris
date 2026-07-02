import requests
import sys

BASE = "http://127.0.0.1:8080"
TOKEN_ADMIN = None
TOKEN_SELLER = None
TOKEN_BUYER = None
PASS_COUNT = 0
FAIL_COUNT = 0


def api(method, path, token=None, data=None, params=None):
    """发送 HTTP 请求并返回解析后的 JSON 响应

    Args:
        method: HTTP 方法，如 "get"、"post"、"put"、"delete"
        path: 接口路径，会拼接到 BASE 后面组成完整 URL
        token: 登录令牌，传入时自动添加 Bearer 鉴权头
        data: 请求体，字典类型，自动序列化为 JSON
        params: URL 查询参数，字典类型，如 {"page": 1, "limit": 10}

    Returns:
        dict: 服务端返回的 JSON 响应体，如 {"code": 200, "msg": "...", "data": {...}}
    """
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    r = getattr(requests, method)(f"{BASE}{path}", json=data, params=params, headers=headers)
    return r.json()


def case(name, fn):
    global PASS_COUNT, FAIL_COUNT
    try:
        fn()
        PASS_COUNT += 1
        print(f"  ✅ {name}")
    except AssertionError as e:
        FAIL_COUNT += 1
        print(f"  ❌ {name}: {e}")
    except Exception as e:
        FAIL_COUNT += 1
        print(f"  ❌ {name}: 异常 {e}")


def assert_ok(resp, msg="操作成功"):
    assert resp["code"] == 200, f"期望code=200, 实际={resp['code']}, msg={resp.get('msg')}"


def assert_code(resp, code, msg_part=None):
    assert resp["code"] == code, f"期望code={code}, 实际={resp['code']}, msg={resp.get('msg')}"
    if msg_part:
        assert msg_part in resp.get("msg", ""), f"期望msg含'{msg_part}', 实际={resp.get('msg')}"


print("=" * 60)
print("校园二手交易平台 - P0 接口自测")
print("=" * 60)

print("\n--- 1. 用户注册/登录 ---")


def test_register():
    global TOKEN_SELLER
    r = api("post", "/api/user/register", data={"username": "seller1", "password": "abc123", "nickname": "卖家小明"})
    assert_ok(r)


def test_register_duplicate():
    r = api("post", "/api/user/register", data={"username": "seller1", "password": "abc123"})
    assert_code(r, 409)


def test_register_short_pwd():
    r = api("post", "/api/user/register", data={"username": "shortpwd", "password": "12"})
    assert_code(r, 400, "密码长度")


def test_login_admin():
    global TOKEN_ADMIN
    r = api("post", "/api/user/login", data={"username": "admin", "password": "123456"})
    assert_ok(r, "登录成功")
    TOKEN_ADMIN = r["data"]["token"]
    assert len(TOKEN_ADMIN) == 32, f"Token长度应为32, 实际={len(TOKEN_ADMIN)}"


def test_login_wrong_pwd():
    r = api("post", "/api/user/login", data={"username": "admin", "password": "wrong"})
    assert_code(r, 400, "用户名或密码错误")


def test_login_empty():
    r = api("post", "/api/user/login", data={"username": "", "password": "123456"})
    assert_code(r, 400, "不能为空")


def test_login_seller():
    global TOKEN_SELLER
    r = api("post", "/api/user/login", data={"username": "seller1", "password": "abc123"})
    assert_ok(r)
    TOKEN_SELLER = r["data"]["token"]


def test_register_buyer():
    global TOKEN_BUYER
    api("post", "/api/user/register", data={"username": "buyer1", "password": "abc123", "nickname": "买家小红"})
    r = api("post", "/api/user/login", data={"username": "buyer1", "password": "abc123"})
    assert_ok(r)
    TOKEN_BUYER = r["data"]["token"]


case("注册卖家", test_register)
case("重复注册", test_register_duplicate)
case("密码太短", test_register_short_pwd)
case("管理员登录", test_login_admin)
case("密码错误", test_login_wrong_pwd)
case("用户名为空", test_login_empty)
case("卖家登录", test_login_seller)
case("买家注册+登录", test_register_buyer)

print("\n--- 2. 用户信息/资料 ---")


def test_user_info():
    r = api("get", "/api/user/info", token=TOKEN_ADMIN)
    assert_ok(r)
    assert "nickname" in r["data"]


def test_user_info_no_token():
    r = api("get", "/api/user/info")
    assert_code(r, 401)


def test_update_profile():
    r = api("put", "/api/user/profile", token=TOKEN_SELLER, data={"nickname": "新昵称"})
    assert_ok(r)


case("获取用户信息", test_user_info)
case("未登录获取信息", test_user_info_no_token)
case("修改昵称", test_update_profile)

print("\n--- 3. 分类 ---")


def test_list_categories():
    r = api("get", "/api/category")
    assert_ok(r)
    assert len(r["data"]) >= 5, "至少5个一级分类"
    assert "children" in r["data"][0], "应含children"


def test_add_category():
    r = api("post", "/api/category", token=TOKEN_ADMIN, data={"name": "文具"})
    assert_ok(r)


def test_add_duplicate_category():
    r = api("post", "/api/category", token=TOKEN_ADMIN, data={"name": "文具"})
    assert_code(r, 409)


case("获取分类列表", test_list_categories)
case("添加一级分类", test_add_category)
case("重复添加分类", test_add_duplicate_category)

print("\n--- 4. 商品发布/浏览 ---")


def test_publish_goods():
    r = api("post", "/api/goods", token=TOKEN_SELLER, data={
        "title": "iPhone13 9成新", "price": 2999, "sub_category_id": 1,
        "description": "自用iPhone13，9成新无划痕", "original_price": 5999, "images": "img1.jpg"
    })
    assert_ok(r)
    assert "id" in r["data"]


def test_publish_no_title():
    r = api("post", "/api/goods", token=TOKEN_SELLER, data={"title": "", "price": 100, "sub_category_id": 1})
    assert_code(r, 400, "不能为空")


def test_publish_zero_price():
    r = api("post", "/api/goods", token=TOKEN_SELLER, data={"title": "测试", "price": 0, "sub_category_id": 1})
    assert_code(r, 400, "价格必须大于0")


def test_publish_no_token():
    r = api("post", "/api/goods", data={"title": "测试", "price": 100, "sub_category_id": 1})
    assert_code(r, 401)


def test_list_goods():
    r = api("get", "/api/goods", params={"page": 1, "limit": 10})
    assert_ok(r)
    assert "total" in r["data"]
    assert "list" in r["data"]


def test_search_goods():
    r = api("get", "/api/goods/search", params={"keyword": "iPhone", "page": 1})
    assert_ok(r)


def test_search_empty():
    r = api("get", "/api/goods/search")
    assert_code(r, 400)


case("发布商品", test_publish_goods)
case("标题为空", test_publish_no_title)
case("价格为0", test_publish_zero_price)
case("未登录发布", test_publish_no_token)
case("商品列表", test_list_goods)
case("搜索商品", test_search_goods)
case("空搜索", test_search_empty)

print("\n--- 5. 商品详情/编辑/下架 ---")


def test_goods_detail():
    r = api("get", "/api/goods/1")
    assert_ok(r)
    assert r["data"]["title"] == "iPhone13 9成新"


def test_goods_not_found():
    r = api("get", "/api/goods/99999")
    assert_code(r, 404)


def test_update_goods():
    r = api("put", "/api/goods/1", token=TOKEN_SELLER, data={"title": "降价了", "price": 2500})
    assert_ok(r)


def test_off_goods():
    api("post", "/api/goods", token=TOKEN_SELLER, data={
        "title": "下架测试商品", "price": 100, "sub_category_id": 1
    })
    r = api("put", "/api/goods/2/off", token=TOKEN_SELLER)
    assert_ok(r)


case("商品详情", test_goods_detail)
case("商品不存在", test_goods_not_found)
case("编辑商品", test_update_goods)
case("下架商品", test_off_goods)

print("\n--- 6. 订单全流程 ---")


def test_create_order():
    api("post", "/api/goods", token=TOKEN_SELLER, data={
        "title": "订单测试商品", "price": 500, "sub_category_id": 2
    })
    r = api("post", "/api/order", token=TOKEN_BUYER, data={"goods_id": 3})
    assert_ok(r)
    assert "order_no" in r["data"]


def test_buy_own_goods():
    r = api("post", "/api/order", token=TOKEN_SELLER, data={"goods_id": 3})
    assert_code(r, 409, "不能购买自己的商品")


def test_pay_order():
    r = api("put", "/api/order/1/pay", token=TOKEN_BUYER)
    assert_ok(r)


def test_ship_order():
    r = api("put", "/api/order/1/ship", token=TOKEN_SELLER, data={"delivery_info": "菜鸟驿站3号柜"})
    assert_ok(r)


def test_confirm_order():
    r = api("put", "/api/order/1/confirm", token=TOKEN_BUYER)
    assert_ok(r)


def test_buy_orders():
    r = api("get", "/api/order/buy", token=TOKEN_BUYER, params={"page": 1})
    assert_ok(r)
    assert "total" in r["data"]


def test_sell_orders():
    r = api("get", "/api/order/sell", token=TOKEN_SELLER, params={"page": 1})
    assert_ok(r)


case("下单", test_create_order)
case("购买自己商品", test_buy_own_goods)
case("支付", test_pay_order)
case("发货", test_ship_order)
case("确认收货", test_confirm_order)
case("买家订单列表", test_buy_orders)
case("卖家订单列表", test_sell_orders)

print("\n--- 7. 评论 ---")


def test_add_comment():
    r = api("post", "/api/comment", token=TOKEN_BUYER, data={"goods_id": 1, "content": "还在吗？"})
    assert_ok(r)


def test_list_comments():
    r = api("get", "/api/comment", params={"goods_id": 1, "page": 1})
    assert_ok(r)


case("发表评论", test_add_comment)
case("评论列表", test_list_comments)

print("\n--- 8. 收藏/关注 ---")


def test_favorite():
    r = api("post", "/api/favorite", token=TOKEN_BUYER, data={"goods_id": 1})
    assert_ok(r)


def test_duplicate_favorite():
    r = api("post", "/api/favorite", token=TOKEN_BUYER, data={"goods_id": 1})
    assert_code(r, 409)


def test_unfavorite():
    r = api("delete", "/api/favorite/1", token=TOKEN_BUYER)
    assert_ok(r)


def test_follow():
    r = api("post", "/api/follow", token=TOKEN_BUYER, data={"seller_id": 2})
    assert_ok(r)


def test_unfollow():
    r = api("delete", "/api/follow/2", token=TOKEN_BUYER)
    assert_ok(r)


case("收藏商品", test_favorite)
case("重复收藏", test_duplicate_favorite)
case("取消收藏", test_unfavorite)
case("关注卖家", test_follow)
case("取消关注", test_unfollow)

print("\n--- 9. 举报 ---")


def test_report():
    r = api("post", "/api/report", token=TOKEN_BUYER, data={"goods_id": 1, "reason": "虚假描述"})
    assert_ok(r)


def test_duplicate_report():
    r = api("post", "/api/report", token=TOKEN_BUYER, data={"goods_id": 1, "reason": "又举报"})
    assert_code(r, 409)


case("举报商品", test_report)
case("重复举报", test_duplicate_report)

print("\n--- 10. 管理员 ---")


def test_admin_reports():
    r = api("get", "/api/admin/report", token=TOKEN_ADMIN, params={"page": 1, "status": 0})
    assert_ok(r)


def test_admin_handle_report():
    r = api("put", "/api/admin/report/1", token=TOKEN_ADMIN, data={"action": "reject"})
    assert_ok(r)


def test_admin_users():
    r = api("get", "/api/admin/user", token=TOKEN_ADMIN, params={"page": 1})
    assert_ok(r)


def test_admin_stats():
    r = api("get", "/api/admin/stats", token=TOKEN_ADMIN)
    assert_ok(r)
    assert "user_count" in r["data"]


def test_admin_forbidden():
    r = api("get", "/api/admin/stats", token=TOKEN_BUYER)
    assert_code(r, 403)


case("举报列表", test_admin_reports)
case("处理举报", test_admin_handle_report)
case("用户列表", test_admin_users)
case("数据统计", test_admin_stats)
case("非管理员访问", test_admin_forbidden)

print("\n" + "=" * 60)
print(f"测试完成: ✅ {PASS_COUNT} 通过, ❌ {FAIL_COUNT} 失败")
print("=" * 60)

if FAIL_COUNT > 0:
    sys.exit(1)
else:
    print("\n🎉 全部 P0 接口测试通过！")