# P00 · Evidências de 10/12/2026

**Revisões.** O remoto tinha `master` em `a2135d5` e `docs/agentic-ai-roadmap` em `4f552d9`. A branch local `codex/p00-baseline` partiu desta última. Implementação em `ecaecbb`. Sem alteração em `app/` ou `migrations/`.

## Antes

Na revisão anterior, `python -m pytest tests -q` com `PGCONNECT_TIMEOUT=2` registrou 14 sucessos e uma falha. O teste de estoque recebeu `ConnectionTimeout` em localhost, porta 5432. Mesmo com conectividade, dependia da existência prévia de um produto. A lista de dependências também omitia três bibliotecas importadas. O Docker Desktop estava parado no início da P00 e foi iniciado para o laboratório.

## Depois

Windows x64, Python 3.12.6, Docker Engine 29.5.3 e PostgreSQL 17.11. A imagem está fixada por digest em `tests/conftest.py`. Para reproduzir, siga [IMPLEMENTACAO.md](IMPLEMENTACAO.md).

| Verificação executada | Resultado observado |
|---|---|
| Novo venv, `python -m pip install -r requirements-win-py312.lock` | Instalação concluída com 64 versões fixadas |
| `python -m pip check` | `No broken requirements found.` |
| `python -m pip install --no-index -r requirements.txt -c requirements-win-py312.lock` no ambiente instalado | Requisitos diretos satisfeitos |
| `python -m alembic upgrade head` no contêiner vazio | Aplicadas 37130ab9234c, 0998e7d57fc1, 08fc7e6cbb4b e c9ecf102ecca, nessa ordem |
| `python -m app.ai.checkpoint` | Tabelas do LangGraph inicializadas |
| `python -m alembic current` e `python -m alembic check` | `c9ecf102ecca (head)` e `No new upgrade operations detected.` |
| `python -m pytest -q -s --tb=short` em cópia sem .env, venv novo | `20 passed in 11.26s` |
| `python -m pytest -q --tb=short` no ambiente original, outro banco descartável | `20 passed in 11.19s` |

A cópia limpa foi criada com `git archive` da origem e recebeu os arquivos de testes e dependências da P00. As durações são observações locais. O teste usa o cliente HTTP em processo.

## Inventário de contratos

Há nove caminhos e treze operações. Apenas `GET /health` fica fora de `/api/v1`. Empresas têm criação, listagem e consulta individual. Sob `/companies/{company_id}`, clientes, produtos e pedidos têm criação e listagem. O assistente recebe POST. Execuções têm listagem e consulta individual.

Com as mesmas dependências, comparamos a origem e a cópia alterada usando configuração sintética e o comando abaixo. O SHA-256 coincidiu nas duas versões, `7f08feb946ed7bacc118387ae7396aaaac7c9add892c745e62aa5d8389f59b96`.

```python
import hashlib
import json
from app.main import app

schema = json.dumps(app.openapi(), sort_keys=True).encode()
print(hashlib.sha256(schema).hexdigest())
```

| Cenário exercitado | Evidência |
|---|---|
| Saúde | HTTP 200 e estado saudável |
| Estoque e produtos | PROD-001 com 100 unidades pela ferramenta e pela listagem |
| Pedidos | Cliente sintético com pedido pendente, duas unidades a 12,50 e total serializado como `"25.00"` |
| Casos negativos | Empresa 2 não encontra os dados da 1 nas ferramentas. Limite 51 é recusado |
| Assistente | HTTP 200, identificadores de conversa e execução, resposta `100 unidades`, execução concluída e checkpoint persistido |
| Entrada inválida | Mensagem vazia gera 422. Conversa inexistente gera 404 |

A igualdade do esquema cobre a descrição pública. Os testes cobrem os exemplos acima, sem validar todas as operações, autenticação, provedor real, recuperação após reinício, downgrade em banco populado ou desempenho. O assistente usa modelo simulado. Em 13/12/2026, a prova retroativa foi dispensada, sem atribuição de nota.
