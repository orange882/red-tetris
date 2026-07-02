"""学生管理 API（来自 SDD §六 M-006）"""
from flask import Blueprint, request
from db import Database
from utils.auth import login_required, roles_required
from utils.response import ok, bad_request, server_error
from utils.auth import get_sha256  # 复用 auth 的哈希函数
import hashlib
from config import Config


def _sha256(p):
    return hashlib.sha256((p + Config.PASSWORD_SALT).encode()).hexdigest()


student_api = Blueprint("student_api", __name__, url_prefix="/api/student")


@student_api.route("/list", methods=["GET"])
@login_required
def list_students():
    page = request.args.get("page", 1, type=int)
    limit = request.args.get("limit", 10, type=int)
    offset = (page - 1) * limit
    student_name = request.args.get("student_name", "")
    class_id = request.args.get("class_id", type=int)

    where = ["1=1"]
    args = []
    if student_name:
        where.append("s.student_name LIKE %s")
        args.append(f"%{student_name}%")
    if class_id:
        where.append("s.class_id = %s")
        args.append(class_id)

    # 学生角色自动只看自己
    current = request.current_user
    if current["role_type"] == 3:
        where.append("s.student_no = %s")
        args.append(current["username"])

    where_str = " AND ".join(where)

    # 总数
    count_sql = f"SELECT COUNT(*) AS total FROM student_info s WHERE {where_str}"
    total_res = Database.execute_query_one(count_sql, tuple(args))
    total = total_res["total"] if total_res else 0

    # 列表
    list_sql = f"""
        SELECT s.id, s.student_no, s.student_name, s.class_id, c.class_name
        FROM student_info s
        LEFT JOIN class_info c ON s.class_id = c.id
        WHERE {where_str}
        ORDER BY s.id DESC LIMIT %s OFFSET %s
    """
    rows = Database.execute_query(list_sql, tuple(args + [limit, offset]))
    return ok("查询成功", {"total": total, "list": rows})


@student_api.route("/add", methods=["POST"])
@login_required
@roles_required([1, 2])  # 管理员/教师
def add_student():
    data = request.get_json(silent=True) or {}
    student_no = data.get("student_no", "").strip()
    student_name = data.get("student_name", "").strip()
    class_id = data.get("class_id")
    phone = data.get("phone", "")

    if not student_no or not student_name or not class_id:
        return bad_request("学号、姓名、班级不能为空")

    # 检测学号是否重复
    if Database.execute_query_one("SELECT id FROM student_info WHERE student_no=%s", (student_no,)):
        return bad_request("该学号已录入，无法重复录入")

    # 检测班级是否存在
    if not Database.execute_query_one("SELECT id FROM class_info WHERE id=%s", (class_id,)):
        return bad_request("选定的班级不存在")

    # 事务：先建用户账号，再建学生档案
    pwd_hash = _sha256(student_no)  # 默认密码 = 学号
    sql_list = [
        ("INSERT INTO sys_user (username, password, real_name, role_type, phone) VALUES (%s, %s, %s, 3, %s)",
         (student_no, pwd_hash, student_name, phone)),
    ]
    if not Database.execute_transaction(sql_list):
        return server_error("建账号失败")

    # 拿到 user_id
    user = Database.execute_query_one("SELECT id FROM sys_user WHERE username=%s", (student_no,))
    if not user:
        return server_error("建账号后查不到")

    sql_list2 = [
        ("INSERT INTO student_info (student_no, student_name, class_id, user_id) VALUES (%s, %s, %s, %s)",
         (student_no, student_name, class_id, user["id"])),
    ]
    if not Database.execute_transaction(sql_list2):
        return server_error("建档案失败")

    return ok("学生建档成功并已自动分配账号")
