import type { Dataset, DocumentItem, Health, Source, Task, TaskStatus, UploadResult } from "../types";

const SESSION_KEY = "lifeadmin.session";

function newId(): string {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) return crypto.randomUUID();
  return `s-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
}

// Uma sessão por aba. Os arquivos ficam na memória do servidor, ligados a este id.
export function sessionId(): string {
  try {
    const saved = sessionStorage.getItem(SESSION_KEY);
    if (saved) return saved;
    const created = newId();
    sessionStorage.setItem(SESSION_KEY, created);
    return created;
  } catch {
    return (window as unknown as { __lifeadminSession?: string }).__lifeadminSession ??= newId();
  }
}

export class ApiError extends Error {}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(`/api${path}`, {
    ...init,
    headers: { "X-Session-Id": sessionId(), ...(init.headers ?? {}) },
  });
  if (!response.ok) {
    let detail = `Erro ${response.status}`;
    try {
      const body = await response.json();
      if (typeof body.detail === "string") detail = body.detail;
    } catch {
      /* resposta sem JSON */
    }
    throw new ApiError(detail);
  }
  return response.status === 204 ? (undefined as T) : ((await response.json()) as T);
}

const json = (body: unknown): RequestInit => ({
  body: JSON.stringify(body),
  headers: { "Content-Type": "application/json" },
});

export const api = {
  health: () => request<Health>("/health"),
  documents: () => request<DocumentItem[]>("/documents"),
  upload: (files: File[]) => {
    const form = new FormData();
    files.forEach((file) => form.append("files", file));
    return request<UploadResult>("/documents", { method: "POST", body: form });
  },
  remove: (name: string) => request<void>(`/documents/${encodeURIComponent(name)}`, { method: "DELETE" }),
  datasets: () => request<Dataset[]>("/datasets"),
  tasks: () => request<Task[]>("/tasks"),
  setTask: (id: string, status: TaskStatus) => request<Task>(`/tasks/${id}`, { method: "PATCH", ...json({ status }) }),
  ask: (question: string) =>
    request<{ answer: string; sources: Source[]; model_called: boolean }>("/ask", { method: "POST", ...json({ question }) }),
};
