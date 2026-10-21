from dataclasses import dataclass

PROPOSED = "proposed"
CONFIRMED = "confirmed"
DISMISSED = "dismissed"
TASK_STATUSES = frozenset({PROPOSED, CONFIRMED, DISMISSED})


@dataclass(frozen=True)
class Task:
    """A deadline found in a source. It stays inferred until the user confirms it."""

    id: str
    title: str
    due_date: str
    source_name: str
    evidence: str
    status: str = PROPOSED

    def as_record(self) -> dict[str, str]:
        return {
            "id": self.id,
            "title": self.title,
            "due_date": self.due_date,
            "source_name": self.source_name,
            "evidence": self.evidence,
            "status": self.status,
            "origin": "inferred",
        }
