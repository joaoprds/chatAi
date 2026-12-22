# P04 · Execução de 13/12/2026

Implementação `a314e10`, branch `codex/p04-ingestao`, Python 3.12.6.

| Comando | Resultado |
|---|---|
| `python -m labs.documents.ingest` | Quatro trechos, em duas páginas. Prazo fictício de 15 dias na página 2, parágrafo 1. |
| `python -m pytest tests/test_documents.py -q --tb=short` | 6 passed in 0.71s |
| `python -m pytest -q --tb=short` | 53 passed in 48.03s |

Os [testes](../../../tests/test_documents.py) cobrem localização, reenvio idêntico, substituição isolada por empresa e quatro entradas inválidas. Os 47 testes anteriores já haviam passado antes da integração da P02. A suíte completa usa Docker para os testes anteriores. O exemplo de ingestão é local, sem modelo externo.

O resultado comprova que a posição está guardada no trecho. Ainda não há recuperação automática por pergunta, persistência do índice ou resposta do assistente baseada nesse documento. Consulte a [decisão](ADR-001.md).

# P04 · Aula 2, execução de 22/12/2026

Implementação `d00943d`, branch `codex/p04-persistencia`.

| Verificação | Resultado |
|---|---|
| `python -m pytest -q --tb=short` | 62 passed in 14.56s, 9 deles novos |
| Suíte de persistência sem `with_for_update()` | 1 failed, 8 passed. Falhou a atualização simultânea de documento existente |
| `upgrade head`, `downgrade -1`, `upgrade head` e `check` do Alembic em contêiner vazio | Concluídos, sem diferenças |

A primeira importação simultânea passa mesmo sem o bloqueio explícito, porque o `INSERT` concorrente já espera a transação aberta. O bloqueio é necessário a partir da segunda versão. Não foram testados downgrade com dados, volume, desempenho ou reinício do servidor PostgreSQL. A migration não foi aplicada ao banco local de desenvolvimento.

# P04 · Complementos e aula 3, execução de 22/12/2026

Exclusão no PR #2, com 64 testes aprovados. API de documentos no PR #3, com 70. Embeddings na branch `codex/p04-embeddings`, com `80 passed in 19.30s` e `alembic check` sem diferenças em banco descartável.

Laboratório com o embedder offline, que compara palavras:

| Pergunta | Maior nota | Trecho |
|---|---:|---|
| Qual é o prazo para solicitar a troca? | 0,730 | Prazo de 15 dias, correto |
| Em quantos dias posso devolver um produto? | 0,098 | Prazo de 15 dias, correto, mas só pela palavra "dias" |
| A loja abre no domingo? | 0,158 | Título da política, sem relação com a pergunta |

A pergunta sem resposta recebeu nota maior que a segunda, que tem resposta. Nenhuma chamada foi feita à OpenAI, então a qualidade de embeddings reais não foi medida. A migration não foi aplicada ao banco local.

# P04 · Aula 4, execução de 22/12/2026

Indexação ao importar no PR #5, com 81 testes. RAG na branch `codex/p04-rag-assistente`, com `90 passed in 30.51s`.

Os [testes](../../../tests/test_rag.py) cobrem fonte correta para duas empresas, fonte inventada, abstenção, tentativa de escolher a empresa pelos argumentos, histórico sem marcadores e prompts antigos sem acesso à busca. O modelo e os embeddings são simulados. Não foi medido se o modelo real pesquisa, cita, se abstém ou resiste a instruções dentro de documentos.
