from dataclasses import dataclass


@dataclass(frozen=True)
class Evidence:
    """One piece of material the model is allowed to use."""

    source_name: str
    content: str


def build_investigation_prompt(
    user_question: str,
    evidence: list[Evidence],
) -> str:
    """Build the evidence-first prompt sent to Gemini."""

    document_context = _render_sources(evidence)

    return f"""
You are LifeAdmin AI, an intelligent personal
information investigation assistant.

Your job is to answer the user's question using
the provided sources.

IMPORTANT RULES:

1. Use the provided sources as the primary evidence.
2. Do not invent facts that are not present in the sources.
3. If the answer is explicitly present, answer it clearly.
4. If the information is not available, say that it
   cannot be determined from the provided sources.
5. Mention the relevant source when useful.
6. Keep the answer concise but informative.
7. Answer in the same language used by the user.
8. A block that says it was calculated by the application
   is a full-dataset profile computed in Python. Prefer those
   figures for totals, averages and rankings. A table excerpt
   may be partial: do not invent rows that were not shown.
9. If a source says its text could not be extracted, do not
   guess what that file contains.
10. Format the answer in Markdown. Use **short labels** in bold
    and a "- " list when there are several points. Do not leave
    raw asterisks around a whole sentence.
11. Mention each source once. Do not repeat the file name on
    every line.
12. Summarize. Do not paste large parts of a table or walk
    through every row.

USER QUESTION:

{user_question}

AVAILABLE SOURCES:

{document_context}
""".strip()


def _render_sources(evidence: list[Evidence]) -> str:
    if not evidence:
        return "No source excerpts were retrieved."

    blocks = []

    for item in evidence:
        blocks.append(
            f"SOURCE: {item.source_name}\n\n"
            f"CONTENT:\n\n"
            f"{item.content.strip()}"
        )

    return "\n\n".join(blocks)
