"""
services/heap_util.py
─────────────────────
주요 자료구조 2 : 힙
힙을 이용한 Top-k 탐색 결과 추출
"""

from heapq import nlargest
from typing import List, Tuple, Iterable, Any, Callable


# -------------------------------------------------------------
# DS: Min-Heap   (내부적으로 heapq.nlargest 활용)
#   • 삽입  O(n) → nlargest 내부에서 힙 O(n)
#   • 추출  O(k log n)
#   (탐색 결과 n ≤ 몇 백이므로 실시간 응답 요건 충족)
# -------------------------------------------------------------
def top_k(
    items: Iterable[Tuple[Any, float]],
    k: int = 10,
    key: Callable[[Tuple[Any, float]], float] | None = None,
) -> List[Tuple[Any, float]]:
    """
    점수 튜플 시퀀스에서 상위 k개를 반환한다.

    Parameters
    ----------
    items : Iterable[(obj, score)]
        (객체, 점수) 2-튜플 시퀀스
    k     : int
        반환할 최대 개수 (기본 20)
    key   : Callable
        커스텀 키 함수 (기본 두 번째 요소)

    Returns
    -------
    list[(obj, score)]  —  점수 내림차순 정렬된 리스트
    """
    if key is None:
        key = lambda x: x[1]       # 두 번째 요소(score)에 대해 내림차순

    # ---------------------------------------------------------
    # ALG: Heap-based Top-k  (heapq.nlargest)
    #       시간 복잡도 ≈ O(n log k)
    # ---------------------------------------------------------
    return nlargest(k, items, key=key)
