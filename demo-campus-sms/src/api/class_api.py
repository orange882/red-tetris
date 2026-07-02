"""班级查询 API（M-008）"""
from flask import Blueprint
from db import Database
from utils.auth import login_required
from utils.response import ok


class_api = Blueprint("class_api", __name__, url_prefix="/api/class")


@class_api.route("/list", methods=["GET"])
@login_required
def list_classes():
    sql = """
        SELECT c.id, c.class_name, c.class_no, c.teacher_id
        FROM class_info c
        ORDER BY c.id ASC
    """
    rows = Database.execute_query(sql)
    return ok("查询成功", rows)
