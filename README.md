# Earnings Call Analyzer

기업의 어닝콜 원문을 발화 구간과 화자 단위로 나누고, 가이던스·수요·공급·매출·마진·위험에 관한 핵심 발언을 구조화해 저장하는 백엔드 MVP입니다.

현재 구현은 PostgreSQL 기반 수집 파이프라인이며, 저장된 기업·어닝콜·발언·주장 관계를 이후 그래프 DB 시각화로 확장하는 것을 목표로 합니다.

## 현재 구현

| 영역 | 내용 |
| --- | --- |
| API | FastAPI 앱, `GET /health`, `POST /ingest/transcript` |
| Chunking | Prepared Remarks / Q&A 구간과 화자 기준으로 transcript 분할 |
| Claim Extraction | 규칙으로 guidance·risk·demand·supply·revenue·margin 후보 추출 |
| Persistence | SQLAlchemy와 PostgreSQL을 사용한 기업·어닝콜·원문·chunk·claim 저장 |
| Reuse Boundary | HTTP 라우터와 저장 서비스를 분리 |

## 처리 흐름

```mermaid
flowchart LR
  Transcript["Earnings Call Transcript"] --> Chunk["Section·Speaker Chunking"]
  Chunk --> Claim["Rule-based Claim Extraction"]
  Claim --> DB["PostgreSQL"]
  DB --> Graph["Graph DB·Visualization (Next)"]
```

## 데이터 구조

```text
Company
  └── Earnings Call
        └── Transcript
              └── Chunk
                    └── Claim
```

Claim에는 주제, 유형, 원문 문장, 대상 기간, 지표, 방향성과 신뢰도를 저장할 수 있도록 구성했습니다.

## 저장소 구조

```text
backend/
├── app/
│   ├── main.py                    FastAPI 시작점
│   ├── db.py                      DB 연결과 세션
│   ├── models.py                  SQLAlchemy 모델
│   ├── schemas.py                 요청·응답 스키마
│   ├── routers/ingest.py          Transcript 수집 API
│   └── services/
│       ├── chunker.py             구간·화자 기준 분할
│       ├── claim_extractor.py     규칙 기반 주장 추출
│       └── ingest_service.py      수집과 저장 흐름
├── data/
└── requirements.txt
```

## 로컬 실행

요구 환경: Python 3.12, PostgreSQL

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export DATABASE_URL="postgresql+psycopg://localhost:5432/corporate_memory"
python -m uvicorn app.main:app --reload --port 8000
```

확인:

```bash
curl http://localhost:8000/health
```

예상 응답:

```json
{"status":"ok"}
```

API 문서는 `http://localhost:8000/docs`에서 확인할 수 있습니다.

## 현재 범위

- 영어 NVIDIA 예시 transcript와 정해진 화자 목록을 기준으로 합니다.
- Claim 추출은 LLM이 아닌 키워드 규칙 기반입니다.
- 그래프 DB와 시각화 UI는 아직 구현 범위에 포함되지 않았습니다.
- 현재 단계의 목적은 원문을 관계가 있는 데이터로 안정적으로 구조화하는 것입니다.

## 다음 단계

1. 화자와 section 인식 규칙 일반화
2. Claim 추출 평가 기준과 테스트 데이터 추가
3. PostgreSQL 데이터를 그래프 구조로 변환
4. 기업·기간·주제별 관계를 탐색하는 그래프 시각화
