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
