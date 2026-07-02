from flask import jsonify

CODE_OK = 200
CODE_BAD_REQUEST = 400
CODE_UNAUTHORIZED = 401
CODE_FORBIDDEN = 403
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


def server_error(msg="服务器内部错误", data=None):
    return make_response(CODE_SERVER_ERROR, msg, data)