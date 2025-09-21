"""
services/hash_index.py
──────────────────────
(dorm, room_type, gender) ➜ [student_id, …] 를 저장하는 단순 해시 색인

주요 자료구조 1 : 해시 테이블 / 알고리즘 1 : 해시 탐색 알고리즘
해시 인덱스의 값을 통해 완전 일치 탐색하는 알고리즘
"""
from collections import defaultdict
from typing import Dict, List, Tuple
from app.models import User

# 내부 인메모리 인덱스
_index: Dict[Tuple[str, str, str], List[str]] = defaultdict(list)

# ──────────────────────────────────────────
def rebuild(users: Dict[str, User]) -> None:
    _index.clear()
    for u in users.values():
        key = _norm(u.dorm), _norm(u.room_type), _norm(u.gender)
        _index[key].append(u.student_id)


# ──────────────────────────────────────────
def search(dorm: str, room: str, gender: str) -> List[str]:
    key = _norm(dorm), _norm(room), _norm(gender)
    return _index.get(key, []).copy()


# ──────────────────────────────────────────
def add_user(u: User) -> None:
    """회원가입 시 실시간으로 인덱스에 추가"""
    _index[(u.dorm, u.room_type, u.gender)].append(u.student_id)

def _norm(s: str) -> str:
    """대소문자·공백 모두 없애 통일"""
    return s.strip().lower()
