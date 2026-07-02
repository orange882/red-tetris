import uuid
import hashlib
from flask import Blueprint, request
from db import Database
from config import Config
from utils.auth import login_required, TOKEN_STORE
from utils.response import ok, bad_request, server_error

user_api = Blueprint("user_api", __name__, url_prefix="/api/user")


def get_sha256(password):
    return hashlib.sha256((password + Config.PASSWORD_SALT).encode("utf-8")).hexdigest()


@user_api.route("/register", methods=["POST"])
def register():
    data = request.json or {}
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()
    if not username or not password:
        return bad_request("用户名和密码不能为空")
    if len(username) < 2 or len(username) > 30:
        return bad_request("用户名长度需2-30个字符")
    if len(password) < 4:
        return bad_request("密码长度至少4个字符")
    sql_check = "SELECT id FROM t_user WHERE username=%s"
    existing = Database.execute_query_one(sql_check, (username,))
    if existing:
        return bad_request("用户名已存在")
    pwd_hash = get_sha256(password)
    sql_insert = "INSERT INTO t_user (username, password) VALUES (%s, %s)"
    row_count, _ = Database.execute_update(sql_insert, (username, pwd_hash))
    if row_count > 0:
        return ok("注册成功")
    return server_error("注册失败")


@user_api.route("/login", methods=["POST"])
def login():
    data = request.json or {}
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()
    if not username or not password:
        return bad_request("用户名和密码不能为空")
    pwd_hash = get_sha256(password)
    sql = "SELECT id, username, role_type, status FROM t_user WHERE username=%s AND password=%s"
    user = Database.execute_query_one(sql, (username, pwd_hash))
    if not user:
        return bad_request("用户名或密码错误")
    if user["status"] == 0:
        return bad_request("账户已禁用")
    token = uuid.uuid4().hex
    TOKEN_STORE[token] = {
        "id": user["id"],
        "username": user["username"],
        "role_type": user["role_type"]
    }
    return ok("登录成功", {
        "token": token,
        "username": user["username"],
        "role_type": user["role_type"]
    })


@user_api.route("/logout", methods=["POST"])
@login_required
def logout():
    token = request.headers.get("Authorization", "")
    if token.startswith("Bearer "):
        token = token[7:]
    if token in TOKEN_STORE:
        del TOKEN_STORE[token]
    return ok("已退出")


@user_api.route("/info", methods=["GET"])
@login_required
def user_info():
    user = request.current_user
    return ok("获取成功", {
        "id": user["id"],
        "username": user["username"],
        "role_type": user["role_type"]
    })