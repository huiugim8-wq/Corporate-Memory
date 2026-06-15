# RAG-COMPARE-004 guidance.source_text 벡터화 저장 기반

## 목적

자동 guidance 비교 리포트 프로토타입에서는 전체 `chunks.chunk_text`가 아니라 `guidance.source_text`만 우선 벡터화한다.

이유:

```text
chunks = 어닝콜 원문을 speaker/section 기준으로 넓게 자른 텍스트
guidance.source_text = 실제 실적과 비교 가능한 전망성 근거 문장
```

초기 검색 대상이 너무 넓으면 리포트 생성에 필요 없는 문장이 많이 섞인다. 따라서 먼저 비교 가능한 guidance 근거만 벡터화한다.

## 저장 구조

후보 테이블:

```text
guidance_embeddings
- id
- guidance_id
- embedding
- embedding_model
- created_at
```

FK:

```text
guidance_embeddings.guidance_id -> guidance.id
```

현재 구현에서는 import 안정성을 위해 `embedding`을 직렬화된 JSON 문자열로 저장하는 구조를 먼저 둔다.

나중에 pgvector를 적용하면 `embedding` 컬럼은 `pgvector.sqlalchemy.Vector` 타입으로 전환하는 migration이 필요하다.

## guidance와 embedding의 관계

처음에는 guidance 1개에 embedding 1개로 생각해도 된다.

하지만 embedding model을 바꾸거나 재생성할 수 있으므로, 장기적으로는 1:N 관계도 가능하다.

```text
guidance 1개
→ guidance_embeddings 여러 개 가능
  - text-embedding-3-small
  - 다른 embedding model
  - 재생성 버전
```

그래서 `embedding_model`을 같이 저장한다.

## service 역할

### embedding.py

역할:

```text
guidance 테이블에서 아직 embedding이 없는 row를 읽고,
source_text를 embedding으로 바꿔,
guidance_embeddings 테이블에 저장하는 전체 흐름
```

embedding 관련 코드는 `backend/app/services/embedding.py` 하나에서 관리한다.

대표 함수:

```python
create_openai_embedding(text: str) -> list[float]
embed_guidance_source_texts(db: Session, limit: int | None = None) -> int
```

사용자가 먼저 읽을 파일은 `embedding.py`다.

흐름:

```text
guidance.source_text
→ embedding
→ guidance_embeddings.embedding

guidance.id
→ guidance_embeddings.guidance_id
```

`OPENAI_API_KEY`와 `OPENAI_EMBEDDING_MODEL`은 환경변수에서 읽는다.
API key는 로그나 응답으로 출력하지 않는다.

이번 단계에서는 FastAPI endpoint에는 연결하지 않고, MCP tool에서 호출 가능한 진입점만 둔다.

## pgvector 설정 메모

MVP 기본 Vector DB 후보는 PostgreSQL + pgvector다.

필요할 수 있는 DB 명령:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

필요할 수 있는 Python 의존성:

```text
pgvector
```

현재 작업에서는 운영 DB에 extension을 강제로 적용하지 않는다.

현재 프로젝트에는 Alembic migration이 없고 `Base.metadata.create_all()` 기반이므로, pgvector 전환 시에는 별도 migration 전략을 먼저 정해야 한다.

## 환경변수

`.env.example`에 아래 값을 추가한다.

```text
OPENAI_API_KEY=
```

이번 단계에서는 실제 OpenAI API 호출을 하지 않는다.

## 하지 않을 것

이번 단계에서 하지 않을 것:

```text
자동 비교 리포트 생성 안 함
Alpha Vantage actual result 조회 안 함
LangChain retriever 구현 안 함
LangGraph workflow 구현 안 함
MCP tool 최종 연결 안 함
pgvector similarity search 구현 안 함
OpenAI Chat Completion 답변 생성 안 함
기존 chunker/claim_extractor/guidance_extractor 대규모 변경 안 함
```

## 다음 단계

다음 단계 후보는 두 갈래다.

```text
RAG-COMPARE-005 Alpha Vantage Income Statement client
또는
pgvector extension/migration 전략 확정
```
