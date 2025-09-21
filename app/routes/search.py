"""
app/routes/search.py
~~~~~~~~~~~~~~~~~~~~
1) GET  /search          : 필터 & 우선순위 입력 폼
2) POST /search/results  : 후보 계산 → TOP‑20 결과 페이지 렌더링

# ────────────────────────────────────────────────────────────────
- # DS: ...   👉 해시 테이블, 힙 사용
- # ALG: ...  👉 해시 탐색, A*, 퀵 정렬 사용 
"""
from __future__ import annotations

from typing import List, Tuple
from flask import (
    Blueprint, render_template, request, redirect, url_for, flash, session
)
from flask_login import login_required, current_user

from app.models import load_users
from app.services import (
    hash_index,     # DS / ALG: 해시
    pathfinding,    # ALG: A*
    scoring,
    quicksort,      # ALG: Quick Sort
    heap_util       # DS / ALG: Heap Top‑k
)
from app.routes.match import pending_req  # 매칭 요청 관리
from app.routes.match import matched_pairs  # 매칭된 사용자 쌍 관리

bp = Blueprint("search", __name__, url_prefix="/search")

# ────────────────────────────────────────────────────────────────
# GET /search  : 필터 · 우선순위 입력
# ────────────────────────────────────────────────────────────────
@bp.route("/", methods=["GET"])
@login_required
def main():
    return render_template("search.html")

# ─────────────────────────────────────────────────────────────
# GET/POST /search/results  : 탐색 실행 or 캐시 표시
# ─────────────────────────────────────────────────────────────
@bp.route("/results", methods=["GET", "POST"])
@login_required
def results():
    # ---- ① CSV → 최신 users 딕셔너리 -----------------
    users = load_users()                   # ← 매 요청마다 새로 읽기
    hash_index.rebuild(users)              # ← 인메모리 인덱스 갱신
    me    = users[current_user.student_id]

    # ── POST : 새 탐색 실행 ────────────────────────────────
    if request.method == "POST":
        dorm      = request.form["dorm"]
        room_type = request.form["room_type"]
        gender    = request.form["gender"]

        cand_ids = hash_index.search(dorm, room_type, gender)
        if not cand_ids:
            flash("조건에 맞는 사용자가 없습니다.", "warning")
            return redirect(url_for("search.main"))

        # 후보 스코어 계산
        scored = []
        for uid in cand_ids:
            u = users[uid]
            if u.student_id == me.student_id:
                continue

            sim    = scoring.similarity(me, u)
            scored.append((uid, sim))

        if not scored:
            flash("후보가 없습니다.", "warning")
            return redirect(url_for("search.main"))

        ranked = quicksort.quicksort(scored)
        top10  = heap_util.top_k(ranked, k=10)

        # 후보 딕셔너리 리스트 생성
        candidates = []
        for uid, score in top10:
            u = users[uid]
            is_matched = frozenset({me.student_id, uid}) in matched_pairs
            is_req = me.student_id in pending_req.get(uid, {})
            candidates.append({
                "name"       : u.name,
                "student_id" : u.student_id,
                "grade"      : u.grade,
                "age"        : u.age,
                "mbti"       : u.mbti,
                "major"      : u.major,
                "address"    : u.address_text,
                "score"      : round(score, 2),
                "dist_km"    : round(pathfinding.distance_m(me.node_id, u.node_id)/1000, 1),
                "smoke"      : u.smoke,
                "sleep_time" : u.sleep_time,
                "shower_time": u.shower_time,
                "matched"   : is_matched,
                # 이미 요청했는지?
                "requested"  : is_req,
            })

        # 직전 결과를 세션에 캐시 (JSON 직렬화 가능 자료형만)
        session["last_candidates"] = candidates

    # ── GET : 리다이렉트/새로고침 → 세션 캐시 사용 ─────────
    else:
        candidates = session.get("last_candidates")
        if not candidates:
            flash("다시 탐색해 주세요.", "info")
            return redirect(url_for("search.main"))

        # 버튼 상태 최신화(새로 요청했을 수도 있으므로) 🔄
        for c in candidates:
            c["requested"] = me.student_id in pending_req.get(c["student_id"], [])

    return render_template("results.html",
                           me={
                               "name":me.name,"student_id":me.student_id,
                               "grade":me.grade,"age":me.age,"mbti":me.mbti,
                               "major":me.major,"address":me.address_text
                           },
                           candidates=candidates)