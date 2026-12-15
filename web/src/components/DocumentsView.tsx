import { ChevronDown, FileSpreadsheet, FileText, Trash2, TriangleAlert } from "lucide-react";
import { useState } from "react";
import type { DocumentItem } from "../types";
import { EmptyState, PageHeader } from "./Page";

type Props = { documents: DocumentItem[]; onRemove: (name: string) => void };

export function DocumentsView({ documents, onRemove }: Props) {
  const [open, setOpen] = useState<string | null>(null);

  return (
    <div className="mx-auto max-w-3xl px-5 py-8 md:px-10">
      <PageHeader title="Documentos" text="Tudo o que você enviou nesta aba. Cada arquivo entra na busca das suas perguntas." />

      {documents.length === 0 ? (
        <EmptyState text="Arraste um arquivo para a barra lateral. Ele aparece aqui com o texto que o LifeAdmin conseguiu ler." />
      ) : (
        <ul className="divide-y divide-line border-y border-line">
          {documents.map((doc) => {
            const Icon = doc.is_dataset ? FileSpreadsheet : FileText;
            const expanded = open === doc.name;
            return (
              <li key={doc.name}>
                <div className="flex items-center gap-4 py-4">
                  <Icon className="size-5 shrink-0 text-lilac" aria-hidden />
                  <button
                    type="button"
                    onClick={() => setOpen(expanded ? null : doc.name)}
                    aria-expanded={expanded}
                    className="flex min-w-0 flex-1 items-center gap-3 text-left"
                  >
                    <span className="min-w-0 flex-1">
                      <span className="block truncate font-medium">{doc.name}</span>
                      <span className="block text-sm text-mute">
                        {doc.type}, {doc.characters.toLocaleString("pt-BR")} caracteres lidos
                      </span>
                    </span>
                    <ChevronDown className={`size-4 text-mute transition-transform ${expanded ? "rotate-180" : ""}`} aria-hidden />
                  </button>
                  <button
                    type="button"
                    onClick={() => onRemove(doc.name)}
                    aria-label={`Remover ${doc.name}`}
                    className="rounded-md p-2 text-mute hover:text-danger"
                  >
                    <Trash2 className="size-4" aria-hidden />
                  </button>
                </div>
                {doc.warning ? (
                  <p className="mb-4 ml-9 flex gap-2 text-sm text-amber">
                    <TriangleAlert className="mt-0.5 size-4 shrink-0" aria-hidden />
                    {doc.warning}
                  </p>
                ) : null}
                {expanded ? (
                  <pre className="mb-4 ml-9 max-h-96 overflow-auto rounded-lg bg-shelf p-4 font-sans text-sm leading-6 whitespace-pre-wrap text-paper/85">
                    {doc.preview}
                    {doc.preview_truncated ? "\n\n[o texto continua; a prévia mostra o começo]" : ""}
                  </pre>
                ) : null}
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}
