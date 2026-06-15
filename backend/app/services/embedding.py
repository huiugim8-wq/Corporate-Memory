# 이 파일은 guidance.source_text만 embedding으로 만들어 guidance_embeddings에 저장하는 전체 흐름을 담당한다.
"""Guidance source_text embedding 저장 service.

이 파일은 전체 chunks를 벡터화하지 않는다.
오직 guidance 테이블의 source_text만 OpenAI embedding vector로 바꿔
guidance_embeddings 테이블에 저장한다.

데이터 연결:
guidance.id -> guidance_embeddings.guidance_id
guidance.source_text -> guidance_embeddings.embedding

이번 단계는 LangChain/LangGraph 리포트 생성이 아니다.
API key는 로그나 응답으로 출력하지 않는다.
"""

import json
import os
from typing import Any

import httpx
from dotenv import load_dotenv
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Guidance, GuidanceEmbedding

OPENAI_API_KEY_ENV_NAME = "OPENAI_API_KEY"
OPENAI_EMBEDDING_MODEL_ENV_NAME = "OPENAI_EMBEDDING_MODEL"
DEFAULT_EMBEDDING_MODEL = "text-embedding-3-small"
OPENAI_EMBEDDING_URL = "https://api.openai.com/v1/embeddings"
OPENAI_REQUEST_TIMEOUT_SECONDS = 30.0


def _get_openai_settings() -> tuple[str, str]:
    """OpenAI API key와 embedding model 이름을 환경변수에서 읽는다.

    API key는 절대 로그나 응답으로 출력하지 않는다.
    """
    load_dotenv()
    api_key = os.getenv(OPENAI_API_KEY_ENV_NAME)
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY가 설정되어 있지 않습니다.")

    embedding_model = os.getenv(
        OPENAI_EMBEDDING_MODEL_ENV_NAME,
        DEFAULT_EMBEDDING_MODEL,
    )
    return api_key, embedding_model


def create_openai_embedding(text: str) -> list[float]:
    """guidance.source_text 하나를 OpenAI embedding vector로 바꾼다."""
    source_text = text.strip()
    if not source_text:
        raise ValueError("embedding을 만들 guidance.source_text는 비어 있을 수 없습니다.")

    api_key, embedding_model = _get_openai_settings()
    response = httpx.post(
        OPENAI_EMBEDDING_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": embedding_model,
            "input": source_text,
        },
        timeout=OPENAI_REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    data: dict[str, Any] = response.json()

    try:
        embedding = data["data"][0]["embedding"]
    except (KeyError, IndexError, TypeError) as exc:
        raise RuntimeError("OpenAI embedding 응답 형식이 예상과 다릅니다.") from exc

    if not isinstance(embedding, list) or not all(
        isinstance(value, int | float) for value in embedding
    ):
        raise RuntimeError("OpenAI embedding 값이 list[float] 형식이 아닙니다.")

    return [float(value) for value in embedding]


def _serialize_embedding(embedding: list[float]) -> str:
    """list[float] embedding을 DB에 저장 가능한 JSON 문자열로 바꾼다."""
    return json.dumps(embedding)


def _get_embedding_model_name() -> str:
    """저장할 embedding_model 이름을 가져온다."""
    load_dotenv()
    return os.getenv(OPENAI_EMBEDDING_MODEL_ENV_NAME, DEFAULT_EMBEDDING_MODEL)


def embed_guidance_source_texts(db: Session, limit: int | None = None) -> int:
    """아직 embedding이 없는 guidance row들을 찾아 guidance_embeddings에 저장한다."""
    try:
        # 1단계: guidance_embeddings에 이미 저장된 guidance_id를 찾는다.
        existing_guidance_ids = select(GuidanceEmbedding.guidance_id)

        # 2단계: 아직 embedding이 없는 guidance row를 조회한다.
        query = (
            select(Guidance)
            .where(Guidance.id.not_in(existing_guidance_ids))
            .order_by(Guidance.id)
        )
        if limit is not None:
            query = query.limit(limit)

        saved_count = 0
        embedding_model = _get_embedding_model_name()
        for guidance in db.scalars(query):
            # 3단계: guidance.source_text를 OpenAI embedding 모델에 보낸다.
            embedding = create_openai_embedding(guidance.source_text)

            # 4단계: 받은 vector를 GuidanceEmbedding 객체로 만든다.
            guidance_embedding = GuidanceEmbedding(
                guidance_id=guidance.id,
                embedding=_serialize_embedding(embedding),
                embedding_model=embedding_model,
            )

            # 5단계: db.add()로 저장 대기 상태에 넣는다.
            db.add(guidance_embedding)
            saved_count += 1

        # 6단계: db.commit()으로 guidance_embeddings 테이블에 반영한다.
        db.commit()
        return saved_count
    except Exception:
        db.rollback()
        raise

