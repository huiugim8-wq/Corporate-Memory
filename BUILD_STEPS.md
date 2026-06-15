# Corporate Memory 백엔드 진행표

이 문서는 Corporate Memory 1차 MVP를 처음부터 직접 따라 만들기 위한 진행표다.

한 번에 전체 MVP를 만들지 않는다. 각 단계에서 목표, 만질 파일, 완료 기준만 확인하고 다음 단계로 넘어간다.

## 001. Base skeleton 확인

목표:

```text
Python 3.12 가상환경과 FastAPI /health 기본 서버를 확인한다.
```

만질 파일:

```text
backend/app/main.py
backend/requirements.txt
README.md
```

완료 기준:

```text
backend/.venv가 Python 3.12.x를 사용한다.
python -m uvicorn app.main:app --reload --port 8000 실행 기준이 명확하다.
GET http://localhost:8000/health가 {"status":"ok"}를 반환한다.
http://localhost:8000/docs title이 Corporate Memory Skeleton이다.
```

가상환경 기준:

```text
반드시 backend/.venv를 사용한다.
루트 .venv가 있더라도 혼동하지 않는다.
명령은 cd backend 후 source .venv/bin/activate를 전제로 한다.
```

직접 실행:

```bash
cd backend
source .venv/bin/activate
python --version
python -m uvicorn app.main:app --reload --port 8000
```

확인:

```bash
curl http://localhost:8000/health
```

8000번 포트가 이미 사용 중일 때만 임시로 8001을 쓴다.

```bash
python -m uvicorn app.main:app --reload --port 8001
```

## 002. DB 연결 skeleton 채우기

목표:

```text
PostgreSQL 연결 설정을 backend/app/db.py에 추가한다.
```

만질 파일:

```text
backend/app/db.py
backend/requirements.txt
.env.example
```

완료 기준:

```text
DATABASE_URL을 읽을 수 있다.
SQLAlchemy engine과 SessionLocal을 만들 수 있다.
Base와 get_db()가 정의된다.
아직 테이블 생성이나 데이터 저장은 하지 않는다.
DB가 꺼져 있어도 /health는 깨지지 않는다.
```

DATABASE_URL 예시:

```text
DATABASE_URL=postgresql+psycopg://localhost:5432/corporate_memory
```

의미:

```text
FastAPI 앱이 SQLAlchemy를 통해 PostgreSQL의 corporate_memory 데이터베이스에 연결하기 위한 주소다.
002에서는 연결 준비만 하고, 테이블 생성과 저장 로직은 만들지 않는다.
```

## 003. SQLAlchemy models 정의

목표:

```text
5개 테이블의 ORM 모델을 정의한다.
```

만질 파일:

```text
backend/app/models.py
backend/app/db.py
```

완료 기준:

```text
companies, earnings_calls, transcripts, chunks, claims 모델이 있다.
아직 실제 ingest 저장 로직은 만들지 않는다.
```

## 004. Pydantic schemas 정리

목표:

```text
POST /ingest/transcript 요청/응답 타입을 명확히 한다.
```

만질 파일:

```text
backend/app/schemas.py
backend/app/routers/ingest.py
```

완료 기준:

```text
TranscriptIngestRequest와 TranscriptIngestResponse가 요청/응답 예시에 맞는다.
POST /ingest/transcript는 아직 skeleton 응답을 반환한다.
```

## 005. Transcript metadata 저장

목표:

```text
company, earnings_call, transcript까지만 DB에 저장한다.
```

만질 파일:

```text
backend/app/routers/ingest.py
backend/app/db.py
backend/app/models.py
```

완료 기준:

```text
POST /ingest/transcript 호출 시 companies, earnings_calls, transcripts에 데이터가 저장된다.
chunks와 claims는 아직 저장하지 않는다.
```

## 006. chunker 구현

목표:

```text
Transcript 원문을 section / speaker 기준 chunk list로 나눈다.
```

만질 파일:

```text
backend/app/services/chunker.py
```

완료 기준:

```text
chunk_transcript(raw_text)가 list[dict]를 반환한다.
DB 저장은 아직 하지 않는다.
```

## 007. chunks 저장

목표:

```text
chunk_transcript 결과를 chunks 테이블에 저장한다.
```

만질 파일:

```text
backend/app/routers/ingest.py
backend/app/models.py
backend/app/services/chunker.py
```

완료 기준:

