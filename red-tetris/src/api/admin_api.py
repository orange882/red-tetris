from flask import Blueprint, request
from db import Database
from utils.auth import login_required, admin_required
from utils.response import ok

admin_api = Blueprint("admin_api", __name__, url_prefix="/api/admin")


@admin_api.route("/users", methods=["GET"])
@login_required
@admin_required
def admin_users():
    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 20))
    except (ValueError, TypeError):
        page = 1
        limit = 20
    if page < 1:
        page = 1
    if limit < 1 or limit > 100:
        limit = 20
    offset = (page - 1) * limit
    sql_count = "SELECT COUNT(*) as total FROM t_user"
    result = Database.execute_query_one(sql_count)
    total = result["total"] if result else 0
    sql_list = "SELECT id, username, role_type, status, create_time FROM t_user ORDER BY id LIMIT %s OFFSET %s"
    list_data = Database.execute_query(sql_list, (limit, offset))
    for item in list_data:
        if item.get("create_time"):
            item["create_time"] = str(item["create_time"])
    return ok("获取成功", {"total": total, "list": list_data})


@admin_api.route("/scores", methods=["GET"])
@login_required
@admin_required
def admin_scores():
    try:
        page = int(request.args.get("page", 1))
        limit = int(request.args.get("limit", 20))
    except (ValueError, TypeError):
        page = 1
        limit = 20
    if page < 1:
        page = 1
    if limit < 1 or limit > 100:
        limit = 20
    offset = (page - 1) * limit
    sql_count = "SELECT COUNT(*) as total FROM t_score"
    result = Database.execute_query_one(sql_count)
    total = result["total"] if result else 0
    sql_list = "SELECT s.id, u.username, s.score, s.lines, s.duration, s.create_time FROM t_score s JOIN t_user u ON s.user_id=u.id ORDER BY s.create_time DESC LIMIT %s OFFSET %s"
    list_data = Database.execute_query(sql_list, (limit, offset))
    for item in list_data:
        if item.get("create_time"):
            item["create_time"] = str(item["create_time"])
    return ok("获取成功", {"total": total, "list": list_data})