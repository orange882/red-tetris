import os
import hashlib
from flask import Flask, send_from_directory, redirect
from flask_cors import CORS
from config import Config
from db import Database
from utils.auth import TOKEN_STORE

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "static")


def get_sha256(password):
    return hashlib.sha256((password + Config.PASSWORD_SALT).encode("utf-8")).hexdigest()


def create_app():
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    CORS(app)

    from api.user_api import user_api
    from api.score_api import score_api
    from api.admin_api import admin_api
    app.register_blueprint(user_api)
    app.register_blueprint(score_api)
    app.register_blueprint(admin_api)

    @app.route("/")
    def index():
        return redirect("/login.html")

    @app.route("/<path:filename>")
    def serve_static(filename):
        return send_from_directory(FRONTEND_DIR, filename)

    @app.errorhandler(404)
    def not_found(e):
        return {"code": 404, "msg": "资源不存在", "data": None}, 200

    @app.errorhandler(500)
    def internal_error(e):
        return {"code": 500, "msg": "服务器内部错误", "data": None}, 200

    return app


if __name__ == "__main__":
    app = create_app()
    print(f"[红色方块] 服务启动中... http://0.0.0.0:{Config.PORT}")
    app.run(host="0.0.0.0", port=Config.PORT, debug=True)