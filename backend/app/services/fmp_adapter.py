"""FMP raw response를 내부 ingest payload로 바꾸는 adapter.

이 파일은 FMP API를 호출하지 않는다. FMP 호출은 fmp_client.py가 담당하고,
이 adapter는 이미 받은 FMP raw response를 우리 `/ingest/transcript` 요청 양식으로
바꾸는 역할만 한다.

FMP transcript 응답은 원문 담당이고, company profile 응답은 회사명/업종 담당이다.
따라서 `/ingest/transcript` payload를 만들 때는 두 API 결과를 함께 사용한다.

DB 저장도 하지 않는다. 저장은 기존 ingest 파이프라인에서 처리한다.
"""

INGEST_SOURCE_NAME = "fmp"
DEFAULT_TRANSCRIPT_LANGUAGE = "en"


# 내부 helper 함수: FMP raw_data가 list이면 사용할 transcript 항목 하나를 고른다.
# 지금은 첫 번째 항목을 사용하며, 후보 선택 기준은 나중에 개선 가능하다.
def _pick_first_transcript_item(
    raw_data: dict[str, object] | list[dict[str, object]],
) -> dict[str, object]:
    if isinstance(raw_data, dict):
        return raw_data

    if not raw_data:
        raise ValueError("FMP transcript raw_data list가 비어 있습니다.")

    # raw_data가 list이면 지금은 첫 번째 후보를 사용한다.
    # 후보 선택 기준은 나중에 날짜/분기/길이 등을 보고 개선 가능하다.
    first_item = raw_data[0]
    if not isinstance(first_item, dict):
        raise ValueError("FMP transcript list의 첫 번째 항목이 dict가 아닙니다.")

    return first_item


# 내부 helper 함수: FMP raw response에서 필수 문자열 필드를 안전하게 꺼낸다.
# 필드가 없거나 빈 값이면 adapter 단계에서 바로 알 수 있도록 ValueError를 발생시킨다.
def _require_text_field(item: dict[str, object], field_name: str) -> str:
    value = item.get(field_name)
    if value is None:
        raise ValueError(f"FMP raw response에 필수 필드가 없습니다: {field_name}")

    text_value = str(value).strip()
    if not text_value:
        raise ValueError(f"FMP raw response 필수 필드가 비어 있습니다: {field_name}")

    return text_value


# 내부 helper 함수: FMP transcript 원문 필드를 꺼낸다.
# FMP 응답이 content 또는 transcript 중 어떤 이름을 쓰더라도 raw_text로 사용할 수 있게 한다.
def _get_raw_text(item: dict[str, object]) -> str:
    content = item.get("content")
    transcript = item.get("transcript")

    if content is not None and str(content).strip():
        return str(content).strip()
    if transcript is not None and str(transcript).strip():
        return str(transcript).strip()

    raise ValueError("FMP raw response에 content 또는 transcript 필드가 필요합니다.")


def normalize_fmp_transcript(
    raw_data: dict[str, object] | list[dict[str, object]],
    company_name: str,
    industry: str | None = None,
) -> dict[str, object]:
    """FMP raw response를 TranscriptIngestRequest 호환 dict로 변환한다."""
    # 대표 진입 함수: FMP transcript raw와 company profile 정보를 ingest payload로 바꾼다.
    # FMP API를 직접 호출하지 않고, DB 저장도 하지 않는다.
    # 반환 dict는 TranscriptIngestRequest에 넣을 수 있는 형태다.
    normalized_company_name = company_name.strip()
    if not normalized_company_name:
        raise ValueError("company_name은 비어 있을 수 없습니다.")

    item = _pick_first_transcript_item(raw_data)

    ticker = _require_text_field(item, "symbol").upper()
    year = _require_text_field(item, "year")
    quarter = _require_text_field(item, "quarter")
    event_date = _require_text_field(item, "date")
    raw_text = _get_raw_text(item)

    return {
        "ticker": ticker,
        "company_name": normalized_company_name,
        "industry": industry.strip() if industry else None,
        "quarter": f"{year} Q{quarter}",
        "event_date": event_date,
        "source_url": INGEST_SOURCE_NAME,
        "language": DEFAULT_TRANSCRIPT_LANGUAGE,
        "raw_text": raw_text,
    }