```text
Transcript 1개 입력 시 chunks가 여러 개 저장된다.
claims는 아직 저장하지 않는다.
```

## 008. claim_extractor 구현

목표:

```text
OpenAI API 없이 규칙 기반으로 claim 후보 문장을 뽑는다.
```

만질 파일:

```text
backend/app/services/claim_extractor.py
```

완료 기준:

```text
extract_claims(chunk_text)가 claim 후보 list[dict]를 반환한다.
DB 저장은 아직 하지 않는다.
```

## 009. claims 저장

목표:

```text
extract_claims 결과를 claims 테이블에 저장한다.
```

만질 파일:

```text
backend/app/routers/ingest.py
backend/app/models.py
backend/app/services/claim_extractor.py
```

완료 기준:

```text
Transcript 1개 입력 시 claims가 저장된다.
```

## 010. End-to-end count 반환

목표:

```text
POST /ingest/transcript가 저장된 id와 count를 반환한다.
```

만질 파일:

```text
backend/app/routers/ingest.py
```

완료 기준:

```text
응답에 company_id, call_id, transcript_id, chunk_count, claim_count가 실제 값으로 나온다.
```

## MCP011. FastMCP 도입 준비

목표:

```text
FastMCP 라이브러리를 사용해 MCP 서버를 만들 준비를 한다.
아직 FMP API 호출, DB 저장, ingest 연결은 하지 않는다.
```

만질 파일:

```text
backend/requirements.txt
BUILD_STEPS.md
```

완료 기준:

```text
requirements.txt에 fastmcp 의존성을 추가한다.
backend/.venv에서 fastmcp import 가능 여부를 확인한다.
MCP 서버 파일을 만들 수 있는 최소 환경이 준비된다.
```

직접 실행:

```bash
cd backend
source .venv/bin/activate
pip install fastmcp
pip freeze > requirements.txt
python -c "import fastmcp; print('fastmcp ok')"
```

주의:

```text
FMP API key, HTTP client, DB 저장, ingest 연결은 하지 않는다.
```

## MCP012. MCP 서버 skeleton 생성

목표:

```text
FastMCP 서버 진입점 파일을 만든다.
독립 MCP 서버 객체를 만들고, FastAPI app.main:app과 섞지 않는다.
```

만질 파일:

```text
backend/app/mcp/__init__.py
backend/app/mcp/mcp_server.py
```

추천 구조:

```text
backend/
└── app/
    └── mcp/
        ├── __init__.py
        └── mcp_server.py
```

완료 기준:

```text
backend/app/mcp 패키지가 존재한다.
mcp_server.py에서 FastMCP 서버 객체와 @mcp.tool 함수들을 둔다.
서버 이름은 corporate-memory로 둔다.
python -m app.mcp.mcp_server 또는 import 검증이 깨지지 않는다.
아직 실제 FMP 호출, DB 저장, ingest API 호출은 없다.
```

구현 방향:

```text
from fastmcp import FastMCP

mcp = FastMCP("corporate-memory")
```

주의:

```text
FastAPI 서버와 MCP 서버는 역할이 다르다.
FastAPI app.main:app에 MCP를 섞지 않는다.
MCP 서버는 backend/app/mcp/mcp_server.py에서 독립적으로 시작한다.
```

## MCP013. preview_ingest_payload tool 구현

목표:

```text
DB 저장 없이 ingest payload 모양만 확인하는 MCP tool을 만든다.
```

만질 파일:

```text
backend/app/mcp/mcp_server.py
```

Tool 이름:

```text
preview_ingest_payload
```

입력:

```text
payload: dict
```

반환:

```text
expected_keys
missing_keys
extra_keys
is_valid_shape
```

완료 기준:

```text
FastMCP tool로 preview_ingest_payload가 등록된다.
필수 key가 빠졌는지 확인할 수 있다.
DB 저장은 하지 않는다.
POST /ingest/transcript를 호출하지 않는다.
```

필수 key:

```text
ticker
company_name
industry
quarter
event_date
source_url
language
raw_text
```

주의:

```text
이 tool은 검증용 미리보기다.
데이터를 저장하거나 chunk/claim을 만들지 않는다.
```

## MCP014. FMP API 설정 준비

목표:

```text
FMP API를 실제로 호출하기 전 필요한 설정값과 응답 기준을 준비한다.
아직 본격적인 호출 로직은 구현하지 않는다.
```

만질 파일:

```text
backend/.env.example
backend/app/services/fmp_client.py
BUILD_STEPS.md
```

완료 기준:

```text
FMP_API_KEY 환경변수 이름이 정해진다.
.env.example에 FMP_API_KEY= 예시가 추가된다.
FMP transcript endpoint 후보와 응답 예시를 문서나 주석으로 정리한다.
실제 API key는 커밋하지 않는다.
```

주의:

```text
실제 .env에는 개인 API key가 들어갈 수 있지만 git에 올리지 않는다.
네트워크 호출, DB 저장, ingest 연결은 아직 하지 않는다.
```

## MCP015. FMP client 구현

목표:

```text
FMP Transcript API를 호출하는 client 함수를 구현한다.
```

만질 파일:

```text
backend/app/services/fmp_client.py
backend/requirements.txt
.env.example
```

함수 후보:

```text
fetch_fmp_transcript(ticker: str, quarter: str | None = None) -> dict[str, object]
```

완료 기준:

```text
FMP_API_KEY를 환경변수에서 읽는다.
API key가 없으면 명확한 에러를 반환하거나 발생시킨다.
FMP raw response를 dict 형태로 받을 수 있다.
프로젝트에 이미 httpx가 있다면 httpx를 우선 사용한다.
없다면 의존성 추가 여부를 별도 판단한다.
```

주의:

```text
이 단계는 FMP raw response 확보가 목표다.
아직 DB 저장이나 ingest 연결은 하지 않는다.
```

## MCP016. FMP 응답 normalize

목표:

```text
FMP raw response를 TranscriptIngestRequest 호환 dict로 변환한다.
```

만질 파일:

```text
backend/app/services/fmp_adapter.py
```

함수 후보:

```text
normalize_fmp_transcript(source_data: dict[str, object], company_name: str, industry: str | None = None) -> dict[str, object]
```

필수 필드:

```text
ticker
company_name
industry
quarter
event_date
source_url
language
raw_text
```

완료 기준:

```text
FMP 응답 하나를 기존 POST /ingest/transcript 요청 payload 모양으로 바꿀 수 있다.
TranscriptIngestRequest로 검증 가능한 dict를 반환한다.
```

주의:

```text
FMP 응답 필드가 확정되기 전에는 임의 mapping을 과하게 만들지 않는다.
DB 저장은 아직 하지 않는다.
```

## MCP017. MCP tool에서 FMP → ingest payload 생성

목표:

```text
MCP tool에서 FMP 호출 후 normalize한 ingest payload를 반환한다.
```

만질 파일:

```text
backend/app/mcp/mcp_server.py
backend/app/services/fmp_client.py
backend/app/services/fmp_adapter.py
```

Tool 후보:

```text
fetch_fmp_transcript_payload(ticker: str, quarter: str | None = None)
```

완료 기준:

```text
MCP tool이 FMP raw response를 가져온다.
adapter를 거쳐 TranscriptIngestRequest 호환 payload를 반환한다.
아직 DB 저장은 하지 않는다.
```

주의:

```text
이 단계는 "저장 전 payload 생성"까지다.
POST /ingest/transcript 호출이나 내부 저장 함수 호출은 하지 않는다.
```

## MCP018. MCP tool에서 기존 ingest 저장 흐름 연결

목표:

```text
MCP tool에서 FMP transcript를 가져와 기존 저장 파이프라인에 연결한다.
```

만질 파일:

```text
backend/app/mcp/mcp_server.py
backend/app/services/ingest_service.py
backend/app/routers/ingest.py
```

Tool 후보:

```text
ingest_fmp_transcript(ticker: str, quarter: str | None = None)
```

완료 기준:

```text
FMP 호출 → normalize → 기존 저장 로직 재사용 흐름이 생긴다.
FastAPI router 함수를 직접 호출하지 않는다.
저장 로직을 backend/app/services/ingest_service.py로 분리하는 방향을 검토한다.
MCP와 FastAPI router가 같은 저장 service를 공유할 수 있다.
```

주의:

```text
중복 저장, transaction 처리, rollback 기준을 명확히 한다.
chunking/claim extraction 로직은 기존 010 파이프라인을 재사용한다.
```

## MCP019. 저장 데이터 조회 API 준비

목표:

```text
저장된 companies, earnings_calls, transcripts, chunks, claims를 조회할 API를 준비한다.
```

만질 파일:

```text
backend/app/routers/
backend/app/schemas.py
backend/app/models.py
```

API 후보:

```text
GET /companies
GET /earnings-calls
GET /transcripts/{id}/chunks
GET /transcripts/{id}/claims
```

완료 기준:

```text
프론트와 RAG 준비 단계에서 저장 데이터를 확인할 수 있다.
chunk와 claim을 transcript 기준으로 조회할 수 있다.
아직 RAG나 embedding은 하지 않는다.
```

주의:

```text
조회 API는 저장 파이프라인의 결과를 확인하기 위한 기반이다.
관리자 화면이나 프론트 구현은 아직 하지 않는다.
```

## MCP020. MVP 파이프라인 마감 및 local dummy flow 정리

목표:

```text
FMP Transcript API 제한을 우회하지 않고, company metadata는 FMP Company Profile API에서,
transcript 원문은 local synthetic dummy 파일에서 가져오는 MVP 테스트 흐름을 정리한다.
```

만질 파일:

```text
backend/data/semiconductor_dummy_transcript.txt
backend/app/services/local_transcript_loader.py
backend/app/mcp/mcp_server.py
docs/reports/
```

완료 기준:

```text
synthetic transcript 파일이 있다.
MCP tool이 company profile metadata + local transcript로 ingest payload를 만들 수 있다.
local dummy 저장 tool은 기존 ingest_service.py를 재사용한다.
FMP Transcript API는 호출하지 않는다.
```

주의:

```text
실제 어닝콜 전문을 복사하지 않는다.
RAG, pgvector, OpenAI API, 프론트엔드는 아직 구현하지 않는다.
```

## MCP021. 저장 데이터 조회 API 준비

목표:

```text
저장된 companies, earnings_calls, transcripts, chunks, claims를 조회할 API를 준비한다.
```

만질 파일:

```text
backend/app/routers/
backend/app/schemas.py
```

API 후보:

```text
GET /companies
GET /earnings-calls
GET /transcripts/{id}/chunks
GET /transcripts/{id}/claims
```

완료 기준:

```text
프론트와 RAG 준비 단계에서 저장 데이터를 확인할 수 있다.
chunk와 claim을 transcript 기준으로 조회할 수 있다.
아직 RAG나 embedding은 하지 않는다.
```

## 아직 하지 않을 것

```text
OpenAI API
LangGraph
pgvector
실제 RAG 구현
프론트엔드 구현
관리자 화면
Trust Score
```

# RAG-COMPARE 진행표

이 섹션은 사용자 질문 기반 Q&A RAG가 아니라, ticker를 입력하면 최근 어닝콜 guidance와 실제 실적을 비교해 자동 리포트를 만드는 별도 트랙이다.

기존 MCP 단계는 transcript 수집, chunking, claim 추출, DB 저장, MCP tool 연결 같은 1차 MVP 파이프라인을 다룬다.
`RAG-COMPARE-*` 단계는 저장된 어닝콜 데이터에서 guidance 근거를 찾고 actual result와 결합해 비교 리포트를 생성하는 고도화 트랙이다.

핵심 흐름:

```text
게시판에 NVIDIA 같은 회사를 추가한다.
→ ticker 기준으로 최근 4회 어닝콜을 가져온다.
→ 어닝콜에서 guidance성 발언을 찾는다.
→ guidance.source_text만 벡터화한다.
→ Alpha Vantage Income Statement API에서 실제 실적값을 가져온다.
→ guidance와 actual result를 context로 묶는다.
→ GPT가 최근 4회 guidance vs actual 비교 리포트를 자동 생성한다.
```

중요 기준:

```text
사용자 질문은 받지 않는다.
입력은 ticker와 call_count=4 정도로 둔다.
전체 chunks가 아니라 1차 프로토타입에서는 guidance.source_text만 벡터화한다.
기존 section/speaker chunking은 유지한다.
transcript → chunk → claim → guidance → guidance embedding 순서로 간다.
초기 actual result metric은 revenue 중심으로 한다.
EPS는 Alpha Vantage 응답 필드 확인 후 추가한다.
```

## RAG-COMPARE-001. 자동 비교 리포트 범위 정의

목표:

```text
Corporate Memory의 RAG를 Q&A가 아니라 자동 guidance comparison report로 정의한다.
ticker 기반으로 최근 4회 어닝콜 guidance와 실제 실적을 비교하는 리포트 범위를 고정한다.
```

구현 내용:

