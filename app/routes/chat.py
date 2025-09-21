"""
app.routes.chat
───────────────
기능 미구현 상태

"""

from __future__ import annotations

import datetime as _dt
from typing import Dict, Set

from flask import (
    Blueprint, render_template, redirect, url_for, abort
)
from flask_login import login_required, current_user
from flask_socketio import Namespace, emit, join_room, leave_room

from app.models import load_match_info   # match_id ➜ (user_a, user_b)

bp = Blueprint("chat", __name__, url_prefix="/chat")

# ────────────────────────────────────────────────────────────────
# HTML 라우트
# ────────────────────────────────────────────────────────────────
@bp.route("/<match_id>")
@login_required
def chat_room(match_id: str):
    """
    매칭된 두 사용자만 입장 가능.
    """
    user_a, user_b = load_match_info(match_id)
    if current_user.student_id not in {user_a, user_b}:
        abort(403)           # 권한 없음

    return render_template(
        "chat.html",
        match_id=match_id,
        peer_id=user_b if current_user.student_id == user_a else user_a,
    )

# ────────────────────────────────────────────────────────────────
# Socket.IO 네임스페이스
# ────────────────────────────────────────────────────────────────
class ChatNamespace(Namespace):
    """
    /ws/chat  네임스페이스
    - 클라이언트는 connect 후   {'match_id': "..."} 로 join 요청
    - 서버는 같은 room_id 에 join 된 상대에게 실시간으로 메시지를 중계
    """

    # DS: Dict — room_id ➜ set[socket_id]   (접속자 관리)  시간: O(1) 조회
    room_clients: Dict[str, Set[str]] = {}

    # ------------------ connection ------------------
    def on_connect(self):
        emit("status", {"msg": "연결 완료"})

    def on_disconnect(self):
        # 모든 room set 에서 해당 sid 제거
        for clients in self.room_clients.values():
            clients.discard(self.sid)

    # ------------------ room join ------------------
    def on_join(self, data: dict):
        """클라이언트 → { match_id }"""
        room = data.get("match_id")
        if not room:
            return

        join_room(room)
        self.room_clients.setdefault(room, set()).add(self.sid)
        emit("status", {"msg": f"{self.sid} 님이 입장"}, room=room)

    # ------------------ room leave -----------------
    def on_leave(self, data: dict):
        room = data.get("match_id")
        if room:
            leave_room(room)
            self.room_clients.get(room, set()).discard(self.sid)
            emit("status", {"msg": f"{self.sid} 님이 퇴장"}, room=room)

    # ------------------ message --------------------
    def on_message(self, data: dict):
        """
        클라이언트 → { match_id, text }
        서버는 같은 room 의 모든 사용자에게 브로드캐스트
        """
        room = data["match_id"]
        text = data["text"].strip()
        if not text:
            return

        payload = {
            "sender": self.sid,
            "text": text,
            "ts": _dt.datetime.utcnow().isoformat(timespec="seconds"),
        }
        emit("message", payload, room=room)
