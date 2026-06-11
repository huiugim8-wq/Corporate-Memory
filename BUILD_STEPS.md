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
mcp_server.py에서 FastMCP 서버 객체를 만든다.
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
backend/app/services/transcript_adapter.py
```

함수 후보:

```text
to_ingest_payload(source_data: dict[str, object]) -> dict[str, object]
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
backend/app/services/transcript_adapter.py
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

## MCP020. RAG 준비 단계

목표:

```text
pgvector/OpenAI 연결 전에 어떤 데이터를 검색 대상으로 삼을지 정리한다.
```

만질 파일:

```text
BUILD_STEPS.md
docs/reports/
```

완료 기준:

```text
claim/chunk 기반 검색 요구사항을 정의한다.
embedding 대상 컬럼 후보를 정리한다.
예: chunks.chunk_text, claims.claim_text
검색 결과에서 company, quarter, speaker, section을 추적하는 기준을 정리한다.
```

주의:

```text
이 단계에서는 pgvector, OpenAI API, LangGraph를 구현하지 않는다.
RAG 구현은 이 이후 별도 단계에서 진행한다.
```

## MCP021. 프론트 연결 준비

목표:

```text
프론트가 호출할 API와 화면 후보를 정리한다.
```

만질 파일:

```text
BUILD_STEPS.md
docs/reports/
```

API 후보:

```text
POST /ingest/transcript
GET /companies
GET /earnings-calls
GET /transcripts/{id}/chunks
GET /transcripts/{id}/claims
```

화면 후보:

```text
ingest 실행 버튼
회사/어닝콜 목록
transcript 원문 보기
chunk 목록 보기
claim 목록 및 필터
```

완료 기준:

```text
프론트가 필요로 하는 API 목록과 응답 모양이 정리된다.
아직 실제 프론트 구현은 하지 않는다.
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
