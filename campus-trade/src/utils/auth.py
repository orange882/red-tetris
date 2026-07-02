import time
import uuid
from functools import wraps
from flask import request
from utils.response import unauthorized, forbidden

TOKEN_STORE = {}
TOKEN_EXPIRE_SECONDS = 86400


def generate_token(user_dict):
    token = uuid.uuid4().hex
    TOKEN_STORE[token] = {
        "user": dict(user_dict),
        "expire_at": time.time() + TOKEN_EXPIRE_SECONDS
    }
    return token


def revoke_token(token):
    TOKEN_STORE.pop(token, None)


def _clean_expired():
    now = time.time()
    expired = [k for k, v in TOKEN_STORE.items() if v["expire_at"] < now]
    for k in expired:
        del TOKEN_STORE[k]


def _get_user_by_token(token):
    _clean_expired()
    entry = TOKEN_STORE.get(token)
    if not entry:
        return None
    if entry["expire_at"] < time.time():
        del TOKEN_STORE[token]
        return None
    return entry["user"]


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization", "")
        if not token:
            return unauthorized("请先登录")
        if token.startswith("Bearer "):
            token = token[7:]
        user = _get_user_by_token(token)
        if not user:
            return unauthorized("Token 已过期或无效")
        request.current_user = user
        return f(*args, **kwargs)
    return decorated


def roles_required(allowed_roles):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not hasattr(request, "current_user"):
                return unauthorized("未登录")
            if request.current_user.get("role_type") not in allowed_roles:
                return forbidden("权限不足")
            return f(*args, **kwargs)
        return decorated
    return decorator