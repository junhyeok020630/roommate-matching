# 🏠 가천대 알고리즘 기말 — 룸메이트 매칭 서비스

> A\* · 해시 탐색 · 퀵 정렬을 활용한 기숙사 룸메이트 매칭 웹 프로토타입

---

## 📂 폴더 구조

```
roommate-matching/
├─ app/                 # Flask 백엔드
│  ├─ routes/           # 화면·API 별 블루프린트
│  ├─ services/         # 자료구조·알고리즘 구현
│  └─ templates/        # Jinja2 HTML 템플릿
├─ data/                # 입력·출력 CSV
├─ requirements.txt     # 의존 라이브러리(경량)
├─ run.py               # 서버 진입점
└─ README.md            # 사용 안내 (현재 파일)
```

## 📑 주요 파일

| 경로                                 | 설명                                               |
| ------------------------------------ | -------------------------------------------------- |
| `data/users.csv`                     | 사용자 샘플 100명(서울) + `lat`/`lon` 좌표         |
| `data/kr_nodes.csv` · `kr_edges.csv` | 서울 차도 그래프 노드·간선 (A\* 사용)              |
| `app/services/hash_index.py`         | **해시 테이블**로 필터(기숙사·호실·성별) O(1) 검색 |
| `app/services/pathfinding.py`        | **A\*** 최단경로 → 거리 점수 산출                  |
| `app/services/quicksort.py`          | **퀵 정렬**로 점수 내림차순 정렬                   |
| `app/services/heap_util.py`          | 최소 힙으로 TOP‑10 유지                            |

---

## ⚙️ 설치 & 실행 (로컬)

** 0. 실행 환경 : VSC(Visual Studio Code) **

```bash

# 1. 저장소/폴더 다운로드 후 진입
cd roommate-matching

# 2. 가상환경 (권장)
python -m venv venv
./venv/Scripts/activate   # macOS/Linux: source venv/bin/activate

# 3. 의존성 설치 (≈40 MB)
pip install -r requirements.txt
# 설치 도중 오류 발생 시 아래 명령으로 pip 업그레이드 후 다시 실행
python.exe -m pip install --upgrade pip

# 4. 서버 기동
python run.py          # http://127.0.0.1:5000/
```

> **기본 포트**는 5000 (환경변수 `PORT` 로 재정의 가능)

---

## 🚀 사용 흐름

1. **회원가입** → 주소는 위도와 경도 값으로 users.csv에 저장
2. **로그인** → 모든 사용자의 비밀번호 : 1234
3. **기숙사·호실·성별 필터링** → 해시 테이블로 필터링
4. **탐색 시작**

   2. A\* 거리 + 우선순위 가중치로 점수 계산
   3. 퀵 정렬 → 힙으로 TOP‑10

5. **매칭 요청·수락**

---

## 🔑 샘플 로그인 (데모용)

| 학번     | 비밀번호 |
| -------- | -------- |
| 20250001 | 1234     |
| 20250002 | 1234     |

_(`data/users.csv` 의 `password` 컬럼에 미리 설정됨)_

---

## 📚 알고리즘 · 자료구조 요약

| 분류   | 이름        | 구현 파일        | 복잡도          |
| ------ | ----------- | ---------------- | --------------- |
| DS     | 해시 테이블 | `hash_index.py`  | ―               |
| ALG    | 해시 탐색   | `hash_index.py`  | O(1) 평균       |
| ALG    | A\* 탐색    | `pathfinding.py` | O(E·log V)      |
| ALG    | 퀵 정렬     | `quicksort.py`   | 평균 O(n log n) |
| DS+ALG | 힙 Top‑k    | `heap_util.py`   | O(n log k)      |

---

## 📝 출처

- **도로 그래프**: OpenStreetMap Contributors (ODbL v1.0) — 2025‑06‑17 서울 영역 추출
- **주소 데이터**: Kakao Rest API

---
