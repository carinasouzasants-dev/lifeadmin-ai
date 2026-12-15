import { dateKey, fold, highlight, linkCitations, queryTerms } from "./text";

describe("busca no navegador", () => {
  it("tira acento e caixa", () => {
    expect(fold("Caução Água")).toBe("caucao agua");
  });

  it("ignora palavras de pergunta", () => {
    expect(queryTerms("Quanto custa o condomínio?")).toEqual(["condominio"]);
  });

  it("marca a palavra ligada pela raiz de 4 letras", () => {
    const marked = highlight("Vencimento: 25/10/2026. Valor total.", "quando vence?")
      .filter((p) => p.mark)
      .map((p) => p.text);
    expect(marked).toEqual(["Vencimento"]);
  });

  it("não marca nada sem termo útil", () => {
    expect(highlight("Texto qualquer", "o que?").every((p) => !p.mark)).toBe(true);
  });
});

describe("citações", () => {
  const labels = ["conta.txt · trecho 1", "gastos.csv · perfil calculado"];

  it("vira link interno só quando o rótulo veio nas fontes", () => {
    const text = linkCitations("Vence em 25/10 [conta.txt · trecho 1] e soma 530 [gastos.csv · perfil calculado].", labels);
    expect(text).toContain("[conta.txt · trecho 1](#fonte-0)");
    expect(text).toContain("[gastos.csv · perfil calculado](#fonte-1)");
  });

  it("deixa como texto uma citação inventada", () => {
    const text = linkCitations("Veja [outro.pdf · trecho 9].", labels);
    expect(text).toBe("Veja [outro.pdf · trecho 9].");
  });
});

describe("datas", () => {
  it("ordena dd/mm/aaaa e manda data inválida para o fim", () => {
    const sorted = ["10/11/2026", "25/10/2026", "sem data", "05/11/2026"].sort((a, b) => dateKey(a) - dateKey(b));
    expect(sorted).toEqual(["25/10/2026", "05/11/2026", "10/11/2026", "sem data"]);
  });
});
