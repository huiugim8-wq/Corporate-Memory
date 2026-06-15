# 이 파일은 Alpha Vantage Income Statement API에서 실제 실적 데이터를 가져온다.

"""Alpha Vantage Income Statement API client.

RAG-COMPARE-005 범위에서는 guidance와 비교할 actual result 원천 데이터만 가져온다.
DB 저장, guidance 비교, 리포트 생성은 이후 단계에서 진행한다.
"""

import os
from typing import Any

import httpx
from dotenv import load_dotenv

ALPHA_VANTAGE_API_KEY_ENV_NAME = "ALPHA_VANTAGE_API_KEY"
ALPHA_VANTAGE_BASE_URL = "https://www.alphavantage.co/query"
ALPHA_VANTAGE_REQUEST_TIMEOUT_SECONDS = 20.0


def _get_alpha_vantage_api_key() -> str:
    """환경변수에서 Alpha Vantage API key를 읽는다. key는 출력하지 않는다."""
    load_dotenv()

    api_key = os.getenv(ALPHA_VANTAGE_API_KEY_ENV_NAME)
    if not api_key:
        raise RuntimeError(
            "ALPHA_VANTAGE_API_KEY가 설정되어 있지 않습니다. "
            "backend/.env에 ALPHA_VANTAGE_API_KEY를 추가하세요."
        )

    return api_key


def _normalize_ticker(ticker: str) -> str:
    """사용자가 입력한 ticker를 API 호출용 대문자 symbol로 정리한다."""
    normalized_ticker = ticker.strip().upper()
    if not normalized_ticker:
        raise ValueError("ticker는 비어 있을 수 없습니다.")

    return normalized_ticker


def _ensure_income_statement_shape(data: dict[str, object]) -> None:
    """Income Statement 응답에서 MVP에 필요한 기본 구조가 있는지 확인한다."""
    if "Error Message" in data:
        raise RuntimeError("Alpha Vantage API가 ticker 또는 요청 오류를 반환했습니다.")
    if "Note" in data:
        raise RuntimeError("Alpha Vantage API 호출 제한 메시지를 받았습니다.")
    if "Information" in data:
        raise RuntimeError("Alpha Vantage API 안내 메시지를 받았습니다.")

    quarterly_reports = data.get("quarterlyReports")
    if not isinstance(quarterly_reports, list) or not quarterly_reports:
        raise RuntimeError("Alpha Vantage 응답에 quarterlyReports가 없습니다.")

    first_report = quarterly_reports[0]
    if not isinstance(first_report, dict):
        raise RuntimeError("Alpha Vantage quarterlyReports 항목 형식이 예상과 다릅니다.")

    # RAG-COMPARE 초기 프로토타입은 revenue actual result로 totalRevenue를 사용한다.
    if "fiscalDateEnding" not in first_report or "totalRevenue" not in first_report:
        raise RuntimeError(
            "Alpha Vantage quarterlyReports에 fiscalDateEnding 또는 totalRevenue가 없습니다."
        )


def fetch_income_statement(ticker: str) -> dict[str, object]:
    """대표 진입 함수: ticker 기준 Income Statement raw JSON을 가져온다."""
    # Alpha Vantage INCOME_STATEMENT는 실제 발표된 재무제표 숫자를 가져오는 API다.
    # 여기서는 guidance와 비교할 actual result 후보만 가져오고, DB 저장은 하지 않는다.
    # API key는 요청에만 사용하고 로그/반환값으로 노출하지 않는다.
    normalized_ticker = _normalize_ticker(ticker)
    api_key = _get_alpha_vantage_api_key()

    params: dict[str, Any] = {
        "function": "INCOME_STATEMENT",
        "symbol": normalized_ticker,
        "apikey": api_key,
    }

    try:
        response = httpx.get(
            ALPHA_VANTAGE_BASE_URL,
            params=params,
            timeout=ALPHA_VANTAGE_REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        data = response.json()
    except httpx.HTTPStatusError as exc:
        raise RuntimeError(
            "Alpha Vantage API HTTP 오류가 발생했습니다. "
            f"status_code={exc.response.status_code}"
        ) from None
    except httpx.RequestError:
        raise RuntimeError(
            "Alpha Vantage API 네트워크 요청 중 오류가 발생했습니다."
        ) from None
    except ValueError:
        raise RuntimeError(
            "Alpha Vantage API 응답을 JSON으로 해석할 수 없습니다."
        ) from None

    if not isinstance(data, dict) or not data:
        raise RuntimeError("Alpha Vantage API 응답 형식이 예상과 다릅니다.")

    _ensure_income_statement_shape(data)
    return data
