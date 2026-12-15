import { ArrowUp, FileSearch, LoaderCircle, TriangleAlert } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { linkCitations } from "../lib/text";
import type { DocumentItem, Message, Source } from "../types";

type Props = {
  messages: Message[];
  documents: DocumentItem[];
  thinking: boolean;
  modelConfigured: boolean | null;
  onAsk: (question: string) => void;
  onOpenSource: (source: Source, question: string) => void;
  openLabel: string | null;
};

// Perguntas de exemplo que fazem sentido para o tipo de arquivo enviado.
function suggestions(documents: DocumentItem[]): string[] {
  if (!documents.length) return [];
  const list = ["Quais prazos eu tenho nas próximas semanas?", "Quanto eu gasto por mês somando tudo?"];
  if (documents.some((d) => /aluguel|contrato|loca/i.test(d.name))) list.unshift("Posso sair do apartamento antes do fim do contrato?");
  if (documents.some((d) => d.is_dataset)) list.push("Qual é a maior despesa da planilha?");
  return list.slice(0, 3);
}

export function ChatView({ messages, documents, thinking, modelConfigured, onAsk, onOpenSource, openLabel }: Props) {
  const [draft, setDraft] = useState("");
  const end = useRef<HTMLDivElement>(null);

  useEffect(() => {
    end.current?.scrollIntoView?.({ behavior: "smooth", block: "end" });
  }, [messages.length, thinking]);

  const send = (text: string) => {
    const question = text.trim();
    if (!question || thinking) return;
    onAsk(question);
    setDraft("");
  };

  return (
    <div className="flex h-full flex-col">
      <div className="min-h-0 flex-1 overflow-y-auto px-5 py-8 md:px-10">
        <div className="mx-auto flex max-w-2xl flex-col gap-7">
          {modelConfigured === false ? (
            <p role="status" className="flex gap-2.5 rounded-lg border border-amber/40 bg-amber/10 px-4 py-3 text-sm text-amber">
              <TriangleAlert className="mt-0.5 size-4 shrink-0" aria-hidden />
              <span>
                A chave do Gemini não está configurada no servidor. Documentos, Dados e Prazos funcionam; para perguntar, coloque a
                GEMINI_API_KEY no arquivo .env e reinicie a API.
              </span>
            </p>
          ) : null}

          {messages.length === 0 ? (
            <Welcome hasDocuments={documents.length > 0} prompts={suggestions(documents)} onPick={send} />
          ) : (
            messages.map((message) =>
              message.role === "user" ? (
                <p key={message.id} className="ml-auto max-w-[85%] rounded-2xl rounded-br-md bg-raised px-4 py-2.5 leading-relaxed">
                  {message.content}
                </p>
              ) : (
                <AssistantMessage key={message.id} message={message} onOpenSource={onOpenSource} openLabel={openLabel} />
              ),
            )
          )}

          {thinking ? (
            <p className="flex items-center gap-2 text-sm text-mute" role="status">
              <LoaderCircle className="size-4 animate-spin text-lilac" aria-hidden />
              Lendo os trechos das suas fontes…
            </p>
          ) : null}
          <div ref={end} />
        </div>
      </div>

      <form
        className="border-t border-line px-5 py-4 md:px-10"
        onSubmit={(event) => {
          event.preventDefault();
          send(draft);
        }}
      >
        <div className="mx-auto flex max-w-2xl items-end gap-2 rounded-2xl border border-line bg-shelf p-2 focus-within:border-lilac/70">
          <label htmlFor="pergunta" className="sr-only">
            Sua pergunta
          </label>
          <textarea
            id="pergunta"
            rows={1}
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                send(draft);
              }
            }}
            placeholder={documents.length ? "Pergunte sobre suas contas, contratos e planilhas" : "Envie um arquivo para começar"}
            className="max-h-40 min-h-10 flex-1 resize-none bg-transparent px-3 py-2 text-paper placeholder:text-mute focus:outline-none focus-visible:outline-none"
          />
          <button
            type="submit"
            disabled={!draft.trim() || thinking}
            aria-label="Enviar pergunta"
            className="grid size-10 place-items-center rounded-xl bg-lilac text-ink transition-opacity disabled:opacity-30"
          >
            <ArrowUp className="size-5" aria-hidden />
          </button>
        </div>
      </form>
    </div>
  );
}

function Welcome({ hasDocuments, prompts, onPick }: { hasDocuments: boolean; prompts: string[]; onPick: (q: string) => void }) {
  return (
    <div className="pt-[8vh]">
      <h1 className="font-display text-4xl font-semibold leading-[1.05] tracking-tight md:text-5xl">
        {hasDocuments ? "O que você quer saber dos seus arquivos?" : "Envie uma conta, um contrato ou uma planilha."}
      </h1>
      <p className="mt-4 max-w-xl text-lg leading-relaxed text-mute">
        A resposta vem só do que está nos arquivos, cita o trecho de onde saiu e diz quando a informação não está lá.
      </p>
      {prompts.length ? (
        <ul className="mt-8 flex flex-col gap-2" aria-label="Perguntas de exemplo">
          {prompts.map((prompt) => (
            <li key={prompt}>
              <button
                type="button"
                onClick={() => onPick(prompt)}
                className="rounded-full border border-line px-4 py-2 text-left text-sm text-paper hover:border-lilac/70 hover:bg-lilac/5"
              >
                {prompt}
              </button>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  );
}

function AssistantMessage({
  message,
  onOpenSource,
  openLabel,
}: {
  message: Extract<Message, { role: "assistant" }>;
  onOpenSource: (source: Source, question: string) => void;
  openLabel: string | null;
}) {
  const labels = message.sources.map((s) => s.label);
  const text = linkCitations(message.content, labels);

  return (
    <article className="flex flex-col gap-4">
      <div className={`answer leading-relaxed ${message.error ? "text-danger" : "text-paper"}`}>
        <Markdown
          remarkPlugins={[remarkGfm]}
          components={{
            a: ({ href, children }) => {
              const match = /^#fonte-(\d+)$/.exec(href ?? "");
              const source = match ? message.sources[Number(match[1])] : undefined;
              if (!source) return <span>{children}</span>;
              return (
                <CitationChip source={source} active={openLabel === source.label} onOpen={() => onOpenSource(source, message.question)} />
              );
            },
          }}
        >
          {text}
        </Markdown>
      </div>

      {message.sources.length ? (
        <div>
          <p className="mb-2 text-xs text-mute">Trechos enviados ao modelo</p>
          <div className="flex flex-wrap gap-1.5">
            {message.sources.map((source) => (
              <CitationChip
                key={source.label}
                source={source}
                active={openLabel === source.label}
                onOpen={() => onOpenSource(source, message.question)}
              />
            ))}
          </div>
        </div>
      ) : null}
    </article>
  );
}

function CitationChip({ source, active, onOpen }: { source: Source; active: boolean; onOpen: () => void }) {
  return (
    <button
      type="button"
      onClick={onOpen}
      aria-pressed={active}
      className={`mx-0.5 inline-flex items-center gap-1 rounded-md border px-1.5 py-0.5 align-baseline text-[0.8rem] leading-tight transition-colors ${
        active ? "border-lilac bg-lilac/20 text-paper" : "border-lilac/40 bg-lilac/10 text-lilac hover:bg-lilac/20"
      }`}
    >
      <FileSearch className="size-3" aria-hidden />
      {source.label}
    </button>
  );
}
