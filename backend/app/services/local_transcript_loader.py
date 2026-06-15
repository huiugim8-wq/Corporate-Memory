"""Local synthetic transcript loader.

FMP Transcript API가 구독 제한으로 막힌 동안, MVP 파이프라인 테스트용
synthetic dummy transcript를 backend/data에서 읽는다.

이 파일은 DB 저장을 하지 않고, 로컬 텍스트 파일을 안전하게 읽는 역할만 한다.
"""

from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def read_local_transcript(transcript_file: str) -> str:
    """backend/data 아래의 local dummy transcript 파일을 읽는다."""
    # path traversal 방지를 위해 backend/data 내부 파일만 허용한다.
    requested_path = (DATA_DIR / transcript_file).resolve()
    data_dir = DATA_DIR.resolve()
    if not requested_path.is_relative_to(data_dir):
        raise ValueError("backend/data 밖의 파일은 읽을 수 없습니다.")

    if not requested_path.is_file():
        raise FileNotFoundError(f"local transcript 파일을 찾을 수 없습니다: {transcript_file}")

    raw_text = requested_path.read_text(encoding="utf-8").strip()
    if not raw_text:
        raise ValueError(f"local transcript 파일이 비어 있습니다: {transcript_file}")

    return raw_text
