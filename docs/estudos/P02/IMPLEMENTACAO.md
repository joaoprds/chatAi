# P02 · LLM Gateway no ChatAI

## 1. Leia o contrato antes do adaptador

Abra [gateway.py](../../../app/ai/gateway.py). A assinatura é a parte que as implementações precisam compartilhar.

```python
class LLMGateway(Protocol):
    def generate(self, request: GenerateRequest) -> Answer | ToolTurn: ...
```

A barra vertical indica duas possibilidades de retorno. O protocolo define a forma esperada para análise estática. A validação em execução vem dos modelos Pydantic. Uma implementação pode satisfazer o protocolo sem herdar dele.

| Tipo | Papel |
|---|---|
| `GenerateRequest` | Instruções, sequência de mensagens e ferramentas disponíveis |
| `Answer` | Texto final com pelo menos um caractere não branco |
| `ToolTurn` | Uma ou mais chamadas propostas e informação de continuação |
| `ToolCall` | Nome, identificador e argumentos em formato de texto |
| `ToolResult` | Resultado associado ao identificador original |

## 2. Localize a mudança no grafo

Antes, o nó chamava `client.responses.create` e filtrava `response.output`. Agora [agent_node](../../../app/ai/graph.py) recebe uma implementação pelo contexto.

```python
gateway = runtime.context["gateway"]
request = GenerateRequest(
    instructions=INSTRUCTIONS,
    messages=state["input_items"],
    tools=tools,
)
reply = gateway.generate(request)
if isinstance(reply, Answer):
    return {"answer": reply.text, "pending_calls": []}
```

Quando a resposta é `ToolTurn`, o nó guarda a rodada em dicionários serializáveis. O executor existente valida os argumentos e consulta a empresa da execução. O resultado de cada ferramenta carrega o mesmo `call_id`. A próxima chamada usa o histórico ampliado. O limite de cinco rodadas continua em vigor.

## 3. Siga a implementação escolhida

[run_agent](../../../app/ai/agent.py) aceita `gateway` como argumento opcional nomeado. A API pública não oferece essa escolha ao cliente HTTP. Sem injeção explícita, [get_gateway](../../../app/ai/client.py) cria sob demanda um [OpenAIGateway](../../../app/ai/openai_gateway.py) e reutiliza o cliente. A configuração é lida na inicialização do processo. Reinicie após mudanças no ambiente.

O adaptador formata as ferramentas como funções estritas, converte resultados em `function_call_output` e reconstrói a sequência anterior com todos os itens devolvidos pelo SDK. Respostas incompletas, texto vazio ou identificadores duplicados falham de forma controlada. O executor continua validando o JSON de cada ferramenta. Um timeout vira `GatewayTimeout`. A execução registra a classe do erro e a API conserva a resposta genérica HTTP 502.

## 4. Experimente sem rede

Na raiz e com o ambiente da P00 instalado, abra `.\.venv\Scripts\python.exe` e execute o trecho. Este exemplo usa somente o contrato e o [simulador](../../../app/ai/fake_gateway.py), sem iniciar a API.

```python
from app.ai.fake_gateway import FakeGateway
from app.ai.gateway import Answer, GenerateRequest, Message

gateway = FakeGateway([Answer(text="Olá, João!")])
request = GenerateRequest(
    instructions="Responda em português.",
    messages=[Message(role="user", content="Bom dia")],
    tools=[],
)
print(gateway.generate(request).text)
print(len(gateway.requests))
```

O resultado esperado é `Olá, João!` e uma requisição registrada. A frase foi programada no simulador. Uma segunda chamada sem resposta disponível gera `GatewayError`, sem recorrer ao fornecedor.

Para acompanhar uma rodada com duas ferramentas, veja [test_graph_correlates_multiple_calls](../../../tests/test_gateway.py) e execute os comandos abaixo.

```powershell
.\.venv\Scripts\python -m pytest tests/test_gateway.py -q
.\.venv\Scripts\python -m pytest tests/test_baseline.py -q
```

O primeiro comando usa simulações em memória. O segundo exige Docker e exercita o banco descartável. Consulte [evidências](EVIDENCIAS.md) e a [decisão arquitetural](ADR-001.md).

