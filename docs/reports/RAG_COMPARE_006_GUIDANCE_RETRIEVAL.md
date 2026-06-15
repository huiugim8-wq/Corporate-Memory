# RAG-COMPARE-006 최근 어닝콜 guidance 검색 기준

## 1. 목적

이번 단계는 자동 비교 리포트를 생성하는 단계가 아니다.
`ticker` 기준으로 최근 어닝콜에서 비교 후보가 될 guidance를 DB에서 조회하는 retrieval 준비 단계다.

```text
ticker
→ company 조회
→ 최근 earnings_calls 조회
→ guidance.call_id 기준으로 guidance 후보 조회
→ metric=revenue 중심 필터링
```

## 2. 조회 기준

### company 조회

```text
companies.ticker == ticker
```

ticker는 공백을 제거하고 대문자로 정규화한다.

### 최근 earnings_call 조회

기본 `call_count`는 4다.

정렬 기준:

```text
event_date desc
created_at desc
id desc
```

`event_date`가 있으면 실제 어닝콜 날짜를 우선하고, 없거나 같은 값이면 생성 시각과 id를 보조 기준으로 사용한다.

### guidance 조회

```text
guidance.call_id IN recent_call_ids
```

이 조건으로 최근 어닝콜과 연결된 guidance만 비교 후보로 제한한다.

## 3. metric 기준

초기 프로토타입은 `revenue` 중심이다.

```text
guidance.metric == "revenue"
또는
guidance.source_text에 "revenue" 포함
```

나중에 `margin`, `EPS`, `demand` 등으로 확장할 수 있지만, 이번 단계에서는 revenue 후보 조회 흐름을 먼저 고정한다.

## 4. 반환 형태

반환값은 GPT 리포트가 아니라 guidance 후보 목록이다.

```json
{
  "ticker": "NVDA",
  "call_count": 4,
  "company_found": true,
  "recent_call_count": 4,
  "guidance_count": 3,
  "guidance": [
    {
      "guidance_id": 1,
      "source_quarter": "2025 Q1",
      "target_quarter": "2025 Q2",
      "target_period": "next quarter",
      "metric": "revenue",
      "source_text": "We expect revenue...",
      "direction": "increase",
      "confidence": 0.7
    }
  ]
}
```

## 5. 구현 파일

```text
backend/app/services/guidance_retriever.py
backend/app/mcp/mcp_server.py
```

`guidance_retriever.py`는 실제 DB 조회 service다.
`mcp_server.py`의 MCP tool은 DB session을 열고 service를 호출하는 외부 진입점이다.

## 6. 아직 하지 않는 것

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
