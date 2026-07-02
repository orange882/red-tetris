from functools import wraps
from flask import request
from utils.response import unauthorized, forbidden

TOKEN_STORE = {}


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization", "")
        if not token:
            return unauthorized("请先登录")
        if token.startswith("Bearer "):
            token = token[7:]
        if token not in TOKEN_STORE:
            return unauthorized("Token已过期或无效")
        request.current_user = TOKEN_STORE[token]
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not hasattr(request, "current_user"):
            return unauthorized("未登录")
        if request.current_user.get("role_type") != 1:
            return forbidden("权限不足")
        return f(*args, **kwargs)
    return decorated