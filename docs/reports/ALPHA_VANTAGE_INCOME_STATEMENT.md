# Alpha Vantage Income Statement actual result 기준

## 1. 이 API를 쓰는 이유

자동 guidance 비교 리포트는 두 종류의 데이터가 필요하다.

```text
guidance = 어닝콜에서 회사가 말한 예상
actual result = 실제 발표된 실적 숫자
```

`guidance`는 기존 어닝콜 transcript, chunk, claim, guidance 흐름에서 만든다.
`actual result`는 외부 재무제표 API에서 가져와야 하므로, 초기 소스로 Alpha Vantage `INCOME_STATEMENT` API를 사용한다.

## 2. Endpoint 형태

```text
https://www.alphavantage.co/query?function=INCOME_STATEMENT&symbol=NVDA&apikey=...
```

실제 코드는 API key를 직접 문자열에 노출하지 않고 query parameter로 전달한다.

## 3. 필요한 환경변수

```text
ALPHA_VANTAGE_API_KEY=
```

API key는 `backend/.env` 또는 실행 환경변수에 둔다.
API key 값은 로그, print, API 응답, 문서에 출력하지 않는다.

## 4. 주요 응답 필드

초기 단계에서 우선 확인할 필드는 다음과 같다.

```text
symbol
quarterlyReports
quarterlyReports[].fiscalDateEnding
quarterlyReports[].reportedCurrency
quarterlyReports[].totalRevenue
```

## 5. Revenue actual result 기준

RAG-COMPARE 초기 프로토타입의 actual metric은 `revenue`로 둔다.

```text
revenue actual result = quarterlyReports[].totalRevenue
```

`guidance.metric == "revenue"`인 guidance는 이후 단계에서 `totalRevenue`와 비교할 수 있다.

## 6. target quarter 매핑 기준

`quarterlyReports[].fiscalDateEnding`은 실제 재무제표 분기 종료일이다.
이 값은 이후 `guidance.target_quarter`와 actual result를 연결할 때 사용할 수 있다.

예:

```text
guidance.target_quarter = 2025 Q2
actual result fiscalDateEnding = 2025년 Q2에 해당하는 분기 종료일
```

정확한 fiscal calendar 매핑은 이후 actual result 저장/비교 단계에서 보강한다.

## 7. EPS 제외 기준

이번 RAG-COMPARE-005에서는 EPS를 구현하지 않는다.

이유:

```text
초기 비교 metric은 revenue 하나로 좁혀야 guidance 추출, actual result 매핑, 리포트 생성 기준을 단순하게 검증할 수 있다.
EPS는 Alpha Vantage 응답 필드와 회사별 회계 기준을 확인한 뒤 다음 확장 후보로 둔다.
```

## 8. 아직 하지 않는 것

```text
actual_results 테이블 저장
guidance와 actual result 비교
자동 비교 리포트 생성
LangChain 연결
LangGraph 연결
MCP tool 최종 리포트 연결
EPS 구현
DB schema 변경
```
