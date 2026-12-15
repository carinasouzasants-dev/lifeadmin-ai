"""Sessões em memória.

Cada aba do navegador gera um id de sessão e manda no cabeçalho X-Session-Id.
Os arquivos vivem só na memória do servidor, como antes viviam na sessão do
Streamlit: nada vai para disco nem para banco de dados.
"""

from __future__ import annotations

import re
import threading
import time
from collections import OrderedDict
from dataclasses import dataclass, field

from src.tasks.service import propose_tasks, sync_tasks

SESSION_ID_PATTERN = re.compile(r"^[A-Za-z0-9-]{8,64}$")
MAX_SESSIONS = 200
SESSION_TTL_SECONDS = 6 * 60 * 60
MAX_DOCUMENTS_PER_SESSION = 20


@dataclass
class Session:
    documents: list[dict] = field(default_factory=list)
    tasks: list[dict] = field(default_factory=list)
    last_seen: float = field(default_factory=time.monotonic)

    def add_document(self, document: dict) -> None:
        # Mesmo nome substitui o arquivo antigo. Prazo que só existia na versão
        # antiga sai; o que continua no arquivo mantém a decisão da pessoa.
        still_there = {task["id"] for task in propose_tasks([document])}
        self.tasks = [
            t for t in self.tasks if t["source_name"] != document["name"] or t["id"] in still_there
        ]
        self.documents = [d for d in self.documents if d["name"] != document["name"]]
        self.documents.append(document)
        self.sync()

    def remove_document(self, name: str) -> bool:
        before = len(self.documents)
        self.documents = [d for d in self.documents if d["name"] != name]
        self.tasks = [t for t in self.tasks if t["source_name"] != name]
        return len(self.documents) != before

    def sync(self) -> None:
        # Arquivo novo pode gerar sugestão. Decisão antiga fica como está.
        self.tasks = sync_tasks(self.documents, self.tasks)


class SessionStore:
    def __init__(self, max_sessions: int = MAX_SESSIONS, ttl: float = SESSION_TTL_SECONDS):
        self._sessions: OrderedDict[str, Session] = OrderedDict()
        self._lock = threading.Lock()
        self._max = max_sessions
        self._ttl = ttl

    def get(self, session_id: str) -> Session:
        if not SESSION_ID_PATTERN.match(session_id or ""):
            raise ValueError("Id de sessão inválido.")

        now = time.monotonic()
        with self._lock:
            self._expire(now)
            session = self._sessions.pop(session_id, None) or Session()
            session.last_seen = now
            self._sessions[session_id] = session
            while len(self._sessions) > self._max:
                self._sessions.popitem(last=False)
            return session

    def _expire(self, now: float) -> None:
        stale = [key for key, s in self._sessions.items() if now - s.last_seen > self._ttl]
        for key in stale:
            del self._sessions[key]

    def __len__(self) -> int:
        return len(self._sessions)
