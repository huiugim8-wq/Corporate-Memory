"""Transcript ingest 저장 service.

이 파일은 FastAPI endpoint와 MCP tool이 함께 재사용할 저장 서비스를 담는다.
router는 HTTP 요청 입구 역할만 하고, 실제 DB 저장 흐름은 이 service가 담당한다.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Chunk, Claim, Company, EarningsCall, Transcript
from app.schemas import TranscriptIngestRequest, TranscriptIngestResponse
from app.services.chunker import chunk_transcript
from app.services.claim_extractor import extract_claims


def ingest_transcript_payload(
    payload: TranscriptIngestRequest,
    db: Session,
) -> TranscriptIngestResponse:
    """TranscriptIngestRequest payload를 DB 저장 파이프라인에 넣는다.

    FastAPI와 MCP가 같은 저장 로직을 쓰도록 만든 대표 저장 함수다.
    commit/rollback은 이 service 안에서 처리한다.
    """
    try:
        # ticker는 회사 식별용 심볼이다.
        # 같은 회사를 같은 값으로 찾기 위해 공백을 제거하고 대문자로 통일한다.
        ticker = payload.ticker.upper().strip()

        # 먼저 같은 ticker의 회사가 DB에 이미 있는지 찾는다.
        # 있으면 기존 회사를 다시 사용하고, 없으면 새로 만든다.
        company = db.scalar(select(Company).where(Company.ticker == ticker))
        if company is None:
            company = Company(
                ticker=ticker,
                name=payload.company_name.strip(),
                industry=payload.industry.strip() if payload.industry else None,
            )
            db.add(company)
            db.flush()

        # EarningsCall은 어느 회사의 어느 분기 어닝콜인지 저장한다.
        earnings_call = EarningsCall(
            company_id=company.id,
            quarter=payload.quarter.strip(),
            event_date=payload.event_date,
            source_url=payload.source_url.strip() if payload.source_url else None,
        )
        db.add(earnings_call)
        db.flush()

        # Transcript는 어닝콜 원문 전체를 저장한다.
        transcript = Transcript(
            call_id=earnings_call.id,
            raw_text=payload.raw_text,
            language=payload.language.strip() or "en",
        )
        db.add(transcript)
        db.flush()

        # raw_text를 chunk로 자르고, 각 chunk에서 claim 후보를 뽑아 같은 트랜잭션에 저장한다.
        chunk_data_list = chunk_transcript(payload.raw_text)
        claim_count = 0
        for chunk_data in chunk_data_list:
            chunk = Chunk(
                transcript_id=transcript.id,
                chunk_index=chunk_data["chunk_index"],
                section=chunk_data["section"],
                speaker=chunk_data["speaker"],
                chunk_text=chunk_data["chunk_text"],
            )
            db.add(chunk)
            db.flush()

            # 확인필요함: 현재 claim 저장은 chunk_text에서 키워드 기반으로 뽑은 임시 claim을 저장한다.
            claim_data_list = extract_claims(chunk.chunk_text)
            for claim_data in claim_data_list:
                claim = Claim(
                    chunk_id=chunk.id,
                    company_id=company.id,
                    topic=claim_data["topic"],
                    claim_type=claim_data["claim_type"],
                    claim_text=claim_data["claim_text"],
                    period_target=claim_data["period_target"],
                    metric=claim_data["metric"],
                    direction=claim_data["direction"],
                    confidence=claim_data["confidence"],
                )
                db.add(claim)
                claim_count += 1

        chunk_count = len(chunk_data_list)

        company_id = company.id
        call_id = earnings_call.id
        transcript_id = transcript.id

        db.commit()

        # DB 저장 결과로는 id/count 정도만 반환한다.
        return TranscriptIngestResponse(
            company_id=company_id,
            call_id=call_id,
            transcript_id=transcript_id,
            chunk_count=chunk_count,
            claim_count=claim_count,
        )
    except Exception:
        db.rollback()
        raise
