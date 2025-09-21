"""
config.py
──────────
프로젝트 전역 설정을 한곳에 모아둔다.
환경변수(또는 .env)로 덮어쓰면 운영·개발·테스트를 쉽게 분리할 수 있다.
"""

from __future__ import annotations
import os
from pathlib import Path

# 프로젝트 루트 (config.py 파일 기준)
BASE_DIR: Path = Path(__file__).resolve().parent

class Config:
    """기본 공통 설정 (개발/운영 공통)."""

    # ── Flask ──────────────────────────────────────
    SECRET_KEY = os.getenv("SECRET_KEY", "change-me")

    KAKAO_REST_KEY = os.getenv("KAKAO_REST_KEY", "e8bf8d11791d23ab262cdfa4e3eccb6f")

    # ── 데이터 파일 경로 ────────────────────────────
    DATA_DIR   = BASE_DIR / "data"
    USERS_CSV  = DATA_DIR / "users.csv"
    NODES_CSV  = DATA_DIR / "kr_nodes.csv"
    EDGES_CSV  = DATA_DIR / "kr_edges.csv"
    MATCH_CSV  = DATA_DIR / "roommate_success.csv"

    # ── 알고리즘 파라미터 ───────────────────────────
    DIST_WEIGHT   = float(os.getenv("DIST_WEIGHT", "0.1"))   # 거리 점수 λ
    MAX_CANDIDATE = 20                                       # TOP-k 후보 수

    # ── Socket.IO (옵션: Redis 등 외부 큐) ───────────
    SOCKETIO_MESSAGE_QUEUE = os.getenv("SOCKETIO_REDIS_URL")  # None → 로컬 메모리


class DevelopmentConfig(Config):
    """개발 모드 전용 설정."""
    DEBUG = True


class ProductionConfig(Config):
    """운영 모드 전용 설정."""
    DEBUG = False
    # (예) SESSION_COOKIE_SECURE = True
