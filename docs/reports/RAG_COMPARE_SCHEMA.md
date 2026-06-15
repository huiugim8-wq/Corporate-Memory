# RAG-COMPARE-002-003 guidance 설계 및 후보 추출 규칙

## 목적

이 문서는 자동 guidance 비교 리포트를 만들기 위한 `guidance` 데이터 구조와 후보 추출 규칙을 정리한다.

이번 작업은 RAG 이전 정규화 기본 구현 단계다.

실제 RAG, pgvector, OpenAI embedding, LangChain, LangGraph, Alpha Vantage actual result 비교는 하지 않는다.

다만 guidance 테이블 모델과 guidance 후보 추출 service는 최소 구현 대상으로 둔다.

## RAG-COMPARE-002 = guidance 데이터 구조 / 테이블 설계

### 목표

`claims`에서 guidance성 claim만 분리해 비교 리포트용 `guidance` 데이터 구조를 설계한다.

`claims`는 중요한 주장 전체를 담는다.

`guidance`는 그중 미래 실적이나 전망을 말해서 실제 실적과 비교 가능한 claim만 정제한 데이터다.

즉, `guidance`는 `claims`를 대체하지 않는다. `claims` 위에 얹히는 비교 리포트용 파생 구조다.

## 기존 정규화 구조와의 관계

기존 구조는 아래 순서로 유지한다.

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
↓
guidance
```

이후 actual result와 comparison report 구조가 병렬로 붙는다.

```text
companies -> actual_results
company/guidance/actual_results -> trust_scores 또는 comparison report
```

초기에는 Trust Score를 구현하지 않는다. 다만 나중에 guidance와 actual result 비교 결과를 신뢰도 또는 평가 점수로 확장할 수 있도록 관계만 열어 둔다.

## guidance 후보 컬럼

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

## 컬럼 의미

```text
id = guidance row의 기본 식별자
company_id = 어떤 회사의 guidance인지 연결
call_id = guidance가 나온 어닝콜
chunk_id = guidance가 나온 원문 chunk
claim_id = guidance로 승격된 원래 claim
source_quarter = guidance를 말한 어닝콜 분기
target_quarter = guidance가 예측한 대상 분기
target_period = 원문에서 표현된 기간. 예: next quarter, full year
metric = revenue, EPS, margin, demand, growth 같은 비교 기준
source_text = 실제 근거 문장
target_value = guidance에 수치 목표가 있는 경우의 값
value_unit = billion_usd, million_usd, percent 등
direction = increase, decrease, stable, unknown
confidence = 규칙 기반 추출 신뢰도
created_at = 생성 시각
```

프로토타입에서는 `metric = revenue`를 우선한다.

EPS, margin, demand, growth는 후보로 남기되, actual result와 안정적으로 연결할 수 있는지 확인한 뒤 확장한다.

## FK 후보

```text
guidance.company_id -> companies.id
guidance.call_id -> earnings_calls.id
guidance.chunk_id -> chunks.id
guidance.claim_id -> claims.id
```

이 관계를 두면 guidance 하나가 어떤 회사, 어떤 어닝콜, 어떤 chunk, 어떤 claim에서 왔는지 추적할 수 있다.

## RAG-COMPARE-003 = guidance 후보 추출 규칙

### 목표

기존 claim 결과에서 guidance성 발언만 guidance 후보로 선별한다.

claim 추출은 이미 중요한 문장을 넓게 잡는 단계다. guidance 추출은 그중 실제 실적과 비교 가능한 미래 전망만 좁히는 단계다.

## 초기 guidance 후보 기준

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

## source_text 기준

초기 `source_text`는 `claim_text`를 우선 사용한다.

다만 claim이 너무 짧거나 문맥이 부족하면 원본 `chunk_text` 일부를 함께 사용할 수 있다.

```text
source_text 후보 1순위 = claim.claim_text
source_text 후보 2순위 = claim이 나온 chunk.chunk_text 중 해당 문장 주변 일부
```

## source_quarter 기준

`source_quarter`는 guidance가 나온 어닝콜의 `earnings_calls.quarter`를 사용한다.

예:

```text
earnings_calls.quarter = 2025 Q1
→ source_quarter = 2025 Q1
```

## target_quarter 추론 규칙

초기에는 단순 규칙으로 시작한다.

```text
source_quarter가 2025 Q1이고 claim에 next quarter가 있으면 target_quarter는 2025 Q2
source_quarter가 2025 Q2이고 claim에 next quarter가 있으면 target_quarter는 2025 Q3
source_quarter가 2025 Q3이고 claim에 next quarter가 있으면 target_quarter는 2025 Q4
source_quarter가 2025 Q4이고 claim에 next quarter가 있으면 target_quarter는 2026 Q1
```

기간 표현이 `full year`, `next year`, `second half`처럼 분기 하나로 바로 매핑하기 어려우면 `target_quarter = None`으로 둔다.

그 대신 `target_period`에 원문 기간 표현을 남긴다.

```text
명확히 추론할 수 없으면 target_quarter는 None
target_period에는 full year, next year, second half 같은 표현 저장
사람이 검토 가능하게 둔다
```

## 전체 흐름

```text
transcript
→ chunk
→ claim
→ guidance 후보
→ guidance.source_text embedding
→ actual_results와 비교
→ comparison report
```

## claims와 guidance의 차이

```text
claims = 중요한 주장 전체
guidance = claims 중 미래 실적/전망으로 actual result와 비교 가능한 주장
```

예:

```text
"AI demand is strong." = claim일 수 있음
"We expect data center revenue to grow next quarter." = guidance 후보
```

전자는 중요한 진술이지만 실제 실적값과 직접 비교하기 어렵다.

후자는 revenue와 next quarter가 있어 target_quarter actual result와 비교할 수 있다.

## 이번 기본 구현 범위

```text
Guidance ORM 모델 추가
GuidanceRead Pydantic schema 추가
guidance_extractor.py에 규칙 기반 후보 추출 함수 추가
ingest_service.py에서 claim 저장 후 guidance 후보 저장 연결
```

## 하지 않을 것

이번 단계에서 하지 않을 것:

```text
실제 migration 적용 안 함
pgvector 설정 안 함
OpenAI embedding 호출 안 함
LLM 기반 고급 추론 안 함
actual result 비교 안 함
comparison report 생성 안 함
MCP tool 구현 안 함
```

## 다음 단계

다음 단계 후보는 `RAG-COMPARE-004. guidance.source_text 벡터화`다.

다만 구현 전에 `actual_results` 설계를 먼저 보강해도 된다. 실제 비교 리포트는 guidance와 actual result가 함께 있어야 하므로, revenue 중심 actual result 구조를 먼저 잡는 것도 자연스럽다.
