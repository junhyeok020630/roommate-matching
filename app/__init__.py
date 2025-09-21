"""
app/__init__.py
---------------
Flask 애플리케이션 팩토리.

1. config.Config 로드
2. Flask + SocketIO 인스턴스 생성
3. 로그인 매니저(LoginManager) 활성화
4. 블루프린트·네임스페이스 등록 (app.routes.init_routes)
"""

from __future__ import annotations

from flask import Flask
from flask_socketio import SocketIO

# 설정 클래스
from config import Config          # <-- config.py 에서 가져옴

# Blueprints & LoginManager 는 routes 패키지 내부에서 가져온다
from app.routes import init_routes, login_manager


# ──────────────────────────────────────────────────────────
# 팩토리 함수
# ──────────────────────────────────────────────────────────
def create_app() -> tuple[Flask, SocketIO]:
    """
    Flask 애플리케이션과 SocketIO 인스턴스를 초기화하여 반환한다.
    (개발 · 테스트 · 운영 환경 공통 진입점)
    """
    app = Flask(__name__)
    app.config.from_object(Config)

    # Flask-Login 초기화
    login_manager.init_app(app)

    # Socket.IO : threading 모드 (외부 메시지 브로커 불필요)
    socketio = SocketIO(app, async_mode="threading", cors_allowed_origins="*")

    # 템플릿 전역에 KAKAO_JS_KEY 주입
    @app.context_processor
    def inject_keys():
        return dict(KAKAO_REST_KEY=app.config["KAKAO_REST_KEY"])

    # 블루프린트 · WebSocket 네임스페이스 등록
    init_routes(app, socketio)

    return app, socketio


# ──────────────────────────────────────────────────────────
# 개발 편의:  `python -m app` 로 직접 실행 가능
# ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    flask_app, socketio = create_app()
    socketio.run(flask_app, debug=True, port=5000)
