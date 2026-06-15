# FMP dummy transcript data

이 폴더는 FMP Transcript API 응답 모양을 흉내 낸 synthetic dummy 데이터를 보관한다.

## 파일

```text
semiconductor_top10_recent4_transcripts.json
```

## 형식

각 항목은 FMP transcript raw response와 비슷하게 아래 필드를 가진다.

```json
{
  "symbol": "NVDA",
  "period": "Q3",
  "quarter": 3,
  "year": 2025,
  "date": "2025-11-20",
  "content": "Operator: ..."
}
```

`period`는 사람이 보기 쉬운 FMP 스타일 분기 표시이고, `quarter`는 현재 `fmp_adapter.py`가 읽기 쉬운 숫자 분기 값이다.

## 포함 종목

```text
NVDA
TSM
AVGO
ASML
AMD
QCOM
TXN
ARM
MU
INTC
```

각 종목마다 최근 4회차 synthetic transcript가 들어 있다.

## 주의

이 데이터는 실제 어닝콜 원문이 아니다.
MVP chunking, claim extraction, guidance 추출, adapter 테스트를 위한 직접 작성 synthetic 데이터다.
