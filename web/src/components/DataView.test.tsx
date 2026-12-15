import { render, screen } from "@testing-library/react";
import { expect, test } from "vitest";
import type { Dataset } from "../types";
import { DataView } from "./DataView";

const dataset: Dataset = {
  name: "gastos.csv",
  rows: 3,
  columns: ["item", "valor"],
  numeric: [{ column: "valor", count: 2, total: 300, mean: 150, minimum: 100, maximum: 200 }],
  breakdown: [],
  breakdown_value_column: "valor",
  breakdown_category_column: "item",
  sample: [],
  sample_truncated: false,
  warning: null,
  total_rows_ignored: 0,
};

test("mostra o aviso da planilha junto da soma", () => {
  render(<DataView datasets={[{ ...dataset, warning: "1 célula ficou fora da soma." }]} />);
  expect(screen.getByText(/1 célula ficou fora da soma/)).toBeInTheDocument();
});

test("diz quando uma linha de total ficou fora da soma", () => {
  render(<DataView datasets={[{ ...dataset, total_rows_ignored: 1 }]} />);
  expect(screen.getByText(/1 linha de total ficou fora da soma/)).toBeInTheDocument();
});

test("sem problema na planilha, não mostra aviso", () => {
  render(<DataView datasets={[dataset]} />);
  expect(screen.queryByText(/fora da soma/)).not.toBeInTheDocument();
});
