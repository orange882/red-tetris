from flask import Blueprint, request
from db import Database
from utils.auth import login_required
from utils.response import ok, bad_request, not_found, conflict, forbidden, paginate

goods_api = Blueprint("goods_api", __name__, url_prefix="/api/goods")


@goods_api.route("", methods=["POST"])
@login_required
def publish_goods():
    data = request.json or {}
    title = (data.get("title") or "").strip()
    price = data.get("price")
    sub_category_id = data.get("sub_category_id")
    description = (data.get("description") or "").strip()
    original_price = data.get("original_price", 0)
    images = data.get("images", "")

    if not title or price is None or not sub_category_id:
        return bad_request("标题、价格、分类不能为空")
    try:
        price = float(price)
    except (TypeError, ValueError):
        return bad_request("价格格式错误")
    if price <= 0:
        return bad_request("价格必须大于0")
    if original_price is not None:
        try:
            original_price = float(original_price)
        except (TypeError, ValueError):
            original_price = 0
        if original_price < 0:
            return bad_request("原价不能为负数")

    cat = Database.execute_query_one(
        "SELECT id FROM trade_sub_category WHERE id=%s", (sub_category_id,)
    )
    if not cat:
        return bad_request("分类不存在")

    if images:
        img_count = len(images.split(","))
        if img_count > 5:
            return bad_request("图片最多5张")

    seller_id = request.current_user["id"]
    try:
        _, goods_id = Database.execute_update(
            "INSERT INTO trade_goods (seller_id, title, description, price, original_price, sub_category_id, images, status) VALUES (%s, %s, %s, %s, %s, %s, %s, 1)",
            (seller_id, title, description, price, original_price or 0, sub_category_id, images or "")
        )
    except Exception:
        return conflict("发布失败，请重试")
    return ok("发布成功", {"id": goods_id})


@goods_api.route("", methods=["GET"])
def list_goods():
    category_id = request.args.get("category_id")
    sort = request.args.get("sort", "time_desc")

    conditions = ["g.status = 1"]
    args = []

    if category_id:
        conditions.append("g.sub_category_id IN (SELECT id FROM trade_sub_category WHERE category_id=%s)")
        args.append(category_id)

    where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""

    # sort_map 是白名单，order_clause 只取 map 中的值，不会注入
    sort_map = {
        "price_asc": "g.price ASC",
        "price_desc": "g.price DESC",
        "time_desc": "g.create_time DESC"
    }
    order_clause = sort_map.get(sort, "g.create_time DESC")

    count_sql = f"SELECT COUNT(*) as cnt FROM trade_goods g{where_clause}"
    base_sql = f"""SELECT g.*, u.nickname as seller_name
        FROM trade_goods g LEFT JOIN trade_user u ON g.seller_id=u.id
        {where_clause} ORDER BY {order_clause}"""

    result = paginate(request, base_sql, count_sql=count_sql, args=args if args else None)
    return ok(data=result)


@goods_api.route("/search", methods=["GET"])
def search_goods():
    keyword = (request.args.get("keyword") or "").strip()
    category_id = request.args.get("category_id")

    if not keyword and not category_id:
        return bad_request("请输入搜索关键词或选择分类")

    conditions = ["g.status = 1"]
    args = []

    if keyword:
        conditions.append("(g.title LIKE %s OR g.description LIKE %s)")
        args.extend([f"%{keyword}%", f"%{keyword}%"])
    if category_id:
        conditions.append("g.sub_category_id IN (SELECT id FROM trade_sub_category WHERE category_id=%s)")
        args.append(category_id)

    where_clause = " WHERE " + " AND ".join(conditions)

    count_sql = f"SELECT COUNT(*) as cnt FROM trade_goods g{where_clause}"
    base_sql = f"""SELECT g.*, u.nickname as seller_name
        FROM trade_goods g LEFT JOIN trade_user u ON g.seller_id=u.id
        {where_clause} ORDER BY g.create_time DESC"""

    result = paginate(request, base_sql, count_sql=count_sql, args=args if args else None)
    return ok(data=result)


