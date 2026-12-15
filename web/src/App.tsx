import { X } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { ChatView } from "./components/ChatView";
import { DataView } from "./components/DataView";
import { DocumentsView } from "./components/DocumentsView";
import { Sidebar, type View } from "./components/Sidebar";
import { SourcePanel } from "./components/SourcePanel";
import { TasksView } from "./components/TasksView";
import { api } from "./lib/api";
import type { Dataset, DocumentItem, Message, Source, Task, TaskStatus } from "./types";

let counter = 0;
const nextId = () => `m${++counter}`;

export default function App() {
  const [view, setView] = useState<View>("chat");
  const [documents, setDocuments] = useState<DocumentItem[]>([]);
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [messages, setMessages] = useState<Message[]>([]);
  const [modelConfigured, setModelConfigured] = useState<boolean | null>(null);
  const [uploading, setUploading] = useState(false);
  const [thinking, setThinking] = useState(false);
  const [notice, setNotice] = useState<string | null>(null);
  const [panel, setPanel] = useState<{ source: Source; question: string } | null>(null);

  const refresh = useCallback(async () => {
    const [docs, data, list] = await Promise.all([api.documents(), api.datasets(), api.tasks()]);
    setDocuments(docs);
    setDatasets(data);
    setTasks(list);
  }, []);

  useEffect(() => {
    api
      .health()
      .then((h) => setModelConfigured(h.model_configured))
      .catch(() => setNotice("Não consegui falar com a API. Confira se ela está rodando na porta 8000."));
    refresh().catch(() => undefined);
  }, [refresh]);

  const upload = async (files: File[]) => {
    setUploading(true);
    setNotice(null);
    try {
      const result = await api.upload(files);
      if (result.errors.length) setNotice(result.errors.map((e) => `${e.name}: ${e.message}`).join(" "));
      await refresh();
    } catch (error) {
      setNotice((error as Error).message);
    } finally {
      setUploading(false);
    }
  };

  const remove = async (name: string) => {
    try {
      await api.remove(name);
      if (panel?.source.label.startsWith(`${name} ·`)) setPanel(null);
      await refresh();
    } catch (error) {
      setNotice((error as Error).message);
    }
  };

  const setTask = async (id: string, status: TaskStatus) => {
    try {
      const updated = await api.setTask(id, status);
      setTasks((current) => current.map((t) => (t.id === id ? updated : t)));
    } catch (error) {
      setNotice((error as Error).message);
    }
  };

  const ask = async (question: string) => {
    setMessages((current) => [...current, { id: nextId(), role: "user", content: question }]);
    setThinking(true);
    try {
      const result = await api.ask(question);
      setMessages((current) => [
        ...current,
        { id: nextId(), role: "assistant", content: result.answer, sources: result.sources, question },
      ]);
    } catch (error) {
      setMessages((current) => [
        ...current,
        { id: nextId(), role: "assistant", content: (error as Error).message, sources: [], question, error: true },
      ]);
    } finally {
      setThinking(false);
    }
  };

  const pending = tasks.filter((t) => t.status === "proposed").length;

  return (
    <div className="flex h-full flex-col md:flex-row">
      <Sidebar
        view={view}
        onView={(next) => {
          setView(next);
          if (next !== "chat") setPanel(null);
        }}
        documents={documents}
        pendingTasks={pending}
        uploading={uploading}
        onUpload={upload}
        onRemove={remove}
      />

      <main className="relative flex min-h-0 min-w-0 flex-1">
        <div className="min-w-0 flex-1 overflow-y-auto">
          {notice ? (
            <div role="alert" className="flex items-start gap-3 border-b border-danger/30 bg-danger/10 px-5 py-3 text-sm text-danger md:px-10">
              <span className="flex-1">{notice}</span>
              <button type="button" onClick={() => setNotice(null)} aria-label="Fechar aviso">
                <X className="size-4" aria-hidden />
              </button>
            </div>
          ) : null}

          {view === "chat" ? (
            <ChatView
              messages={messages}
              documents={documents}
              thinking={thinking}
              modelConfigured={modelConfigured}
              onAsk={ask}
              onOpenSource={(source, question) => setPanel({ source, question })}
              openLabel={panel?.source.label ?? null}
            />
          ) : null}
          {view === "documentos" ? <DocumentsView documents={documents} onRemove={remove} /> : null}
          {view === "dados" ? <DataView datasets={datasets} /> : null}
          {view === "tarefas" ? <TasksView tasks={tasks} onSet={setTask} /> : null}
        </div>

        {panel && view === "chat" ? (
          <SourcePanel source={panel.source} question={panel.question} onClose={() => setPanel(null)} />
        ) : null}
      </main>
    </div>
  );
}
