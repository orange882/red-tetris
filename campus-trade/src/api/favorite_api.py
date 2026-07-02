from flask import Blueprint, request
from db import Database
from utils.auth import login_required
from utils.response import ok, bad_request, conflict, not_found, paginate

favorite_api = Blueprint("favorite_api", __name__, url_prefix="/api")


@favorite_api.route("/favorite", methods=["POST"])
@login_required
def add_favorite():
    data = request.json or {}
    goods_id = data.get("goods_id")
    if not goods_id:
        return bad_request("商品ID不能为空")

    goods = Database.execute_query_one(
        "SELECT id FROM trade_goods WHERE id=%s", (goods_id,)
    )
    if not goods:
        return not_found("商品不存在")

    user_id = request.current_user["id"]
    existing = Database.execute_query_one(
        "SELECT id FROM trade_favorite WHERE user_id=%s AND goods_id=%s",
        (user_id, goods_id)
    )
    if existing:
        return conflict("已收藏")

    try:
        Database.execute_update(
            "INSERT INTO trade_favorite (user_id, goods_id) VALUES (%s, %s)",
            (user_id, goods_id)
        )
    except Exception:
        return conflict("收藏失败，请重试")
    return ok("收藏成功")


@favorite_api.route("/favorite/<int:goods_id>", methods=["DELETE"])
@login_required
def remove_favorite(goods_id):
    user_id = request.current_user["id"]
    try:
        Database.execute_update(
            "DELETE FROM trade_favorite WHERE user_id=%s AND goods_id=%s",
            (user_id, goods_id)
        )
    except Exception:
        return conflict("取消收藏失败，请重试")
    return ok("取消收藏")


@favorite_api.route("/favorite", methods=["GET"])
@login_required
def list_favorites():
    user_id = request.current_user["id"]

    count_sql = "SELECT COUNT(*) as cnt FROM trade_favorite WHERE user_id=%s"
    base_sql = """SELECT f.create_time as fav_time, g.*
        FROM trade_favorite f LEFT JOIN trade_goods g ON f.goods_id=g.id
        WHERE f.user_id=%s ORDER BY f.create_time DESC"""

    result = paginate(request, base_sql, count_sql=count_sql, args=[user_id])
    return ok(data=result)


@favorite_api.route("/follow", methods=["POST"])
@login_required
def add_follow():
    data = request.json or {}
    seller_id = data.get("seller_id")
    if not seller_id:
        return bad_request("卖家ID不能为空")

    follower_id = request.current_user["id"]
    if seller_id == follower_id:
        return bad_request("不能关注自己")

    user = Database.execute_query_one(
        "SELECT id FROM trade_user WHERE id=%s", (seller_id,)
    )
    if not user:
        return not_found("用户不存在")

    existing = Database.execute_query_one(
        "SELECT id FROM trade_follow WHERE follower_id=%s AND following_id=%s",
        (follower_id, seller_id)
    )
    if existing:
        return conflict("已关注")

    try:
        Database.execute_update(
            "INSERT INTO trade_follow (follower_id, following_id) VALUES (%s, %s)",
            (follower_id, seller_id)
        )
    except Exception:
        return conflict("关注失败，请重试")
    return ok("关注成功")


@favorite_api.route("/follow/<int:seller_id>", methods=["DELETE"])
@login_required
def remove_follow(seller_id):
    follower_id = request.current_user["id"]
    try:
        Database.execute_update(
            "DELETE FROM trade_follow WHERE follower_id=%s AND following_id=%s",
            (follower_id, seller_id)
        )
    except Exception:
        return conflict("取消关注失败，请重试")
    return ok("取消关注")


@favorite_api.route("/follow", methods=["GET"])
@login_required
def list_follows():
    follower_id = request.current_user["id"]

    count_sql = "SELECT COUNT(*) as cnt FROM trade_follow WHERE follower_id=%s"
    base_sql = """SELECT f.create_time as follow_time, u.id, u.nickname, u.avatar
        FROM trade_follow f LEFT JOIN trade_user u ON f.following_id=u.id
        WHERE f.follower_id=%s ORDER BY f.create_time DESC"""

    result = paginate(request, base_sql, count_sql=count_sql, args=[follower_id])
    return ok(data=result)