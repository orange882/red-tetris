"""公告 API（M-009）"""
from flask import Blueprint, request
from db import Database
from utils.auth import login_required, roles_required
from utils.response import ok, bad_request


notice_api = Blueprint("notice_api", __name__, url_prefix="/api/notice")


@notice_api.route("/list", methods=["GET"])
@login_required
def list_notices():
    sql = """
        SELECT n.id, n.title, n.content, n.create_user, n.create_time
        FROM sys_notice n
        ORDER BY n.create_time DESC LIMIT 50
    """
    rows = Database.execute_query(sql)
    return ok("查询成功", rows)


@notice_api.route("/add", methods=["POST"])
@login_required
@roles_required([1, 2])  # 管理员/教师
def add_notice():
    data = request.get_json(silent=True) or {}
    title = data.get("title", "").strip()
    content = data.get("content", "").strip()

    if not title or not content:
        return bad_request("公告标题和内容不能为空")

    _, _ = Database.execute_update(
        "INSERT INTO sys_notice (title, content, create_user) VALUES (%s, %s, %s)",
        (title, content, request.current_user["id"]),
    )
    return ok("公告发布成功")
