import { TriangleAlert } from "lucide-react";
import { formatNumber } from "../lib/text";
import type { Dataset } from "../types";
import { EmptyState, PageHeader } from "./Page";

export function DataView({ datasets }: { datasets: Dataset[] }) {
  return (
    <div className="mx-auto max-w-4xl px-5 py-8 md:px-10">
      <PageHeader
        title="Dados"
        text="Totais calculados em Python sobre a planilha inteira. São estes números que o modelo recebe, para não somar de cabeça."
      />
      {datasets.length === 0 ? (
        <EmptyState text="Envie um CSV ou XLSX para ver soma, média e as maiores categorias." />
      ) : (
        <div className="flex flex-col gap-14">
          {datasets.map((dataset) => (
            <DatasetBlock key={dataset.name} dataset={dataset} />
          ))}
        </div>
      )}
    </div>
  );
}

function DatasetBlock({ dataset }: { dataset: Dataset }) {
  const main = dataset.numeric[0];
  const max = Math.max(...dataset.breakdown.map((b) => b.total), 0);

  const ignored = dataset.total_rows_ignored;
  const notes = [
    dataset.warning,
    ignored
      ? `${ignored} ${ignored === 1 ? "linha de total ficou" : "linhas de total ficaram"} fora da soma, para não contar duas vezes.`
      : null,
  ].filter(Boolean);

  return (
    <section aria-labelledby={`ds-${dataset.name}`}>
      <h2 id={`ds-${dataset.name}`} className="font-display text-2xl font-semibold">
        {dataset.name}
      </h2>
      <p className="mt-1 text-sm text-mute">
        {dataset.rows} {dataset.rows === 1 ? "linha" : "linhas"} e {dataset.columns.length} colunas
      </p>
      {notes.map((note) => (
        <p key={note} className="mt-3 flex gap-2 text-sm text-amber">
          <TriangleAlert className="mt-0.5 size-4 shrink-0" aria-hidden />
          {note}
        </p>
      ))}

      {main ? (
        <div className="mt-6 grid gap-8 md:grid-cols-[1.1fr_1fr]">
          <div>
            <p className="text-sm text-mute">Soma de {main.column}</p>
            <p className="font-display text-6xl font-semibold tracking-tight tabular-nums">{formatNumber(main.total)}</p>
            <dl className="mt-5 grid grid-cols-3 gap-4 border-t border-line pt-4">
              {[
                ["Média", main.mean],
                ["Menor", main.minimum],
                ["Maior", main.maximum],
              ].map(([label, value]) => (
                <div key={label as string}>
                  <dt className="text-xs text-mute">{label}</dt>
                  <dd className="mt-0.5 text-lg tabular-nums">{formatNumber(value as number)}</dd>
                </div>
              ))}
            </dl>
          </div>

          {dataset.breakdown.length ? (
            <div>
              <p className="mb-3 text-sm text-mute">
                {dataset.breakdown_value_column} por {dataset.breakdown_category_column}
              </p>
              <ul className="flex flex-col gap-3">
                {dataset.breakdown.map((item) => (
                  <li key={item.category}>
                    <div className="mb-1 flex justify-between gap-3 text-sm">
                      <span className="truncate">{item.category}</span>
                      <span className="tabular-nums text-mute">{formatNumber(item.total)}</span>
                    </div>
                    <div className="h-2 rounded-full bg-raised">
                      <div className="h-2 rounded-full bg-lilac" style={{ width: `${max ? (item.total / max) * 100 : 0}%` }} />
                    </div>
                  </li>
                ))}
              </ul>
            </div>
          ) : null}
        </div>
      ) : (
        <p className="mt-4 text-mute">Esta planilha não tem colunas numéricas para somar.</p>
      )}

      {dataset.sample.length ? (
        <div className="mt-8 overflow-x-auto rounded-xl border border-line">
          <table className="w-full text-left text-sm">
            <thead className="bg-shelf text-mute">
              <tr>
                {dataset.columns.map((column) => (
                  <th key={column} scope="col" className="px-4 py-2.5 font-normal">
                    {column}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-line">
              {dataset.sample.map((row, index) => (
                <tr key={index}>
                  {dataset.columns.map((column) => {
                    const value = row[column];
                    return (
                      <td key={column} className={`px-4 py-2.5 ${typeof value === "number" ? "tabular-nums" : ""}`}>
                        {typeof value === "number" ? formatNumber(value) : value === null ? "" : String(value)}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
          {dataset.sample_truncated ? <p className="px-4 py-2 text-xs text-mute">Mostrando as primeiras 50 linhas.</p> : null}
        </div>
      ) : null}
    </section>
  );
}
