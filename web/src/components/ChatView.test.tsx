import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ChatView } from "./ChatView";
import type { Message } from "../types";

const source = { label: "conta.txt · trecho 1", content: "Conta de energia. Vencimento: 25/10/2026." };

const messages: Message[] = [
  { id: "1", role: "user", content: "Quando vence?" },
  {
    id: "2",
    role: "assistant",
    question: "Quando vence?",
    content: "A conta vence em **25/10/2026** [conta.txt · trecho 1]. <img src=x onerror=alert(1)>",
    sources: [source],
  },
];

const base = {
  documents: [],
  thinking: false,
  modelConfigured: true,
  onAsk: () => undefined,
  openLabel: null,
};

it("mostra a citação como etiqueta e abre o trecho", async () => {
  const opened: string[] = [];
  render(<ChatView {...base} messages={messages} onOpenSource={(s) => opened.push(s.label)} />);

  const chips = screen.getAllByRole("button", { name: /conta\.txt · trecho 1/ });
  expect(chips).toHaveLength(2); // no texto e na lista de trechos
  await userEvent.click(chips[0]);
  expect(opened).toEqual(["conta.txt · trecho 1"]);
  expect(screen.getByText("25/10/2026").tagName).toBe("STRONG");
});

it("não transforma HTML da resposta em elemento", () => {
  const { container } = render(<ChatView {...base} messages={messages} onOpenSource={() => undefined} />);
  expect(container.querySelector("img")).toBeNull();
});

it("avisa quando a chave do modelo não está configurada", () => {
  render(<ChatView {...base} modelConfigured={false} messages={[]} onOpenSource={() => undefined} />);
  expect(screen.getByRole("status")).toHaveTextContent("GEMINI_API_KEY");
});

it("envia com Enter e não envia vazio", async () => {
  const asked: string[] = [];
  render(<ChatView {...base} messages={[]} onAsk={(q) => asked.push(q)} onOpenSource={() => undefined} />);
  const box = screen.getByLabelText("Sua pergunta");
  await userEvent.type(box, "   {Enter}");
  await userEvent.type(box, "Quando vence?{Enter}");
  expect(asked).toEqual(["Quando vence?"]);
});
