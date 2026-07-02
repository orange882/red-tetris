"""统一响应壳（来自 SDD §三 M-003）
- 所有接口返回 (jsonify(...), 200)，业务状态走 code 字段
- HTTP 状态码固定 200 是教学简化
"""
from flask import jsonify

CODE_OK = 200
CODE_BAD_REQUEST = 400
CODE_UNAUTHORIZED = 401
CODE_FORBIDDEN = 403
CODE_SERVER_ERROR = 500


def make_response(code, msg, data=None):
    payload = {"code": code, "msg": msg, "data": data}
    return jsonify(payload), 200  # 教学简化：HTTP 永远 200


def ok(msg="操作成功", data=None):
    return make_response(CODE_OK, msg, data)


def bad_request(msg="参数错误", data=None):
    return make_response(CODE_BAD_REQUEST, msg, data)


def unauthorized(msg="请先登录", data=None):
    return make_response(CODE_UNAUTHORIZED, msg, data)


def forbidden(msg="权限不足，拒绝访问", data=None):
    return make_response(CODE_FORBIDDEN, msg, data)


def server_error(msg="服务器内部错误", data=None):
    return make_response(CODE_SERVER_ERROR, msg, data)
