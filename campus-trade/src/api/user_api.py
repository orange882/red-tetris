import uuid
import hashlib
from flask import Blueprint, request
from db import Database
from config import Config
from utils.auth import login_required, generate_token, revoke_token, TOKEN_STORE
from utils.response import ok, bad_request, conflict, not_found, server_error

user_api = Blueprint("user_api", __name__, url_prefix="/api/user")


def get_sha256(password):
    return hashlib.sha256((password + Config.PASSWORD_SALT).encode("utf-8")).hexdigest()


def mask_phone(phone):
    if phone and len(phone) >= 7:
        return phone[:3] + "****" + phone[-4:]
    return phone


@user_api.route("/register", methods=["POST"])
def register():
    data = request.json or {}
    username = (data.get("username") or "").strip()
    password = (data.get("password") or "").strip()
    nickname = (data.get("nickname") or "").strip()

    if not username or not password:
        return bad_request("用户名和密码不能为空")
    if len(password) < 6:
        return bad_request("密码长度不能少于6位")

    existing = Database.execute_query_one(
        "SELECT id FROM trade_user WHERE username=%s", (username,)
    )
    if existing:
        return conflict("用户名已注册")

    pwd_hash = get_sha256(password)
    final_nickname = nickname or ("用户" + username[-4:])
    try:
        _, user_id = Database.execute_update(
            "INSERT INTO trade_user (username, password, nickname) VALUES (%s, %s, %s)",
            (username, pwd_hash, final_nickname)
        )
    except Exception:
        return server_error("注册失败，请重试")
    return ok("注册成功", {"id": user_id})


@user_api.route("/login", methods=["POST"])
def login():
    data = request.json or {}
    username = (data.get("username") or "").strip()
    password = (data.get("password") or "").strip()

    if not username or not password:
        return bad_request("用户名和密码不能为空")

    pwd_hash = get_sha256(password)
    user = Database.execute_query_one(
        "SELECT id, username, nickname, role_type, status FROM trade_user WHERE username=%s AND password=%s",
        (username, pwd_hash)
    )
    if not user:
        return bad_request("用户名或密码错误")
    if user["status"] == 0:
        return bad_request("账户已禁用")

    token = generate_token(user)
    return ok("登录成功", {"token": token, "user": user})


@user_api.route("/logout", methods=["POST"])
@login_required
def logout():
    token = request.headers.get("Authorization", "")
    if token.startswith("Bearer "):
        token = token[7:]
    revoke_token(token)
    return ok("已退出登录")


@user_api.route("/info", methods=["GET"])
@login_required
def user_info():
    user_id = request.current_user["id"]
    user = Database.execute_query_one(
        "SELECT id, username, nickname, avatar, phone, role_type, create_time FROM trade_user WHERE id=%s",
        (user_id,)
    )
    if not user:
        return not_found("用户不存在")
    user["phone"] = mask_phone(user.get("phone") or "")
    return ok(data=user)


@user_api.route("/profile", methods=["PUT"])
@login_required
def update_profile():
    data = request.json or {}
    user_id = request.current_user["id"]
    nickname = (data.get("nickname") or "").strip()
    phone = (data.get("phone") or "").strip()

    if not nickname and not phone:
        return bad_request("至少修改一项")

    updates = []
    args = []
    if nickname:
        updates.append("nickname=%s")
        args.append(nickname)
    if phone:
        updates.append("phone=%s")
        args.append(phone)
    args.append(user_id)

    sql = "UPDATE trade_user SET " + ", ".join(updates) + " WHERE id=%s"
    try:
        Database.execute_update(sql, tuple(args))
    except Exception:
        return server_error("修改失败，请重试")
    return ok("修改成功")