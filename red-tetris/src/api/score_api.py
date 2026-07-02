from flask import Blueprint, request
from db import Database
from utils.auth import login_required
from utils.response import ok, bad_request, server_error

score_api = Blueprint("score_api", __name__, url_prefix="/api/score")


@score_api.route("/save", methods=["POST"])
@login_required
def save_score():
    user = request.current_user
    data = request.json or {}
    score = data.get("score")
    lines = data.get("lines", 0)
    duration = data.get("duration", 0)
    if score is None or not isinstance(score, int) or score < 0:
        return bad_request("分数参数无效")
    if not isinstance(lines, int) or lines < 0:
        return bad_request("消行数或时长参数无效")
    if not isinstance(duration, int) or duration < 0:
        return bad_request("消行数或时长参数无效")
    sql = "INSERT INTO t_score (user_id, score, lines, duration) VALUES (%s, %s, %s, %s)"
    row_count, _ = Database.execute_update(sql, (user["id"], score, lines, duration))
    if row_count > 0:
        return ok("保存成功")
    return server_error("保存失败")


@score_api.route("/list", methods=["GET"])
@login_required
def score_list():
    user = request.current_user
    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 10))
    except (ValueError, TypeError):
        page = 1
        limit = 10
    if page < 1:
        page = 1
    if limit < 1 or limit > 50:
        limit = 10
    offset = (page - 1) * limit
    sql_count = "SELECT COUNT(*) as total FROM t_score WHERE user_id=%s"
    result = Database.execute_query_one(sql_count, (user["id"],))
    total = result["total"] if result else 0
    sql_list = "SELECT id, score, lines, duration, create_time FROM t_score WHERE user_id=%s ORDER BY create_time DESC LIMIT %s OFFSET %s"
    list_data = Database.execute_query(sql_list, (user["id"], limit, offset))
    for item in list_data:
        if item.get("create_time"):
            item["create_time"] = str(item["create_time"])
    return ok("获取成功", {"total": total, "list": list_data})


@score_api.route("/best", methods=["GET"])
@login_required
def best_score():
    user = request.current_user
    sql = "SELECT MAX(score) as best_score, MAX(lines) as best_lines FROM t_score WHERE user_id=%s"
    result = Database.execute_query_one(sql, (user["id"],))
    if not result or result["best_score"] is None:
        return ok("暂无记录", {"best_score": 0, "best_lines": 0})
    return ok("获取成功", {"best_score": result["best_score"], "best_lines": result["best_lines"]})