"""Flask 主程序（M-005）
- API-001 用户登录
- 全局异常兜底
- 8 个业务接口通过 Blueprint 注册
"""
import hashlib
import uuid
from flask import Flask, request, jsonify
from flask_cors import CORS

from config import Config
from db import Database
from utils.auth import TOKEN_STORE, login_required
from utils.response import ok, bad_request, make_response, server_error

from api.student_api import student_api
from api.score_api import score_api
from api.class_api import class_api
from api.notice_api import notice_api


def _sha256(password: str) -> str:
    return hashlib.sha256((password + Config.PASSWORD_SALT).encode()).hexdigest()


app = Flask(__name__)
CORS(app)


# ============ API-001 用户登录 ============
@app.route("/api/user/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return bad_request("用户名和密码不能为空")

    pwd_hash = _sha256(password)
    user = Database.execute_query_one(
        "SELECT id, username, real_name, role_type, status FROM sys_user WHERE username=%s AND password=%s",
        (username, pwd_hash),
    )
    if not user:
        return bad_request("用户名或密码错误")
    if user["status"] == 0:
        return bad_request("该账户已被禁用，请联系管理员")

    token = uuid.uuid4().hex
    TOKEN_STORE[token] = {
        "id": user["id"],
        "username": user["username"],
        "real_name": user["real_name"],
        "role_type": user["role_type"],
    }
    return ok("登录成功", {"token": token, **user})


# ============ 服务心跳 ============
@app.route("/")
def index():
    return ok("campus_sms_demo 启动成功", "AI-SDD 5 阶段工作流 demo")


# ============ 注册 Blueprint ============
app.register_blueprint(student_api)
app.register_blueprint(score_api)
app.register_blueprint(class_api)
app.register_blueprint(notice_api)


# ============ 全局异常兜底 ============
@app.errorhandler(Exception)
def handle_unexpected(e):
    return server_error(f"未捕获异常: {e}")


if __name__ == "__main__":
    if not Config.DB_PASSWORD:
        print("⚠️  请先编辑 src/config.py 设置 DB_PASSWORD")
    else:
        print(f"====== 启动 campus_sms_demo on port {Config.PORT} ======")
        app.run(host="0.0.0.0", port=Config.PORT, debug=Config.DEBUG)
