# 이 파일은 TranscriptIngestRequest를 실제 DB 테이블에 저장하는 service를 담당한다.
"""Transcript ingest 저장 service.

이 파일은 FastAPI endpoint와 MCP tool이 함께 재사용할 저장 서비스를 담는다.
router는 HTTP 요청 입구 역할만 하고, 실제 DB 저장 흐름은 이 service가 담당한다.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Chunk, Claim, Company, EarningsCall, Guidance, Transcript
from app.schemas import TranscriptIngestRequest, TranscriptIngestResponse
from app.services.chunker import chunk_transcript
from app.services.claim_extractor import extract_claims
from app.services.guidance_extractor import extract_guidance_candidates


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
        guidance_count = 0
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
                db.flush()
                claim_count += 1

                # guidance는 claims 중 실제 실적과 비교 가능한 미래 전망만 한 번 더 정제한 데이터다.
                # RAG 구현이 아니라, RAG 전에 비교 리포트용 근거를 정규화해 두는 단계다.
                guidance_data_list = extract_guidance_candidates(
                    claim=claim,
                    source_quarter=earnings_call.quarter,
                )
                for guidance_data in guidance_data_list:
                    guidance = Guidance(
                        company_id=company.id,
                        call_id=earnings_call.id,
                        chunk_id=chunk.id,
                        claim_id=claim.id,
                        source_quarter=guidance_data["source_quarter"],
                        target_quarter=guidance_data["target_quarter"],
                        target_period=guidance_data["target_period"],
                        metric=guidance_data["metric"],
                        source_text=guidance_data["source_text"],
                        target_value=guidance_data["target_value"],
                        value_unit=guidance_data["value_unit"],
                        direction=guidance_data["direction"],
                        confidence=guidance_data["confidence"],
                    )
                    db.add(guidance)
                    guidance_count += 1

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
            guidance_count=guidance_count,
        )
    except Exception:
        db.rollback()
        raise
