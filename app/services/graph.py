"""
services/graph.py
─────────────────
CSV → networkx.Graph 로드 + 최근접 노드 탐색 유틸리티
"""
from pathlib import Path
from typing import Dict, Tuple
import pandas as pd, networkx as nx
from geopy.distance import great_circle
from scipy.spatial import KDTree   # pip install scipy

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
NODES_CSV = DATA_DIR / "kr_nodes.csv"
EDGES_CSV = DATA_DIR / "kr_edges.csv"

# 1. 그래프 생성
G = nx.Graph()
nodes_df = pd.read_csv(NODES_CSV, dtype={"node_id": int})
edges_df = pd.read_csv(EDGES_CSV, dtype={"u": int, "v": int})

for _, r in nodes_df.iterrows():
    G.add_node(int(r.node_id), lat=float(r.lat), lon=float(r.lon))

for _, r in edges_df.iterrows():
    G.add_edge(int(r.u), int(r.v), weight=float(r.length_m))

# 2. KD-Tree 생성 (위·경도 → 노드 매핑 가속)
coords = [(d["lat"], d["lon"]) for _, d in G.nodes(data=True)]
node_ids = list(G.nodes())
kdtree = KDTree(coords)

def nearest_node(lat: float, lon: float) -> int:
    """위·경도로 가장 가까운 노드 ID 반환 (O(log N))"""
    dist, idx = kdtree.query((lat, lon))
    return node_ids[idx]
