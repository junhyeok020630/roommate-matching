"""
match 라우트
────────────
1) POST /match/request   : 매칭 요청(토글: 보내기↔취소)
2) GET  /match/inbox     : 받은 요청(쪽지함)
3) POST /match/accept    : 요청 수락 → 매칭 확정
4) POST /match/reject    : 요청 거절
5) POST /match/cancel    : 내가 보낸 요청 취소 (request 와 기능 동일·UI용)
"""

from __future__ import annotations
from pathlib import Path
from typing import Dict, Set
import csv, json

from flask import Blueprint, request, redirect, url_for, flash, render_template
from flask_login import login_required, current_user

from app.models import save_match_success

bp = Blueprint("match", __name__, url_prefix="/match")

# ────────────────────────────────
# 메모리 캐시
# ────────────────────────────────
PENDING_CSV = Path("data/pending_requests.csv")
MATCH_CSV = Path("data/roommate_success.csv")   # ← 추가

# 받는ID → {보낸ID: profile dict}
pending_req: Dict[str, Dict[str, dict]] = {}
# 매칭 확정 세트
matched_pairs: Set[frozenset] = set()

# ───────── CSV 로드 / 저장 ─────────
def _load_pending() -> None:
    if not PENDING_CSV.exists():
        return
    with PENDING_CSV.open(encoding="utf-8") as f:
        rd = csv.reader(f)
        for row in rd:
            if len(row) == 3:                     # 새 포맷
                recv, sender, j = row
                profile = json.loads(j) if j else {}
            elif len(row) == 2:                   # 옛 포맷(프로필 없음)
                recv, sender = row
                profile = {}
            else:
                continue
            pending_req.setdefault(recv, {})[sender] = profile
    _persist_pending()        # 옛 포맷 줄→새 포맷으로 덮어쓰기

# ─────────────────────────────────────────────────────────────
# ① 이미 성사된 기록 로드  (두 번째 열까지만 사용)
# ─────────────────────────────────────────────────────────────
def _load_matched() -> None:
    if not MATCH_CSV.exists():
        return

    with MATCH_CSV.open(encoding="utf-8") as f:
        rd = csv.reader(f)
        for row in rd:
            # 최소 2열(a, b)만 있으면 됨
            if len(row) < 2:
                continue
            a, b = row[0], row[1]
            matched_pairs.add(frozenset({a, b}))

# ─────────────────────────────────────────────────────────────
# ② CSV append  ―  **두 열만** 기록
# ─────────────────────────────────────────────────────────────
def _append_match(a: str, b: str) -> None:
    """roommate_success.csv 에 (a,b) 추가 + 세트 반영"""
    with MATCH_CSV.open("a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([a, b])   # ← 두 열만!
    matched_pairs.add(frozenset({a, b}))

def _persist_pending() -> None:
    with PENDING_CSV.open("w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        for recv, box in pending_req.items():
            for sender, prof in box.items():
                wr.writerow([recv, sender, json.dumps(prof, ensure_ascii=False)])

_load_pending()
_load_matched()

# ────────────────────────────────
# 1) 매칭 요청 (토글)
# ────────────────────────────────
@bp.route("/request", methods=["POST"])
@login_required
def request_match():
    me_id     = current_user.student_id
    target_id = request.form["target_id"]

    if frozenset({me_id, target_id}) in matched_pairs:
        flash("이미 룸메이트가 확정된 사용자입니다.", "warning")
        return redirect(request.referrer or url_for("search.results"))

    box = pending_req.setdefault(target_id, {})

    # 이미 보냈으면 → 취소
    if me_id in box:
        box.pop(me_id)
        if not box:
            pending_req.pop(target_id, None)
        _persist_pending()
        flash("매칭 요청을 취소했습니다.", "info")
        return redirect(request.referrer or url_for("search.results"))

    # 새 요청 저장
    profile = {
        "student_id": me_id,
        "name"      : current_user.name,
        "grade"     : current_user.grade,
        "age"       : current_user.age,
        "mbti"      : current_user.mbti,
        "major"     : current_user.major,
        "address"   : current_user.address_text,
        "smoke"     : current_user.smoke,
        "sleep_time": current_user.sleep_time,
        "shower_time": current_user.shower_time,
    }
    box[me_id] = profile
    _persist_pending()
    flash("매칭 요청을 보냈습니다.", "success")
    return redirect(request.referrer or url_for("search.results"))

# ────────────────────────────────
# 2) 받은 요청(쪽지함)
# ────────────────────────────────
@bp.route("/inbox")
@login_required
def inbox():
    me_id = current_user.student_id
    sender_profiles = list(pending_req.get(me_id, {}).values())
    return render_template("inbox.html", senders=sender_profiles)

# ────────────────────────────────
# 3) 수락 → 매칭 확정
# ────────────────────────────────
@bp.route("/accept", methods=["POST"])
@login_required
def accept():
    sender_id = request.form["sender_id"]
    recv_id   = current_user.student_id

    box = pending_req.get(recv_id, {})
    if sender_id not in box:
        flash("이미 처리된 요청입니다.", "warning")
        return redirect(url_for("match.inbox"))

    box.pop(sender_id)               # pending 제거
    if not box:
        pending_req.pop(recv_id, None)
    _persist_pending()

    _append_match(sender_id, recv_id)  

    flash("매칭이 성사되었습니다!", "success")
    return redirect(url_for("match.inbox"))

# ────────────────────────────────
# 4) 거절
# ────────────────────────────────
@bp.route("/reject", methods=["POST"])
@login_required
def reject():
    sender_id = request.form["sender_id"]
    recv_id   = current_user.student_id

    box = pending_req.get(recv_id, {})
    if sender_id in box:
        box.pop(sender_id)
        if not box:
            pending_req.pop(recv_id, None)
        _persist_pending()
        flash("요청을 거절했습니다.", "info")
    else:
        flash("이미 처리된 요청입니다.", "warning")

    return redirect(url_for("match.inbox"))

# ────────────────────────────────
# 5) 내가 보낸 요청 취소 (UI 전용)
# ────────────────────────────────
@bp.route("/cancel", methods=["POST"])
@login_required
def cancel():
    target_id = request.form["target_id"]
    me_id     = current_user.student_id

    box = pending_req.get(target_id, {})
    if me_id in box:
        box.pop(me_id)
        if not box:
            pending_req.pop(target_id, None)
        _persist_pending()
        flash("요청을 취소했습니다.", "info")
    else:
        flash("이미 처리된 요청입니다.", "warning")

    return redirect(request.referrer or url_for("search.results"))