```text
입력값은 ticker로 둔다.
기본 call_count는 최근 4회 어닝콜로 둔다.
NVDA를 넣으면 최근 4회 NVIDIA 어닝콜을 비교 대상으로 삼는다.
비교 대상은 최근 4회 어닝콜에서 나온 guidance성 발언이다.
초기 guidance 후보는 revenue guidance, EPS guidance, margin outlook, demand outlook, growth outlook이다.
프로토타입에서는 revenue guidance를 우선 대상으로 둔다.
actual result 소스는 Alpha Vantage INCOME_STATEMENT API로 둔다.
초기 actual metric은 totalRevenue로 둔다.
EPS는 Alpha Vantage 응답 필드 확인 후 확장한다.
source_quarter는 guidance를 말한 어닝콜 분기다.
target_quarter는 guidance가 예측한 대상 분기다.
actual_result는 target_quarter의 실제 실적이다.
리포트 출력 항목을 ticker, call_count, summary, comparisons로 정한다.
comparisons 각 항목에는 source_quarter, target_quarter, metric, guidance_text, actual_value, interpretation을 둔다.
```

예상 파일:

```text
BUILD_STEPS.md
docs/reports/RAG_COMPARE_001_SCOPE.md
```

완료 기준:

```text
Q&A형 ask_corporate_memory 계획과 구분된다.
자동 비교 리포트의 입력/출력/범위가 문서화된다.
기존 companies → earnings_calls → transcripts → chunks → claims 구조 위에 guidance/actual_results/comparison_report를 얹는 방향이 명확하다.
```

하지 않을 것:

```text
RAG 구현 코드 작성
DB 모델 변경
pgvector 설정
LangChain 코드 작성
LangGraph 코드 작성
OpenAI API 호출
Alpha Vantage API 호출
MCP tool 구현
프론트엔드 구현
```

## RAG-COMPARE-002. guidance 테이블 설계 및 기본 모델 추가

목표:

```text
claims에서 guidance성 claim만 분리해 비교 리포트용 guidance 데이터 구조를 설계한다.
RAG 구현 전에 guidance 테이블 모델을 추가해 정규화 기반을 만든다.
```

구현 내용:

```text
guidance가 claim, chunk, company, earnings_call과 어떻게 연결되는지 정한다.
source_quarter는 guidance를 말한 어닝콜 분기다.
target_quarter는 guidance가 예측한 대상 분기다.
source_text는 실제 근거 문장이다.
metric은 초기에는 revenue 중심으로 둔다.
claims를 대체하지 않고, claims 중 미래 실적/전망으로 비교 가능한 것만 guidance로 승격한다.
```

예상 파일:

```text
backend/app/models.py
backend/app/schemas.py
docs/reports/RAG_COMPARE_SCHEMA.md
```

guidance 후보 컬럼:

```text
id
company_id
call_id
chunk_id
claim_id
source_quarter
target_quarter
target_period
metric
source_text
target_value
value_unit
direction
confidence
created_at
```

주요 필드 의미:

```text
source_quarter = guidance를 말한 어닝콜 분기
target_quarter = guidance가 예측한 대상 분기
target_period = 원문에서 표현된 기간. 예: next quarter, full year
metric = 비교할 지표. 초기에는 revenue 중심
source_text = 실제 근거 문장
target_value = 숫자 guidance가 있으면 저장할 값
value_unit = billion_usd, million_usd, percent 등
direction = increase, decrease, stable, unknown
confidence = 규칙 기반 추출 신뢰도
```

FK 후보:

```text
guidance.company_id -> companies.id
guidance.call_id -> earnings_calls.id
guidance.chunk_id -> chunks.id
guidance.claim_id -> claims.id
```

완료 기준:

```text
guidance 테이블 후보 컬럼이 정리된다.
source_quarter, target_quarter, metric, source_text의 의미가 명확하다.
claims를 대체하는 것이 아니라 claims 중 비교 가능한 전망을 정제한 테이블임이 명확하다.
```

하지 않을 것:

```text
실제 migration 적용
pgvector 설정
OpenAI embedding 호출
LangChain/LangGraph 구현
```

## RAG-COMPARE-003. guidance 후보 추출 기본 구현

목표:

```text
기존 claim 결과에서 guidance성 발언만 guidance 후보로 선별한다.
claims 저장 후 guidance 후보만 guidance 테이블에 저장되도록 최소 연결한다.
```

구현 내용:

