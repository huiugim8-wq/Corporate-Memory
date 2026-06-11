SECTION_PREPARED_REMARKS = "prepared_remarks"
SECTION_QA = "qa"

KNOWN_SPEAKERS = {
    "Operator",
    "Jensen Huang",
    "Colette Kress",
    "Analyst",
}


def _is_section_marker(line: str) -> str | None:
    normalized = line.lower()

    if normalized == "prepared remarks":
        return SECTION_PREPARED_REMARKS
    if normalized in {"question-and-answer", "q&a", "q&amp;a"}:
        return SECTION_QA

    return None


def _split_speaker_line(line: str) -> tuple[str | None, str]:
    if line in KNOWN_SPEAKERS:
        return line, ""

    if ":" not in line:
        return None, line

    speaker_candidate, first_text = line.split(":", 1)
    speaker_candidate = speaker_candidate.strip()

    if speaker_candidate in KNOWN_SPEAKERS:
        return speaker_candidate, first_text.strip()

    return None, line


def chunk_transcript(raw_text: str) -> list[dict[str, object]]:
    # 이 함수는 raw_text를 DB에 저장하지 않는다.
    # 원문을 section/speaker 기준의 chunk dict 목록으로 잘라서 반환만 한다.
    chunks: list[dict[str, object]] = []

    # section은 transcript의 큰 구간이다. 예: prepared_remarks, qa
    current_section: str | None = None
    # speaker는 현재 발화자다. 아직 발화자를 모르면 None으로 둔다.
    current_speaker: str | None = None
    # buffer는 현재 speaker가 말한 문장들을 임시로 모아두는 곳이다.
    buffer: list[str] = []

    def flush_buffer() -> None:
        nonlocal buffer

        if not buffer:
            return

        # chunk_index는 원문 안에서 chunk가 나온 순서를 나타낸다.
        chunks.append(
            {
                "chunk_index": len(chunks),
                "section": current_section,
                "speaker": current_speaker,
                "chunk_text": " ".join(buffer),
            }
        )
        buffer = []

    for raw_line in raw_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        next_section = _is_section_marker(line)
        if next_section is not None:
            # section이 바뀌면 이전 구간의 buffer를 먼저 chunk로 확정한다.
            flush_buffer()
            current_section = next_section
            continue

        next_speaker, first_text = _split_speaker_line(line)
        if next_speaker is not None:
            if next_speaker != current_speaker:
                # speaker가 바뀌면 이전 speaker의 buffer를 하나의 chunk로 확정한다.
                flush_buffer()
                current_speaker = next_speaker

            if first_text:
                buffer.append(first_text)
            continue

        buffer.append(line)

    # 함수 마지막에 남아 있는 buffer도 마지막 chunk로 확정한다.
    flush_buffer()

    return chunks
