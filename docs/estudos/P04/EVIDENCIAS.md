# P04 · Execução de 13/12/2026

Implementação `a314e10`, branch `codex/p04-ingestao`, Python 3.12.6.

| Comando | Resultado |
|---|---|
| `python -m labs.documents.ingest` | Quatro trechos, em duas páginas. Prazo fictício de 15 dias na página 2, parágrafo 1. |
| `python -m pytest tests/test_documents.py -q --tb=short` | 6 passed in 0.71s |
| `python -m pytest -q --tb=short` | 53 passed in 48.03s |

Os [testes](../../../tests/test_documents.py) cobrem localização, reenvio idêntico, substituição isolada por empresa e quatro entradas inválidas. Os 47 testes anteriores já haviam passado antes da integração da P02. A suíte completa usa Docker para os testes anteriores. O exemplo de ingestão é local, sem modelo externo.

O resultado comprova que a posição está guardada no trecho. Ainda não há recuperação automática por pergunta, persistência do índice ou resposta do assistente baseada nesse documento. Consulte a [decisão](ADR-001.md).