```text
claim_type이 guidance인 claim을 우선 대상으로 둔다.
expect, guidance, outlook, next quarter, revenue 같은 키워드를 보조 기준으로 쓴다.
source_text는 claim_text 또는 원본 chunk_text 일부로 둔다.
target_quarter 추론 규칙을 정리한다.
```

초기 guidance 후보 기준:

```text
claim_type == "guidance"
metric == "revenue" 우선
claim_text에 expect / expected / guidance / outlook 포함
claim_text에 next quarter / next year / full year 등 기간 표현 포함
```

보조 키워드:

```text
expect
expected
guidance
outlook
next quarter
next year
full year
revenue
growth
margin
demand
```

source_text 기준:

```text
source_text는 우선 claim_text를 사용한다.
필요하면 나중에 chunk_text 일부를 보강 근거로 사용할 수 있다.
```

초기 target_quarter 추론 규칙:

```text
source_quarter가 2025 Q1이고 claim에 next quarter가 있으면 target_quarter는 2025 Q2
source_quarter가 2025 Q4이고 next quarter면 target_quarter는 2026 Q1
명확히 추론할 수 없으면 target_quarter는 None으로 두고 사람이 검토 가능하게 한다.
```

예상 파일:

```text
backend/app/services/guidance_extractor.py
backend/app/services/claim_extractor.py
backend/app/services/ingest_service.py
```

완료 기준:

```text
transcript → chunk → claim → guidance 후보 흐름이 정리된다.
guidance 후보에 source_text, metric, source_quarter, target_quarter가 포함된다.
기존 정규화 구조는 companies → earnings_calls → transcripts → chunks → claims → guidance 순서로 이어진다.
이후 companies -> actual_results, company/guidance/actual_results -> comparison report 구조가 붙는다.
```

하지 않을 것:

```text
LLM 기반 고급 추론
actual result 비교
리포트 생성
pgvector/embedding
```

## RAG-COMPARE-004. guidance.source_text 벡터화

목표:

```text
전체 chunk가 아니라 guidance.source_text만 embedding 대상으로 삼는다.
guidance_embeddings 저장 구조와 embedding service skeleton을 준비한다.
```

구현 내용:

```text
guidance_embeddings 구조를 설계한다.
각 embedding은 guidance.id를 참조한다.
embedding 대상 텍스트는 guidance.source_text로 고정한다.
metric별 검색을 위해 metadata에 ticker, source_quarter, target_quarter, metric을 포함한다.
PostgreSQL + pgvector를 MVP 기본 Vector DB 후보로 둔다.
현재 코드는 pgvector 적용 전에도 import가 깨지지 않도록 embedding을 직렬화된 텍스트로 저장하는 기반을 먼저 둔다.
실제 pgvector 적용 시 CREATE EXTENSION IF NOT EXISTS vector; 확인이 필요하다.
embedding 관련 코드는 embedding.py 하나에서 관리한다.
OpenAI embedding 호출은 embedding.py의 create_openai_embedding()에서 수행한다.
```

예상 파일:

```text
backend/app/models.py
backend/app/services/embedding.py
backend/requirements.txt
.env.example
```

완료 기준:

```text
guidance.source_text 벡터화 대상과 저장 구조가 결정된다.
chunk 전체 embedding을 하지 않는다는 기준이 문서화된다.
GuidanceEmbedding 모델 또는 동등한 저장 구조가 준비된다.
embedding 생성 service와 guidance embedding 저장 service의 역할이 분리된다.
import 검증이 통과한다.
```

하지 않을 것:

```text
전체 chunks 벡터화
OpenAI API 실제 호출
pgvector 설정 변경
pgvector similarity search 구현
LangChain retriever 구현
LangGraph workflow 구현
MCP tool 최종 연결
Alpha Vantage actual result 조회
자동 비교 리포트 생성
```

## RAG-COMPARE-005. Alpha Vantage Income Statement client

목표:

```text
guidance와 비교할 actual result 소스로 Alpha Vantage INCOME_STATEMENT API client를 준비한다.
이번 단계는 실제 실적 raw data를 가져오는 입구만 만든다.
```

구현 내용:

