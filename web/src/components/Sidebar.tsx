import { CalendarClock, FileSpreadsheet, FileText, Files, MessageSquareText, Sparkle, Trash2, Upload } from "lucide-react";
import { useRef, useState } from "react";
import type { DocumentItem } from "../types";

export type View = "chat" | "documentos" | "dados" | "tarefas";

const NAV: { id: View; label: string; icon: typeof Files }[] = [
  { id: "chat", label: "Perguntar", icon: MessageSquareText },
  { id: "documentos", label: "Documentos", icon: Files },
  { id: "dados", label: "Dados", icon: FileSpreadsheet },
  { id: "tarefas", label: "Prazos", icon: CalendarClock },
];

type Props = {
  view: View;
  onView: (view: View) => void;
  documents: DocumentItem[];
  pendingTasks: number;
  uploading: boolean;
  onUpload: (files: File[]) => void;
  onRemove: (name: string) => void;
};

export function Sidebar({ view, onView, documents, pendingTasks, uploading, onUpload, onRemove }: Props) {
  const input = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);

  const counts: Partial<Record<View, number>> = {
    documentos: documents.length,
    dados: documents.filter((d) => d.is_dataset).length,
    tarefas: pendingTasks,
  };

  return (
    <aside className="flex w-full shrink-0 flex-col gap-6 border-b border-line bg-shelf px-5 py-5 md:h-full md:w-72 md:border-r md:border-b-0 md:py-7">
      <div className="flex items-center gap-2.5">
        <Sparkle className="size-5 text-lilac" aria-hidden />
        <div>
          <p className="font-display text-xl font-semibold leading-none tracking-tight">LifeAdmin</p>
          <p className="mt-1 text-xs text-mute">suas contas e contratos, com prova</p>
        </div>
      </div>

      <nav aria-label="Áreas" className="grid grid-cols-4 gap-1 md:grid-cols-1">
        {NAV.map(({ id, label, icon: Icon }) => {
          const active = view === id;
          return (
            <button
              key={id}
              type="button"
              onClick={() => onView(id)}
              aria-current={active ? "page" : undefined}
              aria-label={label}
              className={`flex items-center justify-center gap-2.5 rounded-lg px-3 py-2 text-sm transition-colors md:justify-start ${
                active ? "bg-raised text-paper" : "text-mute hover:bg-raised/60 hover:text-paper"
              }`}
            >
              <Icon className={`size-4 ${active ? "text-lilac" : ""}`} aria-hidden />
              <span className="hidden sm:inline">{label}</span>
              {counts[id] ? (
                <span className={`ml-auto hidden rounded-full px-2 text-xs md:inline ${id === "tarefas" ? "bg-amber/15 text-amber" : "text-mute"}`}>
                  {counts[id]}
                </span>
              ) : null}
            </button>
          );
        })}
      </nav>

      <section aria-labelledby="fontes-titulo" className="flex min-h-0 flex-1 flex-col gap-3">
        <h2 id="fontes-titulo" className="font-display text-sm font-semibold text-paper">
          Fontes
        </h2>

        <button
          type="button"
          onClick={() => input.current?.click()}
          onDragOver={(event) => {
            event.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={(event) => {
            event.preventDefault();
            setDragging(false);
            const files = [...event.dataTransfer.files];
            if (files.length) onUpload(files);
          }}
          className={`flex flex-col items-center gap-1.5 rounded-xl border border-dashed px-4 py-5 text-center transition-colors ${
            dragging ? "border-lilac bg-lilac/10" : "border-line hover:border-lilac/60"
          }`}
        >
          <Upload className="size-5 text-lilac" aria-hidden />
          <span className="text-sm text-paper">{uploading ? "Lendo arquivos…" : "Arraste ou escolha arquivos"}</span>
          <span className="text-xs text-mute">TXT, PDF, CSV ou XLSX até 10 MB</span>
        </button>
        <input
          ref={input}
          type="file"
          multiple
          accept=".txt,.pdf,.csv,.xlsx"
          className="sr-only"
          data-testid="file-input"
          onChange={(event) => {
            const files = [...(event.target.files ?? [])];
            if (files.length) onUpload(files);
            event.target.value = "";
          }}
        />

        <ul className="-mx-1 flex min-h-0 flex-col gap-0.5 overflow-y-auto">
          {documents.map((doc) => {
            const Icon = doc.is_dataset ? FileSpreadsheet : FileText;
            return (
              <li key={doc.name} className="group flex items-center gap-2 rounded-md px-1 py-1.5 text-sm">
                <Icon className="size-4 shrink-0 text-mute" aria-hidden />
                <span className="min-w-0 flex-1 truncate" title={doc.name}>
                  {doc.name}
                </span>
                {doc.warning ? <span className="size-1.5 rounded-full bg-amber" title={doc.warning} /> : null}
                <button
                  type="button"
                  onClick={() => onRemove(doc.name)}
                  aria-label={`Remover ${doc.name}`}
                  className="rounded p-1 text-mute opacity-60 hover:text-danger group-hover:opacity-100 focus-visible:opacity-100"
                >
                  <Trash2 className="size-3.5" aria-hidden />
                </button>
              </li>
            );
          })}
        </ul>
      </section>
    </aside>
  );
}
