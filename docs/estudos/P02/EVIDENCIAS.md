# P02 · Evidências do gateway em 13/12/2026

Branch local `codex/p02-llm-gateway` criada a partir de `7407cd3`. Implementação `11ee9c2`. Ambiente da P00 com Python 3.12, Pydantic 2.14.2, LangGraph 1.2.22, OpenAI 3.51.0 e pytest 9.2.0. Os testes do transporte usam httpx2, já fixado em 2.16.2 no arquivo de versões e agora declarado como dependência direta.

| Comando na raiz | Saída observada |
|---|---|
| `python -m pytest tests/test_gateway.py -q --tb=short` | 10 passed in 13.85s |
| `python -m pytest -q --tb=short` | 38 passed in 68.31s |
| `python -m pip check` | No broken requirements found. |
| Exemplo do [laboratório](IMPLEMENTACAO.md) | `Olá, João!` e contador `1` |

A suíte completa inclui os 26 testes anteriores e 12 novos. Os dez casos em [test_gateway.py](../../../tests/test_gateway.py) exercitam a interface, respostas por execução, correlação de chamadas, serialização real do SDK com transporte simulado, falhas, texto vazio e timeout. Os dois novos casos em [test_baseline.py](../../../tests/test_baseline.py) exercitam a persistência de falha com HTTP 502 e histórico entre execuções com gateways injetados. O cenário anterior de estoque passou pela nova camada com PostgreSQL temporário e resposta do modelo programada a partir do saldo consultado.

O SHA-256 de `json.dumps(app.openapi(), sort_keys=True).encode()` foi `7f08feb946ed7bacc118387ae7396aaaac7c9add892c745e62aa5d8389f59b96`, igual ao [registro da P00](../P00/EVIDENCIAS.md). Essa comparação cobre o contrato HTTP descrito, sem comprovar compatibilidade de checkpoints antigos.

Não houve chamada paga. O transporte simulado verifica o que o SDK enviaria e como interpreta o retorno. A disponibilidade, a latência real e a qualidade do modelo não foram medidas. Os testes de erro verificaram a ausência dos valores sintéticos nos erros expostos e logs capturados com a configuração padrão. Não foi auditado o modo de depuração do SDK. Não houve teste de troca de fornecedor durante uma execução ou recuperação após reinício.

## Aula 2 · Prompts versionados em 13/12/2026

Implementação `a5480dc` na mesma branch. A versão anterior foi extraída da constante `INSTRUCTIONS` em `22e3da1` com o módulo Python `ast` e comparada diretamente com o texto de v1. A igualdade foi confirmada, incluindo as quebras de linha inicial e final.

| Versão | Caracteres | SHA-256 do texto em UTF-8 |
|---|---:|---|
| v1, padrão | 567 | `4cef9bc8bd838e67c099adb9d27fb5f0a472dfc61b438cd4670a732b2e5c7d74` |
| v2, experimental | 1601 | `d165467cedaf188cd78a48d486924502923d0189fafe1c4723b7fedb1ffd8e7d` |

| Verificação | Resultado |
|---|---|
| `python -m pytest tests/test_prompts.py -q --tb=short` | 9 passed in 74.10s |
| `python -m pytest -q --tb=short` | 47 passed in 56.85s |
| Exemplos de comparação e hash do laboratório | Ambos executados, com os valores acima |
| SHA-256 do OpenAPI, calculado como na primeira aula | `7f08feb946ed7bacc118387ae7396aaaac7c9add892c745e62aa5d8389f59b96`, preservado |

As durações são de execuções independentes com contêineres temporários. Não constituem medição de desempenho do prompt.

Os [testes de prompts](../../../tests/test_prompts.py) exercitaram configuração inválida, integridade de arquivo, estado legado sem identidade, metadados incompletos ou divergentes e separação entre instruções e texto do usuário. No cenário de integração, a configuração foi alterada de v2 para v1 após a primeira chamada. As duas rodadas de estoque conservaram v2. Uma nova execução na mesma conversa usou v1. A leitura dos checkpoints PostgreSQL confirmou versão e hash em ambos os casos.

O modelo foi simulado. Não houve consumo de API, aferição de tokens, teste de obediência do modelo nem avaliação comparativa de qualidade. Não houve mudança em `.env`, migration ou implantação. A v2 permanece opcional.
