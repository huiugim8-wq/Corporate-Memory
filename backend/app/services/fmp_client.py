"""FMP API 호출 service.

이 파일은 Financial Modeling Prep(FMP)에서 raw 데이터를 가져오는 역할을 맡는다.
MCP017 기준으로 transcript API와 company profile API 호출 함수를 제공한다.

normalize, MCP tool 이후 저장, DB 저장은 다른 단계에서 처리한다.
"""

import os
from typing import Any

import httpx
from dotenv import load_dotenv

FMP_API_KEY_ENV_NAME = "FMP_API_KEY"
FMP_EARNING_CALL_TRANSCRIPT_URL = (
    "https://financialmodelingprep.com/stable/earning-call-transcript"
)
FMP_COMPANY_PROFILE_URL = "https://financialmodelingprep.com/stable/profile"
FMP_REQUEST_TIMEOUT_SECONDS = 20.0


# 내부 helper 함수: .env 또는 환경변수에서 FMP_API_KEY를 읽는다.
# API key가 없으면 RuntimeError를 발생시키며, key 값은 로그/응답으로 노출하지 않는다.
def _get_fmp_api_key() -> str:
    load_dotenv()

    api_key = os.getenv(FMP_API_KEY_ENV_NAME)
    if not api_key:
        raise RuntimeError(
            "FMP_API_KEY가 설정되어 있지 않습니다. backend/.env에 FMP_API_KEY를 추가하세요."
        )

    return api_key


# 내부 helper 함수: ticker 문자열의 공백을 제거하고 대문자로 통일한다.
# 외부에서 직접 호출하기보다 FMP 대표 함수들이 입력값을 정리할 때 사용한다.
def _normalize_ticker(ticker: str) -> str:
    normalized_ticker = ticker.strip().upper()
    if not normalized_ticker:
        raise ValueError("ticker는 비어 있을 수 없습니다.")

    return normalized_ticker


# 내부 helper 함수: Transcript API 호출 전에 ticker/year/quarter 입력값을 검증한다.
# ticker는 대문자로 정리하고, year와 quarter가 호출 가능한 값인지 확인한다.
def _validate_transcript_request(ticker: str, year: int, quarter: int) -> str:
    normalized_ticker = _normalize_ticker(ticker)
    if year <= 0:
        raise ValueError("year는 양수여야 합니다.")
    if quarter not in {1, 2, 3, 4}:
        raise ValueError("quarter는 1, 2, 3, 4 중 하나여야 합니다.")

    return normalized_ticker


# 내부 helper 함수: 실제 HTTP GET 요청을 수행하고 FMP JSON 응답을 반환한다.
# 대표 함수들이 공통으로 쓰며, API key는 query parameter에 넣지만 출력하지 않는다.
def _get_fmp_json(
    url: str,
    params: dict[str, Any],
) -> dict[str, object] | list[dict[str, object]]:
    api_key = _get_fmp_api_key()
    request_params = {**params, "apikey": api_key}

    try:
        response = httpx.get(
            url,
            params=request_params,
            timeout=FMP_REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        data = response.json()
    except httpx.HTTPStatusError as exc:
        raise RuntimeError(
            f"FMP API HTTP 오류가 발생했습니다. status_code={exc.response.status_code}"
        ) from None
    except httpx.RequestError:
        raise RuntimeError("FMP API 네트워크 요청 중 오류가 발생했습니다.") from None
    except ValueError:
        raise RuntimeError("FMP API 응답을 JSON으로 해석할 수 없습니다.") from None

    if data in (None, [], {}):
        raise RuntimeError("FMP API 응답이 비어 있습니다.")
    if not isinstance(data, dict | list):
        raise RuntimeError("FMP API 응답 형식이 예상과 다릅니다.")
    if isinstance(data, list) and not all(isinstance(item, dict) for item in data):
        raise RuntimeError("FMP API list 응답 안에 dict가 아닌 값이 포함되어 있습니다.")

    return data


def fetch_fmp_transcript(
    ticker: str,
    year: int,
    quarter: int,
) -> dict[str, object] | list[dict[str, object]]:
    """FMP stable endpoint에서 earnings call transcript raw response를 가져온다."""
    # 대표 진입 함수: FMP Transcript API에서 어닝콜 원문을 가져온다.
    # 입력으로 ticker/year/quarter를 받고, FMP raw response를 dict 또는 list[dict]로 반환한다.
    # transcript API는 어닝콜 원문 담당이다.
    # 반환값은 아직 우리 ingest payload가 아니며, adapter 단계에서 변환한다.
    # DB 저장도 하지 않는다.
    normalized_ticker = _validate_transcript_request(ticker, year, quarter)

    return _get_fmp_json(
        FMP_EARNING_CALL_TRANSCRIPT_URL,
        {
            "symbol": normalized_ticker,
            "year": year,
            "quarter": quarter,
        },
    )


def fetch_fmp_company_profile(ticker: str) -> dict[str, object]:
    """FMP stable endpoint에서 company profile raw response를 가져온다."""
    # 대표 진입 함수: FMP Company Profile API에서 회사 metadata를 가져온다.
    # 입력으로 ticker를 받고, companyName/industry 같은 회사 정보 raw dict를 반환한다.
    # company profile API는 회사명/업종 보충 담당이다.
    # transcript API에는 companyName/industry가 없을 수 있으므로 별도 profile 조회가 필요하다.
    # DB 저장도 하지 않는다.
    # FMP 응답이 list이면 지금은 첫 번째 profile dict를 사용한다.
    normalized_ticker = _normalize_ticker(ticker)

    data = _get_fmp_json(
        FMP_COMPANY_PROFILE_URL,
        {
            "symbol": normalized_ticker,
        },
    )

    if isinstance(data, dict):
        return data

    if not data:
        raise RuntimeError("FMP company profile 응답이 비어 있습니다.")

    profile = data[0]
    if "symbol" not in profile and "companyName" not in profile:
        raise RuntimeError("FMP company profile 응답에 symbol 또는 companyName이 없습니다.")

    return profile
