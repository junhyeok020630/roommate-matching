"""
services/quicksort.py
주요 알고리즘 3 : 퀵 정렬
탐색 결과를 유사도 점수를 기반으로 정렬 : 퀵 정렬 알고리즘
"""

from __future__ import annotations
from typing import List, Tuple, Any, Callable


# -------------------------------------------------------------
# ALG: Quick Sort
#   - 피벗: 중간 인덱스 요소 (간단 무작위 효과)
#   - 내림차순으로 정렬
# -------------------------------------------------------------
def quicksort(
    arr: List[Tuple[Any, float]],
    key: Callable[[Tuple[Any, float]], float] | None = None,
) -> List[Tuple[Any, float]]:
    """
    (객체, 점수) 튜플 리스트를 **내림차순**으로 정렬해 반환한다.

    Parameters
    ----------
    arr : list[(obj, score)]
        정렬 대상 리스트
    key : Callable, optional
        점수 추출 함수 (기본 두 번째 요소)

    Returns
    -------
    list[(obj, score)]  —  내림차순 정렬된 새 리스트
    """
    if key is None:
        key = lambda x: x[1]

    if len(arr) <= 1:
        return arr

    pivot = arr[len(arr) // 2]
    pv = key(pivot)

    # 파티션 (내림차순)
    left  = [x for x in arr if key(x) > pv]
    mid   = [x for x in arr if key(x) == pv]
    right = [x for x in arr if key(x) < pv]

    # 재귀 정렬 후 병합
    return quicksort(left, key) + mid + quicksort(right, key)
