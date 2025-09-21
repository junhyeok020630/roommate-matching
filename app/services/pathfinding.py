"""
주요 알고리즘 2 : A* 알고리즘
services/pathfinding.py
도로 그래프(services.graph)를 이용한 최단 경로 탐색 : A* 알고리즘

"""

from __future__ import annotations

from typing import Tuple

import networkx as nx
from geopy.distance import great_circle

from .graph import G   # 동일 인스턴스 사용

def _heuristic(a: int, b: int) -> float:
    na, nb = G.nodes[a], G.nodes[b]
    return great_circle((na["lat"], na["lon"]), (nb["lat"], nb["lon"])).meters

def distance_m(src: int, dst: int) -> float:
    """A★ 최단 거리 [m]"""
    return nx.astar_path_length(G, src, dst,
                                heuristic=_heuristic,
                                weight="weight")
