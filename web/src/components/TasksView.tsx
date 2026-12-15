import { Check, RotateCcw, X } from "lucide-react";
import { dateKey } from "../lib/text";
import type { Task, TaskStatus } from "../types";
import { EmptyState, PageHeader } from "./Page";

type Props = { tasks: Task[]; onSet: (id: string, status: TaskStatus) => void };

const MONTHS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];

export function TasksView({ tasks, onSet }: Props) {
  const byDate = (a: Task, b: Task) => dateKey(a.due_date) - dateKey(b.due_date);
  const proposed = tasks.filter((t) => t.status === "proposed").sort(byDate);
  const confirmed = tasks.filter((t) => t.status === "confirmed").sort(byDate);
  const dismissed = tasks.filter((t) => t.status === "dismissed");

  return (
    <div className="mx-auto max-w-3xl px-5 py-8 md:px-10">
      <PageHeader
        title="Prazos"
        text="Datas encontradas perto de palavras como vencimento, prazo ou pagamento. Um prazo só vira compromisso quando você confirma."
      />

      {tasks.length === 0 ? (
        <EmptyState text="Nenhuma data com cara de prazo nos arquivos enviados. Contas e contratos costumam ter." />
      ) : (
        <div className="flex flex-col gap-12">
          <Timeline title="Para confirmar" tasks={proposed} onSet={onSet} empty="Nada esperando confirmação." />
          <Timeline title="Confirmados" tasks={confirmed} onSet={onSet} empty="Você ainda não confirmou nenhum prazo." />
          {dismissed.length ? (
            <section>
              <h2 className="mb-3 font-display text-xl font-semibold">Dispensados</h2>
              <ul className="flex flex-col gap-1.5">
                {dismissed.map((task) => (
                  <li key={task.id} className="flex items-center gap-3 text-sm text-mute">
                    <span className="flex-1 line-through">{task.title}</span>
                    <button type="button" onClick={() => onSet(task.id, "proposed")} className="flex items-center gap-1 hover:text-paper">
                      <RotateCcw className="size-3.5" aria-hidden />
                      Desfazer
                    </button>
                  </li>
                ))}
              </ul>
            </section>
          ) : null}
        </div>
      )}
    </div>
  );
}

function Timeline({ title, tasks, onSet, empty }: { title: string; tasks: Task[]; onSet: Props["onSet"]; empty: string }) {
  return (
    <section>
      <h2 className="mb-4 font-display text-xl font-semibold">{title}</h2>
      {tasks.length === 0 ? (
        <p className="text-sm text-mute">{empty}</p>
      ) : (
        <ol className="relative flex flex-col gap-6 border-l border-line pl-6">
          {tasks.map((task) => {
            const [day, month, year] = task.due_date.split("/");
            return (
              <li key={task.id} className="relative">
                <span
                  className={`absolute top-2 -left-[29px] size-2.5 rounded-full ${task.status === "confirmed" ? "bg-lilac" : "bg-amber"}`}
                  aria-hidden
                />
                <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:gap-5">
                  <p className="w-20 shrink-0 font-display leading-none">
                    <span className="block text-3xl font-semibold tabular-nums">{day}</span>
                    <span className="text-sm text-mute">
                      {MONTHS[Number(month) - 1] ?? month} {year}
                    </span>
                  </p>
                  <div className="min-w-0 flex-1">
                    <p className="font-medium">{task.title}</p>
                    <p className="text-sm text-mute">de {task.source_name}</p>
                    <details className="mt-2 text-sm">
                      <summary className="cursor-pointer text-lilac">Onde a data aparece</summary>
                      <p className="mt-1.5 rounded-lg bg-shelf px-3 py-2 leading-relaxed text-paper/80">{task.evidence}</p>
                    </details>
                  </div>
                  <div className="flex gap-2">
                    {task.status === "proposed" ? (
                      <>
                        <button
                          type="button"
                          onClick={() => onSet(task.id, "confirmed")}
                          className="flex items-center gap-1.5 rounded-lg bg-lilac px-3 py-1.5 text-sm font-semibold text-ink"
                        >
                          <Check className="size-4" aria-hidden />
                          Confirmar
                        </button>
                        <button
                          type="button"
                          onClick={() => onSet(task.id, "dismissed")}
                          className="flex items-center gap-1.5 rounded-lg border border-line px-3 py-1.5 text-sm text-mute hover:text-paper"
                        >
                          <X className="size-4" aria-hidden />
                          Dispensar
                        </button>
                      </>
                    ) : (
                      <button
                        type="button"
                        onClick={() => onSet(task.id, "proposed")}
                        className="flex items-center gap-1.5 rounded-lg border border-line px-3 py-1.5 text-sm text-mute hover:text-paper"
                      >
                        <RotateCcw className="size-4" aria-hidden />
                        Desfazer
                      </button>
                    )}
                  </div>
                </div>
              </li>
            );
          })}
        </ol>
      )}
    </section>
  );
}
