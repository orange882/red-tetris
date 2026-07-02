import time
import random
from flask import Blueprint, request
from db import Database
from utils.auth import login_required
from utils.response import ok, bad_request, not_found, conflict, forbidden, paginate

order_api = Blueprint("order_api", __name__, url_prefix="/api/order")


def generate_order_no():
    ts = time.strftime("%Y%m%d%H%M%S")
    rand = f"{random.randint(0, 9999):04d}"
    return ts + rand


@order_api.route("", methods=["POST"])
@login_required
def create_order():
    data = request.json or {}
    goods_id = data.get("goods_id")
    if not goods_id:
        return bad_request("商品ID不能为空")

    goods = Database.execute_query_one(
        "SELECT * FROM trade_goods WHERE id=%s", (goods_id,)
    )
    if not goods:
        return not_found("商品不存在")

    buyer_id = request.current_user["id"]
    if goods["seller_id"] == buyer_id:
        return conflict("不能购买自己的商品")

    if goods["status"] == 2:
        return conflict("商品已售出")
    if goods["status"] != 1:
        return not_found("商品不存在或已下架")

    order_no = generate_order_no()
    success = Database.execute_transaction([
        (
            "INSERT INTO trade_order (order_no, goods_id, buyer_id, seller_id, goods_title, goods_price, status) VALUES (%s, %s, %s, %s, %s, %s, 0)",
            (order_no, goods_id, buyer_id, goods["seller_id"], goods["title"], goods["price"])
        ),
        (
            "UPDATE trade_goods SET status=2 WHERE id=%s AND status=1",
            (goods_id,)
        )
    ])

    if not success:
        return conflict("下单失败，商品可能已被他人购买")

    return ok("下单成功", {"order_no": order_no})


@order_api.route("/<int:order_id>/pay", methods=["PUT"])
@login_required
def pay_order(order_id):
    order = Database.execute_query_one(
        "SELECT * FROM trade_order WHERE id=%s", (order_id,)
    )
    if not order:
        return not_found("订单不存在")
    if order["buyer_id"] != request.current_user["id"]:
        return forbidden("无权操作")
    if order["status"] != 0:
        return conflict("订单状态不允许支付")

    try:
        Database.execute_update(
            "UPDATE trade_order SET status=1, pay_time=NOW() WHERE id=%s", (order_id,)
        )
    except Exception:
        return conflict("支付失败，请重试")
    return ok("支付成功")


@order_api.route("/<int:order_id>/ship", methods=["PUT"])
@login_required
def ship_order(order_id):
    data = request.json or {}
    delivery_info = (data.get("delivery_info") or "").strip()
    if not delivery_info:
        return bad_request("配送信息不能为空")

    order = Database.execute_query_one(
        "SELECT * FROM trade_order WHERE id=%s", (order_id,)
    )
    if not order:
        return not_found("订单不存在")
    if order["seller_id"] != request.current_user["id"]:
        return forbidden("无权操作")
    if order["status"] != 1:
        return conflict("订单状态不允许发货")

    try:
        Database.execute_update(
            "UPDATE trade_order SET status=2, delivery_info=%s, ship_time=NOW() WHERE id=%s",
            (delivery_info, order_id)
        )
    except Exception:
        return conflict("发货失败，请重试")
    return ok("发货成功")


@order_api.route("/<int:order_id>/confirm", methods=["PUT"])
@login_required
def confirm_order(order_id):
    order = Database.execute_query_one(
        "SELECT * FROM trade_order WHERE id=%s", (order_id,)
    )
    if not order:
        return not_found("订单不存在")
    if order["buyer_id"] != request.current_user["id"]:
        return forbidden("无权操作")
    if order["status"] != 2:
        return conflict("订单状态不允许确认收货")

    try:
        Database.execute_update(
            "UPDATE trade_order SET status=3, complete_time=NOW() WHERE id=%s", (order_id,)
        )
    except Exception:
        return conflict("确认收货失败，请重试")
    return ok("确认收货成功")


@order_api.route("/<int:order_id>/cancel", methods=["PUT"])
@login_required
def cancel_order(order_id):
    order = Database.execute_query_one(
        "SELECT * FROM trade_order WHERE id=%s", (order_id,)
    )
    if not order:
        return not_found("订单不存在")

    current_id = request.current_user["id"]
    if order["buyer_id"] != current_id and order["seller_id"] != current_id:
        return forbidden("无权操作")

    if order["status"] in (3, 4):
        return conflict("订单已完成或已取消")

    sql_list = [
        ("UPDATE trade_order SET status=4 WHERE id=%s", (order_id,))
    ]

    goods = Database.execute_query_one(
        "SELECT status FROM trade_goods WHERE id=%s", (order["goods_id"],)
    )
    if goods and goods["status"] == 2:
        sql_list.append(
            ("UPDATE trade_goods SET status=1 WHERE id=%s", (order["goods_id"],))
        )

    Database.execute_transaction(sql_list)
    return ok("取消成功")


@order_api.route("/buy", methods=["GET"])
@login_required
def buy_orders():
    buyer_id = request.current_user["id"]
    status = request.args.get("status")

    conditions = ["buyer_id=%s"]
    args = [buyer_id]
    if status is not None:
        conditions.append("status=%s")
        args.append(status)

    where_clause = " WHERE " + " AND ".join(conditions)

    count_sql = f"SELECT COUNT(*) as cnt FROM trade_order{where_clause}"
    base_sql = f"SELECT * FROM trade_order{where_clause} ORDER BY create_time DESC"

    result = paginate(request, base_sql, count_sql=count_sql, args=args)
    return ok(data=result)


@order_api.route("/sell", methods=["GET"])
@login_required
def sell_orders():
    seller_id = request.current_user["id"]
    status = request.args.get("status")

    conditions = ["seller_id=%s"]
    args = [seller_id]
    if status is not None:
        conditions.append("status=%s")
        args.append(status)

    where_clause = " WHERE " + " AND ".join(conditions)

    count_sql = f"SELECT COUNT(*) as cnt FROM trade_order{where_clause}"
    base_sql = f"SELECT * FROM trade_order{where_clause} ORDER BY create_time DESC"

    result = paginate(request, base_sql, count_sql=count_sql, args=args)
    return ok(data=result)