"""
app/models.py
─────────────
• User 데이터클래스 정의
• users.csv I/O (load, append)
• roommate_success.csv I/O (매칭 성사 기록)
"""

from __future__ import annotations

from dataclasses import dataclass
from flask_login import UserMixin  

from pathlib import Path
import csv
from typing import Dict, Iterable, Tuple
import pandas as pd
USERS_CSV  = Path("data/users.csv")
MATCH_CSV  = Path("data/roommate_success.csv")

@dataclass
class User(UserMixin):                       # ← 상속
    student_id: str
    name: str
    grade: int
    gender: str
    age: int
    major: str
    dorm: str
    room_type: str
    address_text: str
    mbti: str
    smoke: str
    sleep_time: str
    shower_time: int
    lat: float
    lon: float
    password: str            # 평문 비밀번호
    node_id : int

    # UserMixin 이 아래 네 메서드를 기본 구현해 줌:
    # - is_authenticated / is_active / is_anonymous
    # - get_id()  → 기본은 str(self.id) 를 기대하므로 재정의
    def get_id(self) -> str:               # (학번을 세션 ID 로)
        return self.student_id


# -----------------------------------------------------------
# CSV 로드 : Dict[str, User]
# -----------------------------------------------------------

def load_users() -> Dict[str, "User"]:
    """
    users.csv → { student_id : User }  매핑 생성
    • CSV 인코딩: UTF-8(BOM) 안전
    • 모든 컬럼 문자열로 읽은 뒤 형 변환
    • lat/lon → node_id (도로 그래프 최근접 노드) ⭐
    """
    from app.services.graph import nearest_node
    
    if not USERS_CSV.exists():
        return {}

    # 1) CSV 읽기: UTF-8(BOM) + 모든 열 str
    df = pd.read_csv(
        USERS_CSV,
        encoding="utf-8-sig",
        dtype=str,
        keep_default_na=False
    )

    # 2) 헤더 정규화
    df.columns = [c.strip().lower() for c in df.columns]

    users: Dict[str, User] = {}
    for _, row in df.iterrows():
        sid = row["student_id"].strip()

        # ⭐ 위·경도 → 최근접 노드 ID
        lat, lon = float(row["lat"]), float(row["lon"])
        node_id  = nearest_node(lat, lon)

        users[sid] = User(
            student_id=sid,
            name=row["name"],
            grade=int(row["grade"]),
            gender=row["gender"],
            age=int(row["age"]),
            major=row["major"],
            dorm=row["dorm"],
            room_type=row["room_type"],
            address_text=row["address_text"],
            mbti=row.get("mbti", ""),
            smoke=row["smoke"],
            sleep_time=row["sleep_time"],
            shower_time=int(row["shower_time"]),
            lat=lat,
            lon=lon,
            password=row["password"],     # 평문 PW
            node_id=node_id               # ⭐ 추가 필드
        )

    return users


# -----------------------------------------------------------
# CSV append : 신규 회원 저장
# -----------------------------------------------------------

def append_user(user: User) -> None:
    new_file = not USERS_CSV.exists()
    with USERS_CSV.open("a", newline="", encoding="utf-8") as f:
        fieldnames = [
            "student_id","name","grade","gender","age","major",
            "dorm","room_type","address_text","mbti","smoke",
            "sleep_time","shower_time","lat","lon","password","node_id"
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if new_file:
            writer.writeheader()
        writer.writerow(user.__dict__)


# -----------------------------------------------------------
# 매칭 성공 기록 : roommate_success.csv
# -----------------------------------------------------------

def save_match_success(a_id: str, b_id: str) -> None:
    MATCH_CSV.parent.mkdir(exist_ok=True, parents=True)
    new_file = not MATCH_CSV.exists()
    with MATCH_CSV.open("a", newline="", encoding="utf-8") as f:
        fieldnames = ["match_id", "user_a", "user_b", "dorm", "room_no", "matched_at"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if new_file:
            writer.writeheader()
        writer.writerow({
            "match_id": f"{a_id}_{b_id}",
            "user_a": a_id,
            "user_b": b_id,
            "dorm": "",        # 추후 필요 시 채움
            "room_no": "",      # 추후 필요 시 채움
            "matched_at": __import__("datetime").datetime.now().isoformat(sep=" ", timespec="seconds")
        })


def load_match_info(match_id: str) -> Tuple[str, str]:
    """match_id → (user_a, user_b) 튜플 반환. 없으면 ValueError"""
    if not MATCH_CSV.exists():
        raise ValueError("match_id not found")
    with MATCH_CSV.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["match_id"] == match_id:
                return row["user_a"], row["user_b"]
    raise ValueError("match_id not found")

