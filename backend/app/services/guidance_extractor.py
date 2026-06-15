# 이 파일은 claim 중 실제 실적과 비교 가능한 guidance 후보를 추출하는 역할을 한다.
"""Guidance 후보 추출 service.

이 단계는 RAG 구현이 아니라 RAG 이전 정규화 단계다.
claim 중 미래 실적/전망으로 실제 결과와 비교할 수 있는 문장만 guidance 후보로 좁힌다.
"""

import re
from typing import Any

from app.models import Claim

GUIDANCE_KEYWORDS = {
    "expect",
    "expected",
    "guidance",
    "outlook",
    "next quarter",
    "next year",
    "full year",
    "revenue",
    "growth",
    "margin",
    "demand",
}


def _normalize_text(value: str | None) -> str:
    return (value or "").strip()


def _find_target_period(text: str) -> str | None:
    """claim 문장에서 기간 표현을 찾는다."""
    lowered = text.lower()
    for period in ("next quarter", "next year", "full year"):
        if period in lowered:
            return period
    return None


def _infer_next_quarter(source_quarter: str) -> str | None:
    """'2025 Q1' 같은 source_quarter에서 다음 분기를 계산한다."""
    match = re.fullmatch(r"\s*(\d{4})\s+Q([1-4])\s*", source_quarter)
    if match is None:
        return None

    year = int(match.group(1))
    quarter = int(match.group(2))
    if quarter == 4:
        return f"{year + 1} Q1"
    return f"{year} Q{quarter + 1}"


def _infer_target_quarter(source_quarter: str, target_period: str | None) -> str | None:
    """target_period가 명확할 때만 target_quarter를 추론한다."""
    if target_period == "next quarter":
        return _infer_next_quarter(source_quarter)
    return None


def _is_guidance_candidate(claim: Claim, claim_text: str) -> bool:
    """claim이 guidance 후보인지 규칙 기반으로 판단한다."""
    claim_type = _normalize_text(claim.claim_type).lower()
    lowered_text = claim_text.lower()

    if claim_type == "guidance":
        return True

    return any(keyword in lowered_text for keyword in GUIDANCE_KEYWORDS)


def _normalize_metric(claim: Claim, claim_text: str) -> str | None:
    """초기 프로토타입에서는 revenue를 가장 우선 metric으로 둔다."""
    lowered_text = claim_text.lower()
    claim_metric = _normalize_text(claim.metric).lower()

    if claim_metric == "revenue" or "revenue" in lowered_text:
        return "revenue"
    if claim_metric:
        return claim_metric
    return None


def extract_guidance_candidates(
    claim: Claim,
    source_quarter: str,
) -> list[dict[str, Any]]:
    """Claim ORM 객체에서 guidance 후보 dict 목록을 만든다.

    지금은 한 claim에서 최대 하나의 guidance 후보만 만든다.
    target_quarter는 next quarter처럼 명확한 경우에만 추론하고,
    full year/next year처럼 애매한 표현은 target_period에 남긴다.
    """
    claim_text = _normalize_text(claim.claim_text)
    if not claim_text:
        return []

    if not _is_guidance_candidate(claim, claim_text):
        return []

    target_period = _find_target_period(claim_text) or claim.period_target
    target_quarter = _infer_target_quarter(source_quarter, target_period)
    metric = _normalize_metric(claim, claim_text)

    return [
        {
            "source_quarter": source_quarter,
            "target_quarter": target_quarter,
            "target_period": target_period,
            "metric": metric,
            "source_text": claim_text,
            "target_value": None,
            "value_unit": None,
            "direction": claim.direction or "unknown",
            "confidence": claim.confidence,
        }
    ]
