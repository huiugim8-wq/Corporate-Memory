import re

CLAIM_KEYWORDS = {
    "expect",
    "expected",
    "guidance",
    "outlook",
    "demand",
    "revenue",
    "growth",
    "margin",
    "supply",
    "risk",
    "continue",
    "increase",
    "decrease",
    "strong",
    "weak",
}

GUIDANCE_KEYWORDS = {
    "expect",
    "expected",
    "guidance",
    "outlook",
}


def _split_sentences(chunk_text: str) -> list[str]:
    sentence_candidates = re.split(r"(?<=[.!?])\s+|\n+", chunk_text)
    return [sentence.strip() for sentence in sentence_candidates if sentence.strip()]


def _infer_topic(sentence_lower: str) -> str | None:
    if "demand" in sentence_lower:
        return "Demand"
    if "supply" in sentence_lower:
        return "Supply"
    if "revenue" in sentence_lower:
        return "Revenue"
    if "margin" in sentence_lower:
        return "Margin"
    if "risk" in sentence_lower:
        return "Risk"

    return None


def _infer_claim_type(sentence_lower: str) -> str | None:
    if "risk" in sentence_lower:
        return "risk"
    if any(keyword in sentence_lower for keyword in GUIDANCE_KEYWORDS):
        return "guidance"

    return None


def _infer_metric(sentence_lower: str) -> str | None:
    if "revenue" in sentence_lower:
        return "revenue"
    if "margin" in sentence_lower:
        return "margin"

    return None


def _infer_direction(sentence_lower: str) -> str | None:
    if "decrease" in sentence_lower or "weak" in sentence_lower:
        return "decrease"
    if (
        "increase" in sentence_lower
        or "growth" in sentence_lower
        or "strong" in sentence_lower
        or "continue growing" in sentence_lower
        or "continue to grow" in sentence_lower
    ):
        return "increase"

    return None


def _infer_period_target(sentence_lower: str) -> str | None:
    if "next quarter" in sentence_lower:
        return "next quarter"

    return None


def extract_claims(chunk_text: str) -> list[dict[str, object]]:
    # 확인필요함: 현재 claim 추출은 OpenAI 없이 키워드 기반 임시 규칙이다.
    # 문장에 CLAIM_KEYWORDS 중 하나라도 들어가면 claim 후보로 본다.
    claims: list[dict[str, object]] = []

    for sentence in _split_sentences(chunk_text):
        sentence_lower = sentence.lower()
        if not any(keyword in sentence_lower for keyword in CLAIM_KEYWORDS):
            continue

        # 확인필요함: claim_type/topic/direction 추론 규칙은 MVP용 임시 기준이다.
        claims.append(
            {
                "topic": _infer_topic(sentence_lower),
                "claim_type": _infer_claim_type(sentence_lower),
                "claim_text": sentence,
                "period_target": _infer_period_target(sentence_lower),
                "metric": _infer_metric(sentence_lower),
                "direction": _infer_direction(sentence_lower),
                "confidence": 0.7,
            }
        )

    return claims
