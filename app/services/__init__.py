"""
services.__init__
──────────────────
• 공통 리소스(도로 그래프 G, 해시 인덱스)를 한 번만 초기화해
  다른 서비스 모듈에서 import 후 바로 사용할 수 있도록 한다.
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd
import networkx as nx

from app.services import hash_index               # 해시 인덱스 모듈
from app.models import load_users      # CSV → User 딕셔너리

# ─────────────────────────────────────────────────────────────
# 1) 도로 그래프 G 로드  (kr_nodes.csv · kr_edges.csv)
#    - 인접 리스트 구조는 networkx 내부에서 자동 구성
# ─────────────────────────────────────────────────────────────
DATA_DIR = Path("data")
_NODES_CSV = DATA_DIR / "kr_nodes.csv"
_EDGES_CSV = DATA_DIR / "kr_edges.csv"


def _build_graph() -> nx.DiGraph:
    """kr_nodes / kr_edges CSV → NetworkX 그래프(DiGraph)"""
    nodes_df = pd.read_csv(_NODES_CSV)
    edges_df = pd.read_csv(_EDGES_CSV)

    G = nx.DiGraph()                           # 방향 그래프 (일방통행 포함)

    # 노드 추가  (id, lat, lon)
    for _, row in nodes_df.iterrows():
        G.add_node(int(row.node_id), lat=row.lat, lon=row.lon)

    # 간선 추가  (u, v, weight=length_m)
    for _, row in edges_df.iterrows():
        G.add_edge(int(row.u), int(row.v), weight=row.length_m)

    return G


graph: nx.DiGraph = _build_graph()

# ─────────────────────────────────────────────────────────────
# 2) 해시 인덱스 초기 구축
# ─────────────────────────────────────────────────────────────
users = load_users()            # student_id ➜ User 객체
hash_index.rebuild(users)  # 해시 인덱스 초기화
