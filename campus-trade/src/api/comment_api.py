from flask import Blueprint, request
from db import Database
from utils.auth import login_required
from utils.response import ok, bad_request, not_found, paginate

comment_api = Blueprint("comment_api", __name__, url_prefix="/api/comment")


@comment_api.route("", methods=["POST"])
@login_required
def add_comment():
    data = request.json or {}
    goods_id = data.get("goods_id")
    content = (data.get("content") or "").strip()
    reply_to = data.get("reply_to")

    if not goods_id or not content:
        return bad_request("商品ID和内容不能为空")
    if len(content) > 500:
        return bad_request("评论内容不能超过500字")

    goods = Database.execute_query_one(
        "SELECT id FROM trade_goods WHERE id=%s", (goods_id,)
    )
    if not goods:
        return not_found("商品不存在")

    if reply_to is not None:
        parent = Database.execute_query_one(
            "SELECT id FROM trade_comment WHERE id=%s", (reply_to,)
        )
        if not parent:
            return not_found("被回复的评论不存在")

    user_id = request.current_user["id"]
    Database.execute_update(
        "INSERT INTO trade_comment (goods_id, user_id, content, reply_to) VALUES (%s, %s, %s, %s)",
        (goods_id, user_id, content, reply_to)
    )
    return ok("评论成功")


@comment_api.route("", methods=["GET"])
def list_comments():
    goods_id = request.args.get("goods_id")
    if not goods_id:
        return bad_request("商品ID不能为空")

    count_sql = "SELECT COUNT(*) as cnt FROM trade_comment WHERE goods_id=%s"
    base_sql = """SELECT c.*, u.nickname as user_name
        FROM trade_comment c LEFT JOIN trade_user u ON c.user_id=u.id
        WHERE c.goods_id=%s ORDER BY c.create_time ASC"""

    result = paginate(request, base_sql, count_sql=count_sql, args=[goods_id], default_limit=20)
    return ok(data=result)