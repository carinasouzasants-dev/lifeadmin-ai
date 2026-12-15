// Mesma ideia da busca do backend: sem acento, minúsculas, e 4 letras iguais
// bastam para ligar "vence" e "vencimento".
const STOPWORDS = new Set(
  ("a o os as um uma de da do das dos e em no na nos nas que para com por quando qual quais como sobre " +
    "isso essa esse eu meu minha se tem este esta ele ela ser foi sao ha mais ao aos ou quanto quanta " +
    "quantos quantas custa custam posso preciso pode existe acontece fazer faz").split(" "),
);
const PREFIX = 4;

export function fold(text: string): string {
  return text.normalize("NFKD").replace(/\p{M}/gu, "").toLowerCase();
}

export function queryTerms(question: string): string[] {
  return [...new Set(fold(question).match(/[a-z0-9]{2,}/g) ?? [])].filter((t) => !STOPWORDS.has(t));
}

function related(a: string, b: string): boolean {
  if (a === b) return true;
  let i = 0;
  while (i < a.length && i < b.length && a[i] === b[i]) i++;
  return i >= PREFIX;
}

export type Piece = { text: string; mark: boolean };

// Divide o trecho em pedaços e marca as palavras ligadas à pergunta.
export function highlight(content: string, question: string): Piece[] {
  const terms = queryTerms(question);
  const pieces: Piece[] = [];
  for (const part of content.split(/(\p{L}[\p{L}\p{N}]*|\p{N}+)/u)) {
    if (!part) continue;
    const word = fold(part);
    const mark = /^[a-z0-9]{2,}$/.test(word) && terms.some((t) => related(t, word));
    const last = pieces[pieces.length - 1];
    if (last && last.mark === mark) last.text += part;
    else pieces.push({ text: part, mark });
  }
  return pieces;
}

const CITATION = /\[([^\]\n]+?·\s*(?:trecho \d+|perfil calculado|aviso))\]/g;

// Troca [arquivo · trecho N] por um link interno que a tela vira etiqueta.
// Só vira etiqueta o rótulo que veio de fato nas fontes da resposta.
export function linkCitations(answer: string, labels: string[]): string {
  const known = new Map(labels.map((label, index) => [label.trim(), index]));
  return answer.replace(CITATION, (whole, label: string) => {
    const index = known.get(label.trim());
    return index === undefined ? whole : `[${label.trim()}](#fonte-${index})`;
  });
}

// "25/10/2026" vira número para ordenar; data inválida vai para o fim.
export function dateKey(br: string): number {
  const match = /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/.exec(br.trim());
  if (!match) return Number.MAX_SAFE_INTEGER;
  const [, d, m, y] = match;
  return Number(y) * 10000 + Number(m) * 100 + Number(d);
}

const money = new Intl.NumberFormat("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
export const formatNumber = (value: number) => money.format(value);
