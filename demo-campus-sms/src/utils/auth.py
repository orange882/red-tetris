"""鉴权装饰器（来自 SDD §四 M-004）
- @login_required: Token 校验，挂 request.current_user
- @roles_required([1,2]): 角色校验
"""
from functools import wraps
from flask import request
from utils.response import unauthorized, forbidden

# 内存 Token 存储（教学简化，重启失效）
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
            return unauthorized("Token 已过期或无效，请重新登录")
        request.current_user = TOKEN_STORE[token]
        return f(*args, **kwargs)
    return decorated


def roles_required(allowed_roles):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not hasattr(request, "current_user"):
                return unauthorized("未登录")
            if request.current_user.get("role_type") not in allowed_roles:
                return forbidden()
            return f(*args, **kwargs)
        return decorated
    return decorator
