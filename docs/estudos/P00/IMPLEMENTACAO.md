# P00 · Laboratório reproduzível

Leia a [base conceitual](BASE.md), acompanhe as [evidências](EVIDENCIAS.md) e consulte a [decisão sobre isolamento](ADR-001.md). Execute os comandos na raiz do repositório, em PowerShell, com Docker Desktop em modo Linux. Use um diretório novo para o ambiente virtual.

```powershell
$lab = Join-Path $env:TEMP ("chatai-" + [guid]::NewGuid())
py -3.12 -m venv $lab
$python = Join-Path $lab 'Scripts\python.exe'
& $python -m pip install -r requirements-win-py312.lock
& $python -m pip check
docker version
& $python -m pytest -q -s
```

O arquivo de versões foi validado no Windows x64 com Python 3.12.6. A primeira execução pode baixar pacotes e a imagem. Os testes dispensam arquivo `.env`, chave real e Compose. Não rode migrations manualmente contra seu banco de desenvolvimento para este exercício.

## O que mudou e por quê

1. **Instalação.** O ambiente antigo já tinha bibliotecas ausentes de [requirements.txt](../../../requirements.txt). Declaramos OpenAI, LangGraph e o adaptador de checkpoints PostgreSQL. O [arquivo de versões](../../../requirements-win-py312.lock) registra também as dependências transitivas do ambiente testado. Ao atualizar pacotes, validar em ambiente limpo e revisar o arquivo. Ele não contém hashes dos pacotes.
2. **Descoberta.** [pytest.ini](../../../pytest.ini) direciona a coleta padrão a `tests/`. O laboratório manual em `scripts/test_hitl.py` fica separado.
3. **Banco.** Em [conftest.py](../../../tests/conftest.py), a fixture de sessão cria um contêiner a partir de um digest fixo, com senha aleatória e porta dinâmica em loopback. Aplica Alembic, inicializa o armazenamento do LangGraph e confere o esquema. A limpeza usa somente o ID retornado pelo Docker. Se o processo for encerrado à força, confira esse ID antes de remover o contêiner remanescente.
4. **Isolamento.** Cada teste de integração abre uma transação externa. Com `create_savepoint`, os commits da aplicação liberam pontos de salvamento dentro dela. O rollback final desfaz os dados de negócio. O gravador de checkpoints usa outra conexão, portanto seus dados podem sobreviver entre testes até o descarte do contêiner. A consulta do teste filtra pela execução específica.
5. **Cenário.** Antes, o teste procurava um produto que alguém precisava cadastrar. Agora a fixture `inventory` prepara duas empresas, um cliente, um produto e um pedido. O saldo 100 é uma condição inicial do cenário. O pedido já cadastrado não exercita baixa de estoque.
6. **Contrato.** Em [test_baseline.py](../../../tests/test_baseline.py), a substituição de `get_db` fornece a sessão isolada à rota. A primeira resposta simulada solicita estoque. Na segunda chamada, a simulação lê o resultado da ferramenta e monta a resposta. Se a quantidade estiver incorreta, a asserção falha. O grafo, a serialização HTTP e o PostgreSQL são reais.

## Experimentos guiados

```powershell
& $python -m pytest -q tests/test_execution_transitions.py tests/test_hitl_v1.py tests/test_health.py
& $python -m pytest -q -s tests/test_ai_tools.py
& $python -m pytest -q -s tests/test_baseline.py
```

O primeiro grupo funciona sem Docker. No segundo, localize o saldo inicial e a asserção. No terceiro, acompanhe o identificador da chamada da ferramenta até o resultado, depois procure o identificador de execução. Eles têm funções diferentes. Tente prever qual teste falharia se a consulta ignorasse a empresa.

## Reversão

Não houve alteração de rota, código de produção ou migration. Para desfazer a implementação em uma branch de trabalho, reverta o commit `ecaecbb` com Git e revise os documentos dependentes. Isso também restaura a antiga dependência de dados locais. O ambiente virtual do laboratório pode ser descartado separadamente. Nenhum volume de desenvolvimento precisa ser removido.
