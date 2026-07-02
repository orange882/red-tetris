from flask import Blueprint, request
from db import Database
from utils.auth import login_required, roles_required
from utils.response import ok, bad_request, not_found, conflict, paginate

admin_api = Blueprint("admin_api", __name__, url_prefix="/api/admin")


@admin_api.route("/report", methods=["GET"])
@login_required
@roles_required([1])
def list_reports():
    status = request.args.get("status")

    conditions = []
    args = []
    if status is not None:
        conditions.append("r.status=%s")
        args.append(status)

    where_clause = (" WHERE " + " AND ".join(conditions)) if conditions else ""

    count_sql = f"SELECT COUNT(*) as cnt FROM trade_report r{where_clause}"
    base_sql = f"""SELECT r.*, g.title as goods_title, u.nickname as reporter_name
        FROM trade_report r
        LEFT JOIN trade_goods g ON r.goods_id=g.id
        LEFT JOIN trade_user u ON r.reporter_id=u.id
        {where_clause} ORDER BY r.create_time DESC"""

    result = paginate(request, base_sql, count_sql=count_sql, args=args if args else None)
    return ok(data=result)


@admin_api.route("/report/<int:report_id>", methods=["PUT"])
@login_required
@roles_required([1])
def handle_report(report_id):
    data = request.json or {}
    action = (data.get("action") or "").strip()
    if action not in ("take_down", "reject"):
        return bad_request("操作无效")

    report = Database.execute_query_one(
        "SELECT * FROM trade_report WHERE id=%s", (report_id,)
    )
    if not report:
        return not_found("举报记录不存在")
    if report["status"] != 0:
        return conflict("举报已处理")

    new_status = 1 if action == "take_down" else 2
    handler_id = request.current_user["id"]

    sql_list = [
        (
            "UPDATE trade_report SET status=%s, handler_id=%s, handle_time=NOW() WHERE id=%s",
            (new_status, handler_id, report_id)
        )
    ]
    if action == "take_down":
        sql_list.append(
            ("UPDATE trade_goods SET status=0 WHERE id=%s", (report["goods_id"],))
        )

    Database.execute_transaction(sql_list)
    return ok("处理成功")


@admin_api.route("/user", methods=["GET"])
@login_required
@roles_required([1])
def list_users():
    status = request.args.get("status")

    conditions = []
    args = []
    if status is not None:
        conditions.append("status=%s")
        args.append(status)

    where_clause = (" WHERE " + " AND ".join(conditions)) if conditions else ""

    count_sql = f"SELECT COUNT(*) as cnt FROM trade_user{where_clause}"
    base_sql = f"""SELECT id, username, nickname, role_type, status, create_time
        FROM trade_user{where_clause} ORDER BY id ASC"""

    result = paginate(request, base_sql, count_sql=count_sql, args=args if args else None)

    for u in result["list"]:
        phone = u.get("phone") or ""
        if phone and len(phone) >= 7:
            u["phone"] = phone[:3] + "****" + phone[-4:]

    return ok(data=result)


@admin_api.route("/user/<int:user_id>/status", methods=["PUT"])
@login_required
@roles_required([1])
def update_user_status(user_id):
    data = request.json or {}
    new_status = data.get("status")
    if new_status not in (0, 1):
        return bad_request("状态值无效")

    if user_id == request.current_user["id"]:
        return bad_request("不能禁用自己")

    Database.execute_update(
        "UPDATE trade_user SET status=%s WHERE id=%s", (new_status, user_id)
    )
    return ok("操作成功")


@admin_api.route("/stats", methods=["GET"])
@login_required
@roles_required([1])
def get_stats():
    user_row = Database.execute_query_one(
        "SELECT COUNT(*) as cnt FROM trade_user WHERE status=1"
    )
    goods_row = Database.execute_query_one(
        "SELECT COUNT(*) as cnt FROM trade_goods WHERE status=1"
    )
    order_row = Database.execute_query_one(
        "SELECT COUNT(*) as cnt FROM trade_order WHERE status=3"
    )
    sales_row = Database.execute_query_one(
        "SELECT IFNULL(SUM(goods_price), 0) as total FROM trade_order WHERE status=3"
    )

    return ok(data={
        "user_count": user_row["cnt"] if user_row else 0,
        "goods_count": goods_row["cnt"] if goods_row else 0,
        "order_count": order_row["cnt"] if order_row else 0,
        "total_sales": float(sales_row["total"]) if sales_row else 0
    })