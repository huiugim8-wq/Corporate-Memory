# 이 파일은 ticker 기준 최근 어닝콜에서 비교 후보 guidance를 조회한다.

"""Guidance retrieval service.

RAG-COMPARE-006 범위에서는 GPT 리포트를 만들지 않는다.
이 파일은 DB에 저장된 guidance 중 최근 어닝콜과 연결된 비교 후보만 가져온다.
"""

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models import Company, EarningsCall, Guidance


def _normalize_ticker(ticker: str) -> str:
    """사용자가 입력한 ticker를 DB 조회용 대문자 값으로 정리한다."""
    normalized_ticker = ticker.strip().upper()
    if not normalized_ticker:
        raise ValueError("ticker는 비어 있을 수 없습니다.")

    return normalized_ticker


def _normalize_metric(metric: str) -> str:
    """guidance 검색에 사용할 metric 이름을 소문자로 정리한다."""
    normalized_metric = metric.strip().lower()
    if not normalized_metric:
        raise ValueError("metric은 비어 있을 수 없습니다.")

    return normalized_metric


def get_recent_guidance_candidates(
    db: Session,
    ticker: str,
    call_count: int = 4,
    metric: str = "revenue",
) -> dict[str, object]:
    """ticker 기준 최근 earnings call의 guidance 후보 목록을 반환한다."""
    # 이 함수는 GPT 리포트를 만들지 않고, 비교 후보가 될 guidance row만 조회한다.
    # Alpha Vantage actual result와의 매칭도 다음 단계에서 처리한다.
    if call_count <= 0:
        raise ValueError("call_count는 1 이상이어야 합니다.")

    normalized_ticker = _normalize_ticker(ticker)
    normalized_metric = _normalize_metric(metric)

    # 1단계: ticker로 company를 찾는다.
    company = db.scalar(
        select(Company).where(Company.ticker == normalized_ticker),
    )
    if company is None:
        return {
            "ticker": normalized_ticker,
            "call_count": call_count,
            "company_found": False,
            "recent_call_count": 0,
            "guidance_count": 0,
            "guidance": [],
        }

    # 2단계: 해당 회사의 최근 earnings_call만 가져온다.
    # event_date가 있으면 event_date desc를 우선하고, created_at/id로 보조 정렬한다.
    recent_calls = list(
        db.scalars(
            select(EarningsCall)
            .where(EarningsCall.company_id == company.id)
            .order_by(
                EarningsCall.event_date.desc().nullslast(),
                EarningsCall.created_at.desc(),
                EarningsCall.id.desc(),
            )
            .limit(call_count),
        ),
    )
    recent_call_ids = [call.id for call in recent_calls]
    if not recent_call_ids:
        return {
            "ticker": normalized_ticker,
            "call_count": call_count,
            "company_found": True,
            "recent_call_count": 0,
            "guidance_count": 0,
            "guidance": [],
        }

    # 3단계: guidance.call_id로 최근 call과 연결된 guidance만 조회한다.
    # 4단계: 초기에는 revenue 같은 metric 중심으로 필터링한다.
    # metric 컬럼이 비어 있어도 source_text에 metric 단어가 있으면 보조 후보로 허용한다.
    guidance_rows = list(
        db.scalars(
            select(Guidance)
            .where(Guidance.call_id.in_(recent_call_ids))
            .where(
                or_(
                    Guidance.metric == normalized_metric,
                    Guidance.source_text.ilike(f"%{normalized_metric}%"),
                ),
            )
            .order_by(Guidance.id.asc()),
        ),
    )

    call_order = {call.id: index for index, call in enumerate(recent_calls)}
    guidance_rows.sort(
        key=lambda guidance: (
            call_order.get(guidance.call_id, len(call_order)),
            guidance.id,
        ),
    )

    guidance_results: list[dict[str, object]] = [
        {
            "guidance_id": guidance.id,
            "source_quarter": guidance.source_quarter,
            "target_quarter": guidance.target_quarter,
            "target_period": guidance.target_period,
            "metric": guidance.metric,
            "source_text": guidance.source_text,
            "direction": guidance.direction,
            "confidence": guidance.confidence,
        }
        for guidance in guidance_rows
    ]

    return {
        "ticker": normalized_ticker,
        "call_count": call_count,
        "company_found": True,
        "recent_call_count": len(recent_calls),
        "guidance_count": len(guidance_results),
        "guidance": guidance_results,
    }
