from flask import jsonify

CODE_OK = 200
CODE_BAD_REQUEST = 400
CODE_UNAUTHORIZED = 401
CODE_FORBIDDEN = 403
CODE_NOT_FOUND = 404
CODE_CONFLICT = 409
CODE_SERVER_ERROR = 500


def make_response(code, msg, data=None):
    return jsonify({"code": code, "msg": msg, "data": data}), 200


def ok(msg="操作成功", data=None):
    return make_response(CODE_OK, msg, data)


def bad_request(msg="参数错误", data=None):
    return make_response(CODE_BAD_REQUEST, msg, data)


def unauthorized(msg="请先登录", data=None):
    return make_response(CODE_UNAUTHORIZED, msg, data)


def forbidden(msg="权限不足", data=None):
    return make_response(CODE_FORBIDDEN, msg, data)


def not_found(msg="资源不存在", data=None):
    return make_response(CODE_NOT_FOUND, msg, data)


def conflict(msg="业务冲突", data=None):
    return make_response(CODE_CONFLICT, msg, data)


def server_error(msg="服务器内部错误", data=None):
    return make_response(CODE_SERVER_ERROR, msg, data)


def paginate(request, base_sql, count_sql=None, args=None, default_limit=10):
    page = request.args.get("page", 1, type=int)
    limit = request.args.get("limit", default_limit, type=int)
    if page < 1:
        page = 1
    if limit < 1 or limit > 50:
        limit = default_limit
    offset = (page - 1) * limit

    from db import Database

    if count_sql is None:
        count_sql = f"SELECT COUNT(*) as cnt FROM ({base_sql}) AS _t"

    total_row = Database.execute_query_one(count_sql, tuple(args) if args else None)
    total = total_row["cnt"] if total_row else 0

    list_sql = f"{base_sql} LIMIT %s OFFSET %s"
    list_args = (tuple(args) if args else ()) + (limit, offset)
    rows = Database.execute_query(list_sql, list_args)

    return {"total": total, "list": rows}