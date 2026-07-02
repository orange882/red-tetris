import os
import sys
import logging
import webbrowser
import threading
from flask import Flask
from flask_cors import CORS
from config import Config
from utils.response import ok

logging.basicConfig(level=logging.INFO)


def _resolve_static_folder():
    if getattr(sys, 'frozen', False):
        return os.path.join(sys._MEIPASS, 'static')
    return os.path.join(os.path.dirname(__file__), '..', 'static')


def create_app():
    static_folder = _resolve_static_folder()
    app = Flask(__name__, static_folder=static_folder, static_url_path="/static")
    app.config.from_object(Config)
    CORS(app)

    from api.user_api import user_api
    from api.goods_api import goods_api
    from api.category_api import category_api
    from api.order_api import order_api
    from api.comment_api import comment_api
    from api.favorite_api import favorite_api
    from api.admin_api import admin_api
    from api.report_api import report_api

    app.register_blueprint(user_api)
    app.register_blueprint(goods_api)
    app.register_blueprint(category_api)
    app.register_blueprint(order_api)
    app.register_blueprint(comment_api)
    app.register_blueprint(favorite_api)
    app.register_blueprint(admin_api)
    app.register_blueprint(report_api)

    @app.route("/")
    def index():
        return app.send_static_file("index.html")

    return app


def _open_browser(host, port):
    import time
    time.sleep(1.5)
    webbrowser.open(f"http://{host}:{port}/static/index.html")


if __name__ == "__main__":
    os.environ["DB_ENGINE"] = "sqlite"

    db_path = os.path.join(os.path.dirname(__file__), "..", "campus_trade.db")
    if not os.path.exists(db_path):
        from init_db_sqlite import init_db
        init_db()

    app = create_app()
    host = "0.0.0.0"
    port = Config.PORT
    threading.Thread(target=_open_browser, args=(host, port), daemon=True).start()
    print(f"\n  校园二手交易平台已启动！")
    print(f"  本机访问: http://127.0.0.1:{port}/static/index.html")
    print(f"  局域网访问: http://<你的IP>:{port}/static/index.html")
    print(f"  按 Ctrl+C 停止服务器\n")
    app.run(host=host, port=port, debug=False)