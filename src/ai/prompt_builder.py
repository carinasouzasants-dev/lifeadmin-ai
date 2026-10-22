from dataclasses import dataclass

@dataclass(frozen=True)
class Evidence:
    source_name: str
    content: str

def build_investigation_prompt(
    user_question: str,
    evidence: list[Evidence],
) -> str:
    # O modelo usa as fontes e diz quando a informação não está lá.
    document_context = _render_sources(evidence)

    return f"""
Você é o LifeAdmin, um assistente que investiga
informações pessoais a partir das fontes enviadas.

Seu trabalho é responder a pergunta usando essas fontes.

REGRAS:

1. Use as fontes como evidência principal.
2. Não invente fatos que não estejam nas fontes.
3. Se a resposta estiver explícita, responda com clareza.
4. Se a informação não estiver disponível, diga que
   não dá para determinar a partir das fontes.
5. Mencione a fonte relevante quando ajudar.
6. Seja direto, sem enrolação.
7. Responda no mesmo idioma da pergunta.
8. Um bloco que diz que foi calculado pelo aplicativo
   é o perfil da planilha inteira, feito em Python.
   Prefira esses números para totais, médias e rankings.
   O trecho da tabela pode estar incompleto: não invente
   linhas que não foram mostradas.
9. Se uma fonte disser que o texto não pôde ser extraído,
   não chute o que o arquivo contém.
10. Formate a resposta em Markdown. Use **rótulos curtos**
    em negrito e uma lista com "- " quando houver vários
    pontos. Não deixe asteriscos crus em volta de uma frase inteira.
11. Mencione cada fonte uma vez. Não repita o nome do
    arquivo em toda linha.
12. Resuma. Não cole pedaços grandes da tabela nem
    passe linha por linha.

PERGUNTA:

{user_question}

FONTES DISPONÍVEIS:

{document_context}
""".strip()

def _render_sources(evidence: list[Evidence]) -> str:
    if not evidence:
        return "Nenhum trecho de fonte foi recuperado."

    blocks = []

    for item in evidence:
        blocks.append(
            f"FONTE: {item.source_name}\n\n"
            f"CONTEÚDO:\n\n"
            f"{item.content.strip()}"
        )

    return "\n\n".join(blocks)
