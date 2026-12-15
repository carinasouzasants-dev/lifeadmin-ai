import { X } from "lucide-react";
import { useEffect, useRef } from "react";
import { highlight } from "../lib/text";
import type { Source } from "../types";

type Props = { source: Source; question: string; onClose: () => void };

// O trecho original, com as palavras da pergunta marcadas.
export function SourcePanel({ source, question, onClose }: Props) {
  const closeButton = useRef<HTMLButtonElement>(null);
  const pieces = highlight(source.content, question);
  const [file, part] = source.label.split("·").map((s) => s.trim());

  useEffect(() => {
    closeButton.current?.focus();
    const onKey = (event: KeyboardEvent) => event.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose, source.label]);

  return (
    <aside
      aria-label={`Trecho ${source.label}`}
      className="fixed inset-x-0 bottom-0 z-20 flex max-h-[70vh] flex-col border-t border-line bg-shelf shadow-2xl lg:static lg:max-h-none lg:w-[26rem] lg:border-t-0 lg:border-l lg:shadow-none"
    >
      <header className="flex items-start gap-3 border-b border-line px-6 py-5">
        <div className="min-w-0 flex-1">
          <p className="truncate font-display text-lg font-semibold" title={file}>
            {file}
          </p>
          {part ? <p className="text-sm text-mute">{part}</p> : null}
        </div>
        <button ref={closeButton} type="button" onClick={onClose} aria-label="Fechar trecho" className="rounded-md p-1 text-mute hover:text-paper">
          <X className="size-5" aria-hidden />
        </button>
      </header>
      <div className="overflow-y-auto px-6 py-5">
        <p className="mb-4 text-sm text-mute">
          Este é o texto que o modelo recebeu. As palavras ligadas à sua pergunta estão marcadas.
        </p>
        <p className="whitespace-pre-wrap text-[0.95rem] leading-7 text-paper/85">
          {pieces.map((piece, index) =>
            piece.mark ? (
              <mark key={index} className="marker">
                {piece.text}
              </mark>
            ) : (
              <span key={index}>{piece.text}</span>
            ),
          )}
        </p>
      </div>
    </aside>
  );
}
