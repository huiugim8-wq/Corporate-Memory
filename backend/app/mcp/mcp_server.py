from fastmcp import FastMCP

from app.db import SessionLocal
from app.schemas import TranscriptIngestRequest
from app.services.embedding import embed_guidance_source_texts as run_guidance_embedding
from app.services.fmp_client import fetch_fmp_company_profile
from app.services.guidance_retriever import (
    get_recent_guidance_candidates as retrieve_recent_guidance_candidates,
)
from app.services.ingest_service import ingest_transcript_payload
from app.services.local_transcript_loader import read_local_transcript

mcp = FastMCP("corporate-memory")


@mcp.tool()
def preview_ingest_payload(payload: dict) -> dict:
    """DB 저장 전에 ingest payload 모양만 확인한다."""
    expected_keys = {
        "ticker",
        "company_name",
        "industry",
        "quarter",
        "event_date",
        "source_url",
        "language",
        "raw_text",
    }

    payload_keys = set(payload.keys())

    return {
        "is_valid_shape": expected_keys.issubset(payload_keys),
        "expected_keys": sorted(expected_keys),
        "missing_keys": sorted(expected_keys - payload_keys),
        "extra_keys": sorted(payload_keys - expected_keys),
    }


# MCP tool 함수: 사용자가 MCP를 통해 회사 profile 조회를 요청하는 외부 진입점이다.
# 회사 metadata는 FMP Company Profile API에서 가져온다.
@mcp.tool()
def get_fmp_company_profile(ticker: str) -> dict:
    """FMP에서 회사명/업종 같은 company profile 정보를 가져온다."""
    return fetch_fmp_company_profile(ticker)


# MCP tool 함수: 회사 metadata는 API에서 가져오고 transcript는 local dummy 파일에서 읽는다.
# FMP Transcript API 제한 때문에 임시로 local synthetic transcript를 사용한다.
# 이 transcript는 실제 원문 복제가 아니라 MVP 테스트용 synthetic transcript다.
@mcp.tool()
def build_ingest_payload_from_local_transcript(
    ticker: str,
    year: int,
    quarter: int,
    transcript_file: str = "semiconductor_dummy_transcript.txt",
) -> dict:
    """FMP company profile + local dummy transcript로 ingest payload를 만든다."""
    company_profile = fetch_fmp_company_profile(ticker)
    raw_text = read_local_transcript(transcript_file)

    company_name = company_profile.get("companyName") or company_profile.get("company_name")
    if not company_name:
        raise RuntimeError("FMP company profile에 companyName 필드가 없습니다.")

    industry = company_profile.get("industry")
    profile_symbol = company_profile.get("symbol") or ticker

    return {
        "ticker": str(profile_symbol).strip().upper(),
        "company_name": str(company_name).strip(),
        "industry": str(industry).strip() if industry else None,
        "quarter": f"{year} Q{quarter}",
        "event_date": None,
        "source_url": "local_dummy",
        "language": "en",
        "raw_text": raw_text,
    }


# MCP tool 함수: local dummy transcript payload를 만들고 저장 service에 DB 저장을 위임한다.
# FastAPI router를 직접 호출하지 않고, FastAPI와 MCP가 공유하는 ingest service를 재사용한다.
@mcp.tool()
def ingest_local_transcript(
    ticker: str,
    year: int,
    quarter: int,
    transcript_file: str = "semiconductor_dummy_transcript.txt",
) -> dict:
    """Local dummy transcript를 기존 ingest 저장 파이프라인에 저장한다."""
    payload_dict = build_ingest_payload_from_local_transcript(
        ticker=ticker,
        year=year,
        quarter=quarter,
        transcript_file=transcript_file,
    )
    payload = TranscriptIngestRequest(**payload_dict)

    db = SessionLocal()
    try:
        result = ingest_transcript_payload(payload, db)
    finally:
        db.close()

    return result.model_dump()


# MCP tool 함수: guidance.source_text를 embedding으로 바꿔 guidance_embeddings에 저장한다.
# 전체 chunks를 벡터화하지 않고, guidance 테이블의 source_text만 대상으로 한다.
@mcp.tool()
def embed_guidance_source_texts(limit: int | None = None) -> dict:
    """아직 embedding이 없는 guidance row들을 찾아 embedding을 저장한다."""
    db = SessionLocal()
    try:
        saved_count = run_guidance_embedding(db=db, limit=limit)
    finally:
        db.close()

    return {
        "saved_count": saved_count,
    }


# MCP tool 함수: 최근 어닝콜의 guidance 후보를 DB에서 조회하는 외부 진입점이다.
# 이 tool은 GPT 리포트를 만들지 않고, 비교 후보 목록만 반환한다.
@mcp.tool()
def get_recent_guidance_candidates(
    ticker: str,
    call_count: int = 4,
    metric: str = "revenue",
) -> dict:
    """ticker 기준 최근 earnings call guidance 후보를 조회한다."""
    db = SessionLocal()
    try:
        return retrieve_recent_guidance_candidates(
            db=db,
            ticker=ticker,
            call_count=call_count,
            metric=metric,
        )
    finally:
        db.close()


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="127.0.0.1",
        port=9000,
    )