## Reversão

Com a aplicação sem execuções em andamento, reverter o commit `11ee9c2` na branch de trabalho e executar a suíte da versão anterior. Não há migration para desfazer. A mudança interna na representação de rodadas de ferramentas exige cuidado com checkpoints gravados em outra versão. Consulte o [ADR](ADR-001.md) antes de tentar retomar execuções antigas.

## Aula 2 · Do texto fixo ao prompt versionado

Antes desta aula, o próprio grafo continha `INSTRUCTIONS`. O [registro local](../../../app/ai/prompts/__init__.py) agora fornece o texto ao agente. A [v1](../../../app/ai/prompts/v1.txt) preserva o conteúdo anterior. A [v2](../../../app/ai/prompts/v2.txt) acrescenta regras de esclarecimento e exemplos. A [decisão de arquitetura](ADR-002.md) explica por que preservamos as duas.

### 1. Compare duas versões sem enviar uma mensagem

Na raiz, abra `.\.venv\Scripts\python.exe`. O trecho abaixo mostra o tamanho em caracteres, um prefixo do hash e as linhas que mudaram. Ele funciona sem chave, banco ou chamadas externas.

```python
from difflib import unified_diff
from app.ai.prompts import get_prompt

old, new = get_prompt("v1"), get_prompt("v2")
for prompt in (old, new):
    print(prompt.version, len(prompt.instructions), prompt.digest[:12])

print("".join(unified_diff(
    old.instructions.splitlines(keepends=True),
    new.instructions.splitlines(keepends=True),
    fromfile="v1", tofile="v2",
)))
```

Observe o par “Tem em estoque?” e “Tem CX-83 em estoque?”. Os exemplos isolam a presença do código. No primeiro, esperamos uma pergunta de esclarecimento. No segundo, esperamos uma proposta de consulta com o código recebido. O simulador permite observar as instruções enviadas, mas uma resposta programada não mede o entendimento do modelo.

### 2. Acompanhe uma execução

1. [Settings](../../../app/core/config.py) lê `ASSISTANT_PROMPT_VERSION` quando a aplicação inicia. O padrão é `v1`. Uma versão desconhecida é rejeitada na validação.
2. [run_agent](../../../app/ai/agent.py) resolve o texto antes de gravar a conversa. Copia `prompt.version` e `prompt.digest` para `prompt_version` e `prompt_sha256` no [estado](../../../app/ai/state.py).
3. [agent_node](../../../app/ai/graph.py) recupera a versão do estado a cada rodada. Ele confere o hash e preenche `GenerateRequest.instructions`. A frase do usuário permanece em `messages`, inclusive quando contém chaves de formatação ou pede mudança de versão.
4. O gateway transmite as instruções. Se uma ferramenta for chamada, a segunda geração reutiliza a identidade da primeira. O teste de integração relê essa identidade diretamente no checkpoint do PostgreSQL.

### 3. Selecione e reverta sem editar o código

Em um terminal de desenvolvimento, antes de iniciar o servidor, defina `$env:ASSISTANT_PROMPT_VERSION = "v2"`. Para reverter, defina `$env:ASSISTANT_PROMPT_VERSION = "v1"` e reinicie o servidor. Uma variável de processo tem precedência sobre o arquivo `.env`. A alteração vale para novas execuções. Não há migration. O laboratório não mudou o arquivo `.env`.

Para exercitar a troca com banco temporário e modelo simulado, execute o comando abaixo com Docker em funcionamento.

```powershell
.\.venv\Scripts\python -m pytest tests/test_prompts.py -q
```

### 4. Publique uma futura versão

Crie um novo arquivo em `app/ai/prompts`, mantenha os anteriores e descreva a hipótese da mudança. Calcule o hash do texto carregado, inclua a versão em `PromptVersion` e em `_DIGESTS`, atualize os testes e compare a nova versão com a referência. A entrega precisa incluir os arquivos de texto.

```python
from hashlib import sha256
from pathlib import Path

text = Path("app/ai/prompts/v2.txt").read_text(encoding="utf-8")
print(sha256(text.encode("utf-8")).hexdigest())
```
