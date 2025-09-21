"""
services/scoring.py
~~~~~~~~~~~~~~~~~~~
사용자 두 명의 *유사도 점수*를 계산한다.  (거리 점수 포함)

가중치 규칙
──────────
1. **나이**   : 동갑 +3 | 1세 차 +2 | 2세 차 +1 | ≥3세 차 +0
2. **학년**   : 같으면 +1
3. **전공**   : 같으면 +2
4. **MBTI**   : 4글자 중 한 글자 일치당 +0.5 (최대 +2)
5. **흡연**   : 같으면 +3 | 다르면 −1
6. **취침**   : ≤1h 차 +3 | 1~2h +0 | ≥2h −1
7. **샤워**   : ≤15m 차 +2 | 15~30m +0 | ≥30m −1
8. **거리**   : dist_km <=3 ➜ +3,
                        <=5  ➜ +2,
                        <=10 ➜ +1,
                        >10  ➜ +0

최대 점수 17 점 (거리 포함)   —   *음수도 가능*
"""
from __future__ import annotations

import datetime as _dt
from typing import Any

from .pathfinding import distance_m    # ALG: A* (호출)

# ------------------------------------------------------------------
# 헬퍼: 시각 "HH:MM" ➜ 분 단위 정수
# ------------------------------------------------------------------
def _to_minutes(hhmm: str) -> int:
    h, m = map(int, hhmm.split(":"))
    return h * 60 + m


# ------------------------------------------------------------------
# 메인 함수
# ------------------------------------------------------------------
def similarity(u: Any, v: Any) -> float:
    """u, v : app.models.User  또는 비슷한 속성을 가진 객체"""

    score = 0.0

    # 1. 나이 -------------------------------------------------------
    diff_age = abs(u.age - v.age)
    score += {0: 3, 1: 2, 2: 1}.get(diff_age, 0)

    # 2. 학년 -------------------------------------------------------
    if u.grade == v.grade:
        score += 1

    # 3. 전공 -------------------------------------------------------
    if u.major == v.major and u.major:
        score += 2

    # 4. MBTI -------------------------------------------------------
    if u.mbti and v.mbti and len(u.mbti) == len(v.mbti) == 4:
        score += 0.5 * sum(ua == va for ua, va in zip(u.mbti, v.mbti))

    # 5. 흡연 -------------------------------------------------------
    score += 3 if u.smoke == v.smoke else -2

    # 6. 취침 -------------------------------------------------------
    diff_sleep = abs(_to_minutes(u.sleep_time) - _to_minutes(v.sleep_time))
    if diff_sleep <= 60:
        score += 3
    elif diff_sleep >= 120:
        score -= 2

    # 7. 샤워 -------------------------------------------------------
    diff_shower = abs(u.shower_time - v.shower_time)
    if diff_shower <= 15:
        score += 2
    elif diff_shower >= 30:
        score -= 1

    # 8. 거리 -------------------------------------------------------
    # ALG: A* 호출 (distance_m)
    km = distance_m(u.node_id, v.node_id) / 1000.0
    if   km <= 3:
        score += 5
    elif km <= 5:
        score += 3
    elif km <= 10:
        score += 1
    else :
        score -= 3

    return score
