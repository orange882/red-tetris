from flask import Blueprint, request
from db import Database
from utils.auth import login_required
from utils.response import ok, bad_request, not_found, conflict

report_api = Blueprint("report_api", __name__, url_prefix="/api/report")


@report_api.route("", methods=["POST"])
@login_required
def create_report():
    data = request.json or {}
    goods_id = data.get("goods_id")
    reason = (data.get("reason") or "").strip()

    if not goods_id or not reason:
        return bad_request("商品ID和举报原因不能为空")

    goods = Database.execute_query_one(
        "SELECT id FROM trade_goods WHERE id=%s", (goods_id,)
    )
    if not goods:
        return not_found("商品不存在")

    user_id = request.current_user["id"]
    existing = Database.execute_query_one(
        "SELECT id FROM trade_report WHERE goods_id=%s AND reporter_id=%s AND status=0",
        (goods_id, user_id)
    )
    if existing:
        return conflict("您已举报过该商品，请等待处理")

    Database.execute_update(
        "INSERT INTO trade_report (goods_id, reporter_id, reason) VALUES (%s, %s, %s)",
        (goods_id, user_id, reason)
    )
    return ok("举报成功")