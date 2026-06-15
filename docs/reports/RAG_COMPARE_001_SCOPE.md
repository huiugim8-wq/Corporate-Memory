# RAG-COMPARE-001 자동 guidance 비교 리포트 범위 정의

## 1. 입력 범위

입력은 `ticker`를 기본으로 둔다.

기본 비교 대상 개수는 `call_count = 4`다.

예:

```text
NVDA를 넣으면 최근 4회 NVIDIA 어닝콜을 비교 대상으로 삼는다.
```

이번 RAG-COMPARE 트랙은 사용자 질문 기반 Q&A가 아니다. 사용자가 자연어 질문을 입력하는 방식이 아니라, 특정 ticker를 기준으로 최근 어닝콜 guidance와 실제 실적을 자동 비교하는 리포트 생성 흐름이다.

## 2. 비교 대상

비교 대상은 최근 4회 어닝콜에서 나온 guidance성 발언이다.

초기 guidance 후보:

```text
revenue guidance
EPS guidance
margin outlook
demand outlook
growth outlook
```

프로토타입에서는 `revenue` 중심으로 시작하는 것을 권장한다. 이유는 actual result와 비교할 때 Alpha Vantage Income Statement의 `totalRevenue`와 가장 먼저 연결하기 쉽기 때문이다.

## 3. 실제 실적 데이터 소스

실제 실적 데이터 소스는 Alpha Vantage `INCOME_STATEMENT` API로 둔다.

초기 actual metric:

```text
totalRevenue
```

EPS는 Alpha Vantage 응답 필드와 분기별 매핑 가능성을 확인한 뒤 확장한다.

이번 단계에서는 Alpha Vantage API를 호출하지 않는다. 실제 호출 client는 이후 `RAG-COMPARE-005`에서 다룬다.

## 4. 비교 기준

비교 기준은 아래 세 값을 중심으로 둔다.

```text
source_quarter = guidance를 말한 어닝콜 분기
target_quarter = guidance가 예측한 대상 분기
actual_result = target_quarter의 실제 실적
```

예:

```text
2025 Q1 어닝콜에서 2025 Q2 revenue를 예상
→ 2025 Q2 실제 revenue와 비교
```

초기에는 guidance 문장 안의 `next quarter`, `next fiscal year`, `second half` 같은 표현을 단순 규칙으로 해석하는 방향을 검토한다. 복잡한 기간 해석은 이후 단계에서 보강한다.

## 5. 출력 리포트 형식

예상 반환 형태:

```json
{
  "ticker": "NVDA",
  "call_count": 4,
  "summary": "최근 4회 어닝콜에서 NVIDIA는 revenue 성장에 대해 긍정적인 전망을 반복했습니다.",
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

`summary`는 전체 흐름을 요약한다.

`comparisons`는 guidance별 비교 결과 목록이다.

## 6. 기존 정규화 구조와의 관계

기존 구조는 버리지 않는다.

```text
companies
↓
earnings_calls
↓
transcripts
↓
chunks
↓
claims
```

RAG-COMPARE는 이 위에 아래 구조를 얹는 방향이다.

```text
claims 중 guidance성 발언
→ guidance
→ guidance.source_text embedding
→ actual_results와 비교
→ comparison report
```

의미:

```text
claims = 중요한 주장 전체
guidance = claims 중 미래 실적/전망으로 비교 가능한 것
actual_results = 실제 실적 값
comparison report = guidance와 actual_result를 묶어 해석한 결과
```

따라서 기존 `chunker`, `claim_extractor`, `ingest_service` 흐름은 유지한다. RAG-COMPARE는 기존 저장 파이프라인을 대체하는 것이 아니라, 저장된 claim 중 비교 가능한 guidance를 선별해 actual result와 연결하는 고도화 레이어다.

## 7. 하지 않을 것

이번 단계에서 하지 않을 것:

```text
코드 구현 안 함
DB 모델 변경 안 함
pgvector 설정 안 함
LangChain 코드 작성 안 함
LangGraph 코드 작성 안 함
OpenAI API 호출 안 함
Alpha Vantage API 호출 안 함
MCP tool 구현 안 함
프론트엔드 구현 안 함
```

## 다음 단계

다음 단계는 `RAG-COMPARE-002. guidance 테이블 설계`다.

여기서는 `claims` 중 어떤 데이터를 `guidance`로 승격할지, 그리고 `source_quarter`, `target_quarter`, `metric`, `source_text`를 어떤 컬럼으로 둘지 설계한다.
