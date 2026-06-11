from fastmcp import FastMCP

from app.db import SessionLocal
from app.services.fmp_client import fetch_fmp_transcript, fetch_fmp_company_profile
from app.services.fmp_adapter import normalize_fmp_transcript
from app.schemas import TranscriptIngestRequest
from app.services.ingest_service import ingest_transcript_payload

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


# MCP tool 함수: 사용자가 MCP를 통해 호출할 수 있는 외부 도구 진입점이다.
# service 함수인 fetch_fmp_transcript()가 실제 FMP 호출을 담당하고,
# 이 tool은 그 대표 함수를 MCP 밖으로 노출하는 역할만 한다.
@mcp.tool()
def get_fmp_transcript(
    ticker: str,
    year: int,
    quarter: int,
) -> dict[str, object] | list[dict[str, object]]:
    """FMP에서 어닝콜 transcript raw response를 가져온다."""
    return fetch_fmp_transcript(ticker, year, quarter)


# MCP tool 함수: 사용자가 MCP를 통해 회사 profile 조회를 요청하는 외부 진입점이다.
# 실제 회사명/업종 조회 로직은 service 함수인 fetch_fmp_company_profile()이 담당한다.
@mcp.tool()
def get_fmp_company_profile(ticker: str) -> dict:
    """FMP에서 회사명/업종 같은 company profile 정보를 가져온다."""
    return fetch_fmp_company_profile(ticker)


# MCP tool 함수: transcript raw와 company profile을 합쳐 ingest payload를 만드는 외부 진입점이다.
# 실제 변환 규칙은 service/adapter 함수인 normalize_fmp_transcript()가 담당한다.
# 이 tool은 아직 DB 저장이나 /ingest/transcript 호출을 하지 않는다.
@mcp.tool()
def build_ingest_payload_from_fmp(ticker: str, year: int, quarter: int) -> dict:
    """FMP transcript + company profile을 합쳐 우리 ingest payload로 변환한다."""
    # FMP Transcript API는 어닝콜 원문을 가져온다.
    transcript_raw = fetch_fmp_transcript(ticker, year, quarter)
    # FMP Company Profile API는 transcript 응답에 없는 회사명/업종을 보충한다.
    company_profile = fetch_fmp_company_profile(ticker)
    company_name = company_profile.get("companyName") or company_profile.get("company_name")
    if not company_name:
        raise RuntimeError("FMP company profile에 companyName 필드가 없습니다.")

    # normalize 단계는 FMP raw data를 우리 /ingest/transcript payload 형식으로 바꾼다.
    return normalize_fmp_transcript(
        raw_data=transcript_raw,
        company_name=str(company_name),
        industry=company_profile.get("industry"),
    )


# MCP tool 함수: FMP에서 payload를 만들고 저장 service에 DB 저장을 위임한다.
# MCP tool은 FastAPI router를 직접 호출하지 않고, FastAPI와 같은 ingest_service를 공유한다.
# DB 저장 결과로는 company/call/transcript id와 chunk/claim count만 반환한다.
@mcp.tool()
def ingest_fmp_transcript(ticker: str, year: int, quarter: int) -> dict:
    """FMP transcript를 가져와 기존 ingest 저장 파이프라인에 저장한다."""
    # MCP tool 함수는 사용자가 호출하는 외부 도구 진입점이다.
    # FastAPI router 함수는 HTTP 입구이므로 직접 호출하지 않는다.
    # 대신 FastAPI와 MCP가 공유하는 ingest_transcript_payload() service를 사용한다.
    payload_dict = build_ingest_payload_from_fmp(ticker, year, quarter)
    # TranscriptIngestRequest는 payload가 우리 API 계약에 맞는지 검증한다.
    payload = TranscriptIngestRequest(**payload_dict)

    # SessionLocal()은 MCP tool 안에서 직접 DB session을 여는 역할이다.
    db = SessionLocal()
    try:
        # ingest_transcript_payload()는 FastAPI와 MCP가 공유하는 실제 DB 저장 service다.
        result = ingest_transcript_payload(payload, db)
    finally:
        # MCP tool 호출이 끝나면 DB 연결 자원을 돌려주기 위해 session을 닫는다.
        db.close()

    # DB 저장 결과로는 id/count 정도만 반환한다.
    return result.model_dump()


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host="127.0.0.1",
        port=9000,
    )
