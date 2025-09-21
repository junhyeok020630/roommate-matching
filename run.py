"""
run.py
------
프로젝트 진입점.  `python run.py` 로 서버를 기동한다.

1. create_app() 팩토리 호출 → Flask, SocketIO 인스턴스 획득
2. 개발/운영 모드는 FLASK_ENV 환경변수로 구분 (debug 자동 반영)
"""

import os
from app import create_app

# -------------------------------------------------------------
# 애플리케이션 생성
# -------------------------------------------------------------
flask_app, socketio = create_app()

env = os.getenv("FLASK_ENV", "production")
port = int(os.getenv("PORT", "5000"))

auto_reload = env == "development"

if __name__ == "__main__":
    socketio.run(
        flask_app,
        host="0.0.0.0",
        port=port,
        debug=auto_reload,
        allow_unsafe_werkzeug=True,  # SocketIO 6.x 호환 경고 방지
    )
