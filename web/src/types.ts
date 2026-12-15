export type Health = { status: string; model: string; model_configured: boolean };

export type DocumentItem = {
  name: string;
  type: string;
  warning: string | null;
  is_dataset: boolean;
  characters: number;
  preview: string;
  preview_truncated: boolean;
};

export type UploadResult = {
  added: DocumentItem[];
  errors: { name: string; message: string }[];
};

export type Numeric = {
  column: string;
  count: number;
  total: number;
  mean: number;
  minimum: number;
  maximum: number;
};

export type Dataset = {
  name: string;
  rows: number;
  columns: string[];
  numeric: Numeric[];
  breakdown: { category: string; total: number }[];
  breakdown_value_column: string | null;
  breakdown_category_column: string | null;
  sample: Record<string, string | number | boolean | null>[];
  sample_truncated: boolean;
  warning: string | null;
  total_rows_ignored: number;
};

export type TaskStatus = "proposed" | "confirmed" | "dismissed";

export type Task = {
  id: string;
  title: string;
  due_date: string;
  source_name: string;
  evidence: string;
  status: TaskStatus;
};

export type Source = { label: string; content: string };

export type Message =
  | { id: string; role: "user"; content: string }
  | { id: string; role: "assistant"; content: string; sources: Source[]; question: string; error?: boolean };
