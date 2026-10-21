# LifeAdmin AI

Assistente em Python e Streamlit para investigar documentos e planilhas administrativas. A pessoa envia a fonte e pergunta o que precisa saber. A resposta usa o que está nos arquivos, e o que não está lá é dito com clareza.

O produto separa três coisas que costumam se misturar: achar a informação, entender o que ela significa e transformar um prazo em uma ação. Um prazo lido no documento é uma evidência. Uma tarefa só existe depois que a pessoa confirma.

## O que o projeto faz

- Lê TXT, PDF, CSV e XLSX.
- Recorta o texto e recupera só os trechos ligados à pergunta antes de chamar o Gemini. A comparação é por termos e por radical: “vence” encontra “vencimento”. Não é busca por embeddings.
- Calcula totais, médias e ranking de planilhas em pandas, sem pedir isso ao modelo.
- Sugere prazos encontrados nas fontes. A sugestão fica marcada como inferida até a confirmação.
- Cobre essas regras com testes que não chamam a API.

A interface continua a mesma: sidebar escura, workspaces Overview, Documents, Data e Tasks, e o chat no centro.

## Arquitetura

`app/main.py` só configura a página e compõe a interface. Cada regra mora no módulo da sua responsabilidade.

| Módulo | Responsabilidade |
| --- | --- |
| `src/documents/readers` | Traduz TXT, PDF e planilha para texto ou tabela |
| `src/documents/router.py` | Escolhe o leitor pela extensão |
| `src/documents/service.py` | Aplica limite de tamanho e avisos, como PDF sem texto |
| `src/ai/chunking.py` | Divide o texto em trechos com sobreposição |
| `src/ai/retrieval.py` | Escolhe os trechos por termos e radical da pergunta |
| `src/ai/prompt_builder.py` | Monta o prompt com regras e evidências |
| `src/ai/ai_service.py` | Decide o que vai para o modelo |
| `src/ai/gemini_client.py` | Único lugar que fala com a API |
| `src/data/service.py` | Resume tabelas com pandas |
| `src/tasks/service.py` | Extrai prazos e preserva a decisão da pessoa |
| `src/ui` | Desenha a tela e guarda o estado da sessão |

Isso ainda não é um RAG com embeddings. A recuperação compara os termos da pergunta com os trechos e aceita um radical em comum, para “vence” encontrar “vencimento”. Quando a base crescer, o próximo passo é um índice vetorial. A troca fica no retrieval, sem reescrever a tela.

## Como executar

Requer Python 3.11 ou superior.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Coloque a chave do Gemini em `.env`:

```bash
GEMINI_API_KEY=sua_chave
GEMINI_MODEL=gemini-3.5-flash-lite
```

A chave fica só na máquina. O arquivo `.env` já está no `.gitignore`.

```bash
streamlit run app/main.py
```

Para ver Data e Tasks com dados de exemplo, envie `data/teste.txt` e `data/gastos.csv` pela sidebar.

## Como testar

```bash
pip install -r requirements-dev.txt
pytest
```

Os testes de unidade não chamam o Gemini. O cliente real só entra quando alguém escreve uma pergunta no chat com fontes carregadas. `reportlab` existe apenas para fabricar PDFs de teste.

## Fluxo de uma pergunta

1. A sidebar recebe o arquivo e o roteador escolhe o leitor.
2. O conteúdo fica na sessão, junto com um aviso se o PDF não tiver texto extraível.
3. A pergunta passa pelo serviço de IA.
4. Planilhas ganham um perfil numérico calculado sobre a tabela inteira. O trecho de linhas enviado ao modelo pode ser parcial, e o prompt diz isso.
5. O texto é recortado e só os trechos relacionados à pergunta entram no contexto.
6. O Gemini responde. Se não houver fonte, ou se não houver texto extraível, a aplicação responde sem chamar o modelo.
7. Se o documento menciona um vencimento, Tasks mostra uma sugestão. Confirmar ou dispensar é uma ação da pessoa.

## O que é fato e o que é inferência

Uma soma de coluna é Python. O modelo recebe o número já calculado e a regra de não inventar outro. Um prazo detectado por palavra e data também é uma inferência: a tela deixa isso escrito e espera confirmação. Decisões importantes continuam com quem usa o sistema.

## Limites conhecidos

- Upload de até 10 MB.
- PDF escaneado não passa por OCR.
- Datas em texto são lidas como dia/mês/ano.
- A comparação entre categorias usa a primeira coluna numérica que não seja um identificador e a primeira coluna de texto.
- O ranking mostra no máximo cinco categorias. Cada arquivo sugere no máximo 30 prazos.
- A recuperação é por termos, não por significado. “boleto” não encontra “fatura” se a palavra não aparecer.
- Documentos e tarefas duram a sessão do navegador. Não há banco ainda.
- Erros temporários do Gemini são tentados de novo até três vezes. Falta de chave aparece como erro de configuração.

## Como explicar em uma entrevista

O LifeAdmin AI é um assistente em Python e Streamlit para investigar informações administrativas a partir de documentos da própria pessoa. A ingestão tem leitores separados para TXT, PDF e planilha, e um roteador que escolhe o leitor pela extensão. A pergunta passa por chunking e por uma recuperação lexical; só esses trechos vão para o Gemini, junto com um perfil numérico calculado em pandas. Prazos encontrados nas fontes viram sugestões e só entram como tarefa quando a pessoa confirma. As regras de leitura, recuperação, resumo e tarefa têm teste automatizado, sem depender da API.

Se perguntarem por que o Gemini tem um client próprio: integração externa é uma responsabilidade só. Isso concentra a chave, o modelo, o retry e permite testar o resto sem rede.

Se perguntarem se isso é RAG: é a primeira etapa, com contexto recuperado antes da geração. Ainda não há embeddings nem banco vetorial. Essa fronteira fica explícita de propósito.

## Próximo passo

O crescimento natural é índice vetorial para bases maiores, OCR para PDF escaneado, persistência com exclusão dos dados e, só então, deploy. Cada um desses passos entra em um módulo que já tem uma responsabilidade clara.
