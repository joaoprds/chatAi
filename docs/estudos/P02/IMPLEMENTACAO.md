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
