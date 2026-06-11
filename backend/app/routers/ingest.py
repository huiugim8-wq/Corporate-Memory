from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas import TranscriptIngestRequest, TranscriptIngestResponse
from app.services.ingest_service import ingest_transcript_payload


# 이 라우터는 /ingest로 시작하는 데이터 저장 API들을 묶는다.
# router는 HTTP 입구이고, 실제 저장 로직은 ingest_service.py가 담당한다.
router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("/transcript", response_model=TranscriptIngestResponse)
def ingest_transcript(
    payload: TranscriptIngestRequest,
    db: Session = Depends(get_db),
) -> TranscriptIngestResponse:
    # FastAPI endpoint는 요청 검증과 DB 세션 주입만 담당한다.
    # FastAPI와 MCP가 같은 저장 service를 재사용하도록 실제 저장은 service에 위임한다.
    return ingest_transcript_payload(payload, db)