@goods_api.route("/<int:goods_id>", methods=["GET"])
def get_goods(goods_id):
    goods = Database.execute_query_one(
        """SELECT g.*, u.nickname as seller_name, u.id as seller_id
           FROM trade_goods g LEFT JOIN trade_user u ON g.seller_id=u.id
           WHERE g.id=%s""",
        (goods_id,)
    )
    if not goods:
        return not_found("商品不存在")

    Database.execute_update(
        "UPDATE trade_goods SET view_count=view_count+1 WHERE id=%s", (goods_id,)
    )
    goods["view_count"] = (goods.get("view_count") or 0) + 1
    return ok(data=goods)


@goods_api.route("/<int:goods_id>", methods=["PUT"])
@login_required
def update_goods(goods_id):
    goods = Database.execute_query_one(
        "SELECT * FROM trade_goods WHERE id=%s", (goods_id,)
    )
    if not goods:
        return not_found("商品不存在")
    if goods["seller_id"] != request.current_user["id"]:
        return forbidden("无权操作")
    if goods["status"] != 1:
        return conflict("商品已下架或已售出，无法编辑")

    data = request.json or {}
    updates = []
    args = []

    for field in ["title", "description", "images"]:
        val = data.get(field)
        if val is not None:
            updates.append(f"{field}=%s")
            args.append(val)

    price = data.get("price")
    if price is not None:
        try:
            price = float(price)
            if price <= 0:
                return bad_request("价格必须大于0")
        except (TypeError, ValueError):
            return bad_request("价格格式错误")
        updates.append("price=%s")
        args.append(price)

    original_price = data.get("original_price")
    if original_price is not None:
        updates.append("original_price=%s")
        args.append(float(original_price))

    sub_category_id = data.get("sub_category_id")
    if sub_category_id is not None:
        cat = Database.execute_query_one(
            "SELECT id FROM trade_sub_category WHERE id=%s", (sub_category_id,)
        )
        if not cat:
            return bad_request("分类不存在")
        updates.append("sub_category_id=%s")
        args.append(sub_category_id)

    if not updates:
        return bad_request("至少修改一项")

    args.append(goods_id)
    sql = "UPDATE trade_goods SET " + ", ".join(updates) + " WHERE id=%s"
    try:
        Database.execute_update(sql, tuple(args))
    except Exception:
        return conflict("修改失败，请重试")
    return ok("修改成功")


@goods_api.route("/<int:goods_id>/off", methods=["PUT"])
@login_required
def off_goods(goods_id):
    goods = Database.execute_query_one(
        "SELECT * FROM trade_goods WHERE id=%s", (goods_id,)
    )
    if not goods:
        return not_found("商品不存在")
    if goods["seller_id"] != request.current_user["id"]:
        return forbidden("无权操作")
    if goods["status"] != 1:
        return conflict("商品不在在售状态")

    try:
        Database.execute_update(
            "UPDATE trade_goods SET status=0 WHERE id=%s", (goods_id,)
        )
    except Exception:
        return conflict("下架失败，请重试")
    return ok("已下架")


@goods_api.route("/mine", methods=["GET"])
@login_required
def my_goods():
    seller_id = request.current_user["id"]
    status = request.args.get("status")

    conditions = ["seller_id=%s"]
    args = [seller_id]
    if status is not None:
        conditions.append("status=%s")
        args.append(status)

    where_clause = " WHERE " + " AND ".join(conditions)

    count_sql = f"SELECT COUNT(*) as cnt FROM trade_goods{where_clause}"
    base_sql = f"SELECT * FROM trade_goods{where_clause} ORDER BY create_time DESC"

    result = paginate(request, base_sql, count_sql=count_sql, args=args)
    return ok(data=result)