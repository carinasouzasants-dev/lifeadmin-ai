def chunk_text(
    text: str,
    size: int = 900,
    overlap: int = 150,
) -> list[str]:
    # A sobreposição guarda a frase que foi cortada no meio do trecho seguinte.
    if size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= size:
        raise ValueError("Chunk overlap must be smaller than the chunk size.")

    normalized = text.strip()

    if not normalized:
        return []

    if len(normalized) <= size:
        return [normalized]

    chunks: list[str] = []
    start = 0

    while start < len(normalized):
        end = min(start + size, len(normalized))
        piece = normalized[start:end].strip()

        if piece:
            chunks.append(piece)

        if end == len(normalized):
            break

        start = end - overlap

    return chunks
