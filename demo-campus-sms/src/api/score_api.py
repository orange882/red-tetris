"""成绩管理 API（来自 SDD 附录 M-007）"""
from flask import Blueprint, request
from db import Database
from utils.auth import login_required, roles_required
from utils.response import ok, bad_request


score_api = Blueprint("score_api", __name__, url_prefix="/api/score")


@score_api.route("/list", methods=["GET"])
@login_required
def list_scores():
    subject_name = request.args.get("subject_name", "")
    exam_term = request.args.get("exam_term", "")

    where = ["1=1"]
    args = []

    current = request.current_user
    if current["role_type"] == 3:
        # 学生只能看自己
        where.append("s.student_no = %s")
        args.append(current["username"])
    if subject_name:
        where.append("sc.subject_name = %s")
        args.append(subject_name)
    if exam_term:
        where.append("sc.exam_term = %s")
        args.append(exam_term)

    where_str = " AND ".join(where)
    sql = f"""
        SELECT sc.id, sc.subject_name, sc.score, sc.exam_term,
               s.student_name, s.student_no
        FROM student_score sc
        INNER JOIN student_info s ON sc.student_id = s.id
        WHERE {where_str}
        ORDER BY sc.id DESC LIMIT 100
    """
    rows = Database.execute_query(sql, tuple(args))
    return ok("查询成功", rows)


@score_api.route("/add", methods=["POST"])
@login_required
@roles_required([1, 2])  # 管理员/教师
def add_score():
    data = request.get_json(silent=True) or {}
    student_id = data.get("student_id")
    subject_name = data.get("subject_name", "").strip()
    score = data.get("score")
    exam_term = data.get("exam_term", "").strip()

    if not student_id or not subject_name or score is None or not exam_term:
        return bad_request("学生ID、科目、成绩、考试学期不能为空")

    # 校验学生存在
    if not Database.execute_query_one("SELECT id FROM student_info WHERE id=%s", (student_id,)):
        return bad_request("找不到该学生信息")

    # 校验成绩范围
    try:
        score_val = float(score)
        if score_val < 0 or score_val > 100:
            return bad_request("成绩必须在 0 到 100 之间")
    except (TypeError, ValueError):
        return bad_request("成绩数据格式不正确")

    # 录入（靠 UNIQUE 索引防重复）
    row_count, _ = Database.execute_update(
        "INSERT INTO student_score (student_id, subject_name, score, exam_term) VALUES (%s, %s, %s, %s)",
        (student_id, subject_name, score_val, exam_term),
    )
    if row_count == 0:
        return bad_request("该生该学期的科目成绩已经录入，不可重复录入")
    return ok("成绩录入成功")
