"""
app.routes
~~~~~~~~~~
플라스크 블루프린트들을 한곳에 묶어 애플리케이션 인스턴스에 등록한다.
chat.py 안의 Socket.IO 네임스페이스도 여기서 함께 연결한다.
"""

from flask import Flask, Blueprint, redirect, url_for
from flask_socketio import SocketIO

# 각 하위 모듈에서 가져올 블루프린트 / 네임스페이스
from .auth   import bp as auth_bp, login_manager
from .search import bp as search_bp
from .match  import bp as match_bp
from .chat   import bp as chat_bp, ChatNamespace   # Socket.IO 네임스페이스 클래스

__all__ = ("init_routes", "login_manager")

# ────────────────────────────────────────────────────────────
# 홈(“/”) → 탐색 페이지 리다이렉트용 블루프린트
# ────────────────────────────────────────────────────────────
bp_root = Blueprint("home", __name__)

@bp_root.route("/")
def home():
    """처음 접속 시 /search 로 이동 (로그인 필요 시 자동으로 로그인 화면)"""
    return redirect(url_for("search.main"))

# ────────────────────────────────────────────────────────────
# 블루프린트 · 네임스페이스 등록 함수
# ────────────────────────────────────────────────────────────
def init_routes(app: Flask, socketio: SocketIO) -> None:
    """
    모든 블루프린트와 Socket.IO 네임스페이스를 애플리케이션에 등록한다.
    """
    # ----- REST / HTML 블루프린트 -----
    app.register_blueprint(bp_root)    # /
    app.register_blueprint(auth_bp)    # /auth/*
    app.register_blueprint(search_bp)  # /search/*
    app.register_blueprint(match_bp)   # /match/*
    app.register_blueprint(chat_bp)    # /chat/*

    # ----- WebSocket 네임스페이스 -----
    socketio.on_namespace(ChatNamespace("/ws/chat"))