```text
ALPHA_VANTAGE_API_KEY 환경변수 이름을 정한다.
backend/app/services/alpha_vantage_client.py에 fetch_income_statement(ticker)를 만든다.
Alpha Vantage INCOME_STATEMENT endpoint를 사용한다.
ticker는 공백 제거 후 대문자로 정규화한다.
API key는 로그, print, 반환값으로 노출하지 않는다.
HTTP 오류, API 오류 메시지, 빈 응답, quarterlyReports 누락을 명확히 처리한다.
Income Statement 응답에서 symbol, quarterlyReports, fiscalDateEnding, reportedCurrency, totalRevenue를 확인한다.
초기 actual metric은 revenue이며, quarterlyReports[].totalRevenue를 revenue actual result 후보로 둔다.
fiscalDateEnding은 target_quarter 매핑에 사용할 실제 분기 종료일 기준값으로 본다.
EPS는 이번 단계에서 구현하지 않고, 응답 필드 확인 후 다음 확장 후보로 둔다.
```

예상 파일:

```text
backend/app/services/alpha_vantage_client.py
backend/.env.example
docs/reports/ALPHA_VANTAGE_INCOME_STATEMENT.md
```

완료 기준:

```text
Alpha Vantage Income Statement API 호출 책임 파일이 정해진다.
ALPHA_VANTAGE_API_KEY 설정 기준이 문서화된다.
fetch_income_statement(ticker) 대표 함수가 준비된다.
quarterlyReports[].totalRevenue를 revenue actual result 후보로 사용할 수 있다는 기준이 정리된다.
fiscalDateEnding을 target_quarter 매핑에 사용할 수 있다는 기준이 정리된다.
아직 저장, 비교, 리포트 생성은 하지 않는다.
```

하지 않을 것:

```text
API key 노출
actual_results 테이블 저장
guidance와 actual result 비교
자동 비교 리포트 생성
LangChain 연결
LangGraph 연결
MCP tool 최종 리포트 연결
EPS 구현
불필요한 DB schema 변경
리포트 생성
```

## RAG-COMPARE-006. 최근 4회 어닝콜 guidance 검색

목표:

```text
ticker 기준 최근 4회 어닝콜에서 guidance 근거를 검색한다.
Corporate Memory의 기준 데이터는 회사가 과거에 말한 guidance다.
```

구현 내용:

```text
companies.ticker로 company를 찾는다.
earnings_calls에서 최근 call_count개를 가져온다.
정렬 기준은 event_date desc를 우선하고, created_at desc/id desc를 보조로 둔다.
해당 earnings_call과 연결된 guidance만 검색 대상으로 제한한다.
guidance.call_id IN recent_call_ids 조건으로 범위를 좁힌다.
초기 metric은 revenue 중심으로 둔다.
guidance.metric == "revenue"를 우선하고, 필요하면 source_text에 revenue가 포함된 guidance도 보조 후보로 허용한다.
반환값은 GPT 리포트가 아니라 guidance 후보 목록이다.
```

예상 파일:

```text
backend/app/services/guidance_retriever.py
backend/app/mcp/mcp_server.py
```

완료 기준:

```text
ticker 기준 company를 찾을 수 있다.
최근 4회 earnings_call을 가져올 수 있다.
해당 call들과 연결된 guidance 후보를 조회할 수 있다.
metric=revenue 기준으로 필터링할 수 있다.
검색 결과에 guidance_id, source_quarter, target_quarter, metric, source_text, confidence가 포함된다.
MCP tool 또는 명확한 호출 진입점으로 결과를 확인할 수 있다.
```

하지 않을 것:

```text
Alpha Vantage actual result와 매칭
자동 비교 리포트 생성
LangChain retriever 구현
LangGraph workflow 구현
Trust Score 계산
embedding similarity search
사용자 질문 기반 Q&A 검색
전체 transcript 검색
```

## RAG-COMPARE-007. guidance 기준 actual result 매칭

목표:

```text
guidance가 예측한 target_quarter의 실제 실적 actual result를 찾는다.
```

구현 내용:

```text
guidance.source_quarter와 target_period로 target_quarter를 확인한다.
예: 2025 Q1 call + next quarter -> 2025 Q2
fetch_income_statement(ticker)로 Alpha Vantage Income Statement raw JSON을 가져온다.
target_quarter에 해당하는 quarterlyReports[].totalRevenue를 찾는다.
초기 metric은 revenue로 제한한다.
target_quarter와 fiscalDateEnding 매핑이 불명확하면 보수적으로 상태값을 남긴다.
```

예상 파일:

```text
backend/app/services/guidance_retriever.py
backend/app/services/actual_result_context.py
backend/app/services/alpha_vantage_client.py
```

