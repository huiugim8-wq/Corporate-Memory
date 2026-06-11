# 014 FMP API 설정 준비

## 목적

MCP014는 FMP API를 실제로 호출하기 전 필요한 설정값과 책임 범위를 준비하는 단계다.

이번 단계에서는 실제 FMP API 호출, 네트워크 요청, MCP tool 연결, DB 저장을 하지 않는다.

## 추가한 환경변수

`backend/.env.example`에 아래 값을 추가했다.

```text
FMP_API_KEY=
```

실제 API key는 `backend/.env`에 들어갈 수 있지만, 코드나 문서에 직접 적지 않는다.

기존 DB 연결 예시도 함께 유지한다.

```text
DATABASE_URL=postgresql+psycopg://localhost:5432/corporate_memory
```

## fmp_client.py 역할

파일 위치:

```text
backend/app/services/fmp_client.py
```

역할:

```text
FMP API 호출 담당 service 자리
```

현재 함수:

```python
fetch_fmp_transcript(ticker: str, quarter: str | None = None) -> dict[str, object]
```

현재는 `NotImplementedError`를 발생시키는 skeleton이다. 실제 HTTP 호출은 MCP015에서 구현한다.

## FMP endpoint 후보

아래 endpoint는 후보로만 기록한다.

```text
https://financialmodelingprep.com/api/v3/earning_call_transcript/{ticker}
```

정확한 endpoint, version, query parameter, 응답 구조는 MCP015에서 실제 FMP 문서와 응답을 확인한 뒤 확정한다.

## 아직 하지 않은 것

- 실제 FMP API 호출
- API key 사용
- httpx/requests/aiohttp 호출 코드 작성
- MCP tool 연결
- `/ingest/transcript` 호출
- DB 저장
- chunker / claim_extractor / ingest.py 수정
- RAG, pgvector, OpenAI, 프론트 구현

## MCP015에서 할 일

1. FMP API 문서 또는 실제 응답 예시를 확인한다.
2. `FMP_API_KEY`를 환경변수에서 읽는다.
3. API key가 없을 때 명확한 에러를 반환하거나 발생시킨다.
4. `fetch_fmp_transcript()`에서 실제 FMP transcript endpoint를 호출한다.
5. raw response를 `dict[str, object]` 형태로 반환한다.
6. 아직 normalize와 DB 저장은 하지 않는다.
