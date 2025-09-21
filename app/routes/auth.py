"""
로그인·로그아웃·회원가입 라우트
────────────────────────────
• 회원가입 시 주소 문자열 → 카카오 Local REST 지오코딩 → 위·경도 저장
• users.csv I/O 는 app.models 의 헬퍼(load_users / append_user) 사용
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

# app/routes/auth.py  상단 import 추가
from app.services.graph   import nearest_node     # 위·경도 → node_id
from app.services         import hash_index       # 해시 인덱스 실시간 추가

import requests
from flask import (
    Blueprint, render_template, request, redirect,
    url_for, flash, current_app
)
from flask_login import (
    login_user, logout_user, login_required, LoginManager
)
# from werkzeug.security import generate_password_hash, check_password_hash

from app.models import User, load_users, append_user

bp = Blueprint("auth", __name__, url_prefix="/auth")

# ───────────────────────────────────────────────────────
# LoginManager 초기화 (앱 팩토리에서 init_app 호출)
# ───────────────────────────────────────────────────────
login_manager = LoginManager()
login_manager.login_view = "auth.login"


@login_manager.user_loader
def _load_user(user_id: str):
    """세션에 저장된 user_id → User 객체"""
    return load_users().get(user_id)    # None 허용


# ───────────────────────────────────────────────────────
#  공통: 주소 문자열 → (lat, lon)  변환 함수
# ───────────────────────────────────────────────────────
def geocode(address: str) -> Optional[tuple[float, float]]:
    """카카오 Local REST 주소검색 → 위도·경도 반환 (실패 시 None)"""
    REST_KEY = current_app.config["KAKAO_REST_KEY"]
    url = "https://dapi.kakao.com/v2/local/search/address.json"
    headers = {"Authorization": f"KakaoAK {REST_KEY}"}
    resp = requests.get(url, headers=headers, params={"query": address})

    if resp.status_code != 200:
        current_app.logger.warning("Geocode API error %s", resp.status_code)
        return None

    docs = resp.json().get("documents")
    if not docs:
        return None

    return float(docs[0]["y"]), float(docs[0]["x"])   # (lat, lon)


# ───────────────────────────────────────────────────────
# 로그인
# ───────────────────────────────────────────────────────
@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user_id  = request.form["student_id"].strip()
        password = request.form["password"]

        user = load_users().get(user_id)
        if user is None:
            flash("존재하지 않는 학번입니다.", "danger")
            return redirect(url_for("auth.login"))

        if user.password == password:
            login_user(user)
            flash("로그인 성공!", "success")
            return redirect(url_for("search.main"))       # ← 탐색 화면으로 이동

        flash("비밀번호가 일치하지 않습니다.", "danger")
        return redirect(url_for("auth.login"))

    # GET 요청 또는 로그인 실패 시 다시 로그인 템플릿 렌더링
    return render_template("login.html")


# ───────────────────────────────────────────────────────
# 로그아웃
# ───────────────────────────────────────────────────────
@bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("로그아웃 되었습니다.", "info")
    return redirect(url_for("auth.login"))


# ───────────────────────────────────────────────────────
# 회원가입
# ───────────────────────────────────────────────────────
@bp.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        f       = request.form
        user_id = f["student_id"].strip()

        # ── 필수 입력 & 중복 학번 체크 ─────────────────────────
        required = ["name", "password", "gender",
                    "dorm", "room_type", "address_text"]
        if not all(f.get(k) for k in required):
            flash("필수 입력 항목이 누락되었습니다.", "warning")
            return redirect(url_for("auth.signup"))

        if user_id in load_users():
            flash("이미 등록된 학번입니다.", "danger")
            return redirect(url_for("auth.signup"))

        # ── ① 주소 → 위·경도 ────────────────────────────────
        latlon = geocode(f["address_text"])
        if not latlon:
            flash("주소를 찾을 수 없습니다. 정확한 도로명 주소를 입력해 주세요.", "warning")
            return redirect(url_for("auth.signup"))

        lat, lon = latlon

        # ⭐ ② 위·경도 → 도로 그래프 최근접 노드 ID
        node_id = nearest_node(lat, lon)

        # ── ③ User 객체 생성 & CSV append ───────────────────
        new_user = User(
            student_id = user_id,
            name       = f["name"],
            grade      = int(f.get("grade", 1)),
            gender     = f["gender"],
            age        = int(f.get("age", 20)),
            major      = f.get("major", ""),
            dorm       = f["dorm"],
            room_type  = f["room_type"],
            address_text = f["address_text"],
            mbti         = f.get("mbti", ""),
            smoke        = f.get("smoke", "N"),
            sleep_time   = f.get("sleep_time", ""),
            shower_time  = int(f.get("shower_time", 10)),
            lat          = lat,
            lon          = lon,
            password     = f["password"],
            node_id      = node_id,            # ⭐ 추가 필드
        )
        append_user(new_user)                  # CSV 저장
        hash_index.add_user(new_user)          # ⭐ 해시 색인 즉시 반영

        flash("회원가입 완료! 로그인 해주세요.", "success")
        return redirect(url_for("auth.login"))

    return render_template("signup.html")