완료 기준:

```text
guidance별 actual result context가 dict/list 형태로 만들어진다.
actual result 누락 시 명확한 상태값을 가진다.
```

하지 않을 것:

```text
GPT 리포트 생성
프론트엔드 표시
EPS 비교
```

## RAG-COMPARE-008. comparison context 구성

목표:

```text
guidance와 actual result를 GPT 리포트 입력용 context로 정리한다.
```

구현 내용:

```text
guidance_text, actual_value, source_quarter, target_quarter, metric을 하나의 dict/list로 묶는다.
비교 가능한 항목과 보류 항목을 구분한다.
리포트 생성 전 입력 구조를 고정한다.
```

예상 파일:

```text
backend/app/services/comparison_context_service.py
```

완료 기준:

```text
최근 4회 guidance 기준 comparison context가 만들어진다.
GPT에 넘길 입력 구조가 명확하다.
```

하지 않을 것:

```text
GPT 리포트 생성
LangChain 구현
LangGraph 구현
프론트엔드 표시
```

## RAG-COMPARE-009. LangChain comparison chain

목표:

```text
guidance retriever, prompt template, OpenAI model call을 LangChain chain으로 묶는다.
```

구현 내용:

```text
comparison context를 prompt에 넣는 template을 만든다.
모델 출력 형식을 summary와 comparisons로 고정한다.
각 comparison에는 guidance_text, actual_value, interpretation을 포함한다.
```

예상 파일:

```text
backend/app/services/comparison_chain.py
backend/app/prompts/guidance_comparison_prompt.md
backend/requirements.txt
```

완료 기준:

```text
comparison context를 넣으면 리포트 초안 dict를 반환하는 chain 설계가 정리된다.
OpenAI model call 위치와 prompt 입력값이 명확하다.
```

하지 않을 것:

```text
LangGraph workflow 구성
MCP tool 연결
프론트엔드 구현
```

## RAG-COMPARE-010. LangGraph report workflow

목표:

```text
자동 guidance comparison report 생성을 LangGraph node workflow로 구성한다.
```

구현 내용:

```text
load_recent_earnings_calls
retrieve_guidance_candidates
load_actual_results_for_guidance
build_comparison_context
generate_comparison_report
format_report
```

예상 파일:

```text
backend/app/workflows/guidance_comparison_graph.py
backend/app/services/guidance_retriever.py
backend/app/services/actual_result_context.py
backend/app/services/comparison_context_service.py
backend/app/services/comparison_chain.py
```

완료 기준:

```text
ticker와 call_count를 넣으면 guidance 기준 node 흐름이 자동 리포트 생성까지 이어지는 설계가 준비된다.
각 node의 입력/출력 상태가 정의된다.
```

하지 않을 것:

```text
사용자 질문 처리 graph
관리자 화면
프론트엔드 구현
```

## RAG-COMPARE-011. MCP tool 연결

목표:

```text
MCP에서 자동 guidance comparison report를 실행할 tool을 연결한다.
```

구현 내용:

```text
generate_recent_guidance_comparison_report(ticker: str, call_count: int = 4) -> dict
tool을 준비한다.
tool은 ticker 기준으로 최근 4회 guidance와 target_quarter actual result 비교 리포트를 반환한다.
FastAPI router를 직접 호출하지 않고 service/workflow 계층을 재사용한다.
```

예상 파일:

```text
backend/app/mcp/mcp_server.py
backend/app/workflows/guidance_comparison_graph.py
backend/app/schemas.py
```

반환 예시:

```json
{
  "ticker": "NVDA",
  "call_count": 4,
  "summary": "최근 4회 어닝콜에서 NVIDIA는 revenue와 AI demand에 대해 지속적으로 긍정적인 전망을 제시했습니다.",
  "comparisons": [
    {
      "source_quarter": "2025 Q1",
      "target_quarter": "2025 Q2",
      "metric": "revenue",
      "guidance_text": "We expect revenue...",
      "actual_value": "44.8B",
      "interpretation": "실제 결과는 guidance와 대체로 근접했습니다."
    }
  ]
}
```

완료 기준:

```text
MCP tool 하나로 ticker와 call_count를 받아 자동 비교 리포트를 생성할 수 있다.
반환값에 summary와 comparisons가 포함된다.
```

하지 않을 것:

```text
사용자 질문형 ask_corporate_memory tool
프론트엔드 구현
Trust Score 구현
```
