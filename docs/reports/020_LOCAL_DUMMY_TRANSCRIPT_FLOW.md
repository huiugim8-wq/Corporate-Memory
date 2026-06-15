# 020 Local Synthetic Dummy Transcript Flow

## 목적

FMP Transcript API가 구독 제한으로 막혀 있는 동안, 유료 제한 endpoint를 우회하지 않고 MVP 파이프라인을 계속 테스트하기 위한 임시 흐름이다.

회사 metadata는 FMP Company Profile API에서 가져오고, transcript 원문은 직접 작성한 local synthetic dummy 파일에서 읽는다.

## 선택 ticker

우선 ticker는 `NVDA`를 기준으로 한다.

## 파일

```text
backend/data/semiconductor_dummy_transcript.txt
backend/app/services/local_transcript_loader.py
backend/app/mcp/mcp_server.py
```

## 흐름

```text
FMP Company Profile API
→ companyName / industry 확보

backend/data/semiconductor_dummy_transcript.txt
→ synthetic raw_text 확보

build_ingest_payload_from_local_transcript(...)
→ TranscriptIngestRequest 호환 payload 생성

ingest_local_transcript(...)
→ ingest_transcript_payload(...) service로 DB 저장
```

## 아직 하지 않은 것

- FMP Transcript API 호출
- 유료 제한 endpoint 우회
- 실제 어닝콜 전문 복제
- 공개 웹 transcript 원문 무단 복제
- RAG / pgvector / OpenAI API
- 프론트엔드 / 관리자 화면 / Trust Score

## 다음 단계

1. FMP Company Profile API가 현재 API key로 사용 가능한지 확인한다.
2. `build_ingest_payload_from_local_transcript("NVDA", 2025, 2)`가 payload를 만드는지 확인한다.
3. DB 연결이 가능한 환경에서 `ingest_local_transcript("NVDA", 2025, 2)`를 실행해 chunks/claims 저장 count를 확인한다.
