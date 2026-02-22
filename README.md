# 🏠 가천대 룸메이트 매칭 서비스 (Roommate Matching)

> **"나와 가장 잘 맞는 룸메이트를 알고리즘으로 찾아보세요!"**
> 다양한 자료구조와 알고리즘을 활용하여 사용자 성향 기반의 최적의 룸메이트를 매칭해주는 웹 서비스입니다.

<div align=center>
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white"/>
  <img src="https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white"/>
  <img src="https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white"/>
  <img src="https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black"/>
</div>

---

## 📖 소개

**룸메이트 매칭 서비스**는 단순한 검색을 넘어, 고도화된 알고리즘을 통해 사용자 간의 라이프스타일 적합도를 계산합니다. 주거 공간을 공유할 최적의 파트너를 찾기 위해 정렬, 그래프 탐색, 가중치 기반 스코어링 시스템을 도입하였습니다.

- 🤖 **알고리즘 기반 매칭**: QuickSort, Heap, Scoring 시스템을 활용한 정밀 매칭
- 🕸️ **관계 시각화**: Graph 자료구조와 Pathfinding을 이용한 사용자 간 연결성 분석
- ⚡ **빠른 검색**: Hash Index를 도입하여 대규모 사용자 데이터에서도 신속한 정보 조회 가능
- 💬 **커뮤니케이션**: 매칭된 상대와 직접 소통할 수 있는 채팅 인터페이스 제공

---

## ✨ 주요 기능

| 기능 | 상세 설명 |
|:---:|---|
| 🔍 **스마트 매칭** | 라이프스타일(수면 패턴, 흡연 여부 등) 가중치를 분석하여 최적의 상대 추천 |
| 🛡️ **사용자 인증** | Flask 기반의 안정적인 회원가입 및 로그인 시스템으로 보안 강화 |
| 🗺️ **그래프 탐색** | 사용자 간의 네트워크를 그래프화하여 관계의 깊이와 경로 분석 |
| ⚡ **고속 데이터 처리** | QuickSort를 이용한 매칭 점수 정렬 및 효율적인 데이터 관리 |
| 💬 **실시간 채팅** | 매칭된 룸메이트 후보와 실시간으로 대화하며 성향 확인 |

---

## 🚀 실행 가이드

이 프로젝트는 Python 기반의 Flask 프레임워크를 사용합니다.

### 1️⃣ 환경 구축 및 패키지 설치
* Python 3.x 버전이 설치되어 있어야 합니다.
* 터미널에서 아래 명령어를 입력하여 필요한 라이브러리를 설치합니다.
```bash
pip install -r requirements.txt
```

### 2️⃣ 서버 실행
* 프로젝트 루트 디렉토리에서 아래 명령어를 입력하여 웹 서버를 가동합니다.
```bash
python run.py
```

### 3️⃣ 서비스 접속
* 브라우저를 열고 `http://127.0.0.1:5000` 주소로 접속하여 서비스를 이용합니다.

---

## 📁 프로젝트 구조

```bash
roommate-matching/
├── 📂 app/
│   ├── 📂 routes/          # 페이지별 라우팅 로직 (Auth, Match, Chat 등)
│   ├── 📂 services/        # 핵심 알고리즘 (Graph, QuickSort, Scoring, HashIndex)
│   ├── 📂 templates/       # HTML 레이아웃 및 뷰 파일
│   └── 📄 models.py        # 데이터 모델 정의
├── 📂 data/                # 사용자 및 노드 데이터 (CSV 파일 관리)
├── 📄 config.py            # 앱 설정 및 환경 변수
├── 📄 run.py               # 서비스 실행 메인 엔트리
└── 📄 requirements.txt     # 프로젝트 의존성 라이브러리 목록
```

---

## 🛠️ 기술 스택 (Tech Stack)

### **Backend & Framework**
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)
![Flask](https://img.shields.io/badge/flask-%23000.svg?style=for-the-badge&logo=flask&logoColor=white)

### **Data Structures & Algorithms**
- **Sorting**: QuickSort, Heap
- **Graph**: Pathfinding (Relationship Analysis)
- **Indexing**: Hash Index (Fast Search)
- **Scoring**: Weighted Preference Matching

### **Frontend**
![HTML5](https://img.shields.io/badge/html5-%23E34F26.svg?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/css3-%231572B6.svg?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/javascript-%23F7DF1E.svg?style=for-the-badge&logo=javascript&logoColor=black)

---
