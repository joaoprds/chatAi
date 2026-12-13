# Progresso do ChatAI

Atualizado em 13/12/2026. [Roadmap e avaliações](../ROADMAP-AGENTIC-AI.md) · Código analisado em `master` no commit `a2135d5`.

## Próxima sessão

**P00 encerrada sem prova retroativa e sem nota.** Em 13/12/2026, João definiu que as perguntas devem tratar somente das funcionalidades novas. A implementação `ecaecbb` e a documentação `b6ed785` estão na branch `codex/p00-baseline`. Os 20 testes passaram em dois ambientes. Consulte os [conceitos](P00/BASE.md), o [laboratório](P00/IMPLEMENTACAO.md) e os [resultados](P00/EVIDENCIAS.md).

**P02 em andamento — aula 2, prompts versionados.** Na branch local `codex/p02-llm-gateway`, o gateway de `11ee9c2` agora recebe instruções versionadas por execução em `a5480dc`. A v1 preserva o padrão. A v2 é experimental. Os 47 testes passaram. [Conceitos](P02/BASE.md) · [Laboratório](P02/IMPLEMENTACAO.md) · [Evidências](P02/EVIDENCIAS.md) · [Decisão sobre versões](P02/ADR-002.md).

**Próxima entrega.** Saídas estruturadas de negócio com JSON Schema e Pydantic. Preservar o contrato público e testar saídas inválidas. Avaliar as novidades ao final da fase. A comparação de qualidade da v2 ainda exige um modelo real e casos inéditos. Sem nota nesta etapa.

**Nas fases parcialmente implementadas**, avaliar apenas a parte adicionada. Por exemplo, na [P09](#retomada-da-p09), o protótipo de aprovação já existe. As perguntas poderão abordar como a nova integração retoma a execução após uma decisão.

## Inventário por fase

| Fase | O que encontramos | O que falta |
|---|---|---|
| P00 | FastAPI, serviços, repositórios, modelos, quatro migrations Alembic, Compose e pytest. API de empresas, clientes, produtos e pedidos. | Instalação, dados sintéticos, migrations e contratos exercitados. Prova retroativa dispensada. |
| P01 | Laboratório offline com 104 exemplos, tokenização, cosseno, regras, modelo linear e matriz de confusão. | Laboratório concluído em `39308e2`. Sem avaliação retroativa, por orientação de João. |
| P02 | Gateway, adaptador OpenAI, simulador determinístico, contrato interno tipado e tratamento de timeout. Prompts v1 e v2 com hash no checkpoint. | Saídas estruturadas de negócio, streaming, cancelamento, tokens e custo. |
| P03 | Consultas `get_product_stock` e `get_customer_orders` com entradas tipadas. | Registro de ferramentas, autorização por ação, testes negativos e ERP simulado. |
| P04–P05 | Sem pipeline RAG identificado. | Ingestão, recuperação com isolamento, citações e avaliação de busca. |
| P06 | Conversas e mensagens persistidas. O agente recupera até 20 mensagens. | Orçamento de contexto, resumos, consentimento, expiração, exclusão e testes de isolamento. |
| P07 | LangGraph com nós de agente e ferramentas, roteamento e limite de recursão de 15. | Rotas de esclarecimento e RAG, regras determinísticas e testes dos limites. |
| P08 | Execuções com `thread_id`, consulta pela API, transições validadas e `PostgresSaver` configurado. | Provar recuperação após reinício, controlar custo, cancelamento e retomadas concorrentes. |
| P09 | Protótipo separado com pausa, aprovação e rejeição testadas em memória. | Integrar ao agente, persistir a decisão, autenticar o operador e implementar expiração, console e transferência de contexto. |
| P10 | Máquina de estados e transações locais. | Idempotência, outbox/inbox e reconciliação no ERP simulado. |
| P11 | Sem serviço MCP identificado. | Criar servidor e cliente para o ERP sintético. |
| P12 | Consultas recebem o identificador da empresa. | Vincular identidade e permissões à empresa, validar ferramentas e testar acesso cruzado. |
| P13 | Testes funcionais iniciais. | Criar conjunto de avaliações do agente, métricas e regressões em CI. |
| P14 | Registro de execuções e erros. | Instrumentar chamadas, medir qualidade, custo e latência, configurar alertas e procedimentos de incidente. |
| P15–P17 | Sem validação de escala identificada. | Filas, workers, testes de carga, custos, roteamento e cache. A meta de 4.000 sessões continua sem medição. |
| P18–P21 | API de assistente disponível como base. | Especialistas, voz, canais multimodais, interfaces e console operacional. |
| P22–P24 | Compose local e roteiro de estudos. | Entrega automatizada, recuperação, laboratório de modelos locais e práticas de desenvolvimento com agentes. |
| P25–P27 | Cenários de estoque e pedidos disponíveis. | Governança, piloto, medição de valor e demonstração integrada com recuperação de falhas. |

## Retomada da P09

O [grafo de aprovação](../../app/ai/hitl/graph.py) simula uma ação. Os [testes](../../tests/test_hitl_v1.py) usam `InMemorySaver`. No [agente principal](../../app/ai/agent.py), um resultado com `__interrupt__` gera exceção. A [API de execuções](../../app/api/agent_executions.py) permite listar e consultar. Ainda falta receber a decisão.

- [ ] Começar com um teste de integração de cancelamento fictício. O agente deve propor a ação e pausar antes de qualquer efeito. Consultas de estoque e pedidos devem continuar funcionando sem aprovação.
- [ ] Definir como o assistente informa a pendência preservando os campos atuais de `AssistantResponse`. Persistir a proposta e passar de `running` para `waiting_approval` conforme as [transições existentes](../../app/domain/execution_transitions.py).
- [ ] Receber a decisão autenticada, verificar empresa, permissão, validade e proposta original. Registrar quem decidiu e quando. Recuperar o mesmo `execution_id` e `thread_id` e retomar com `Command(resume=...)`.
- [ ] Na aprovação, voltar a `running` e concluir a simulação uma única vez. Na rejeição, encerrar em `rejected` sem efeito. Definir o tratamento de expiração e falhas.
- [ ] Testar reinício entre pausa e decisão com PostgreSQL, duplicidade, concorrência, expiração e acesso por outra empresa. Conferir a consistência entre checkpoint, execução e histórico.
- [ ] Completar o console e a transferência para atendimento humano conforme os critérios da P09.

## Histórico anterior à correção da P00

Em 10/12/2026, no ambiente virtual local, executamos a suíte com o tempo de conexão limitado a dois segundos.

```powershell
$env:PGCONNECT_TIMEOUT = '2'
.\.venv\Scripts\python.exe -m pytest tests -q --tb=no
```

**14 passaram e 1 falhou.** Passaram os testes de saúde da API, transições e aprovação em memória. O teste isolado [test_get_product_stock](../../tests/test_ai_tools.py) confirmou `ConnectionTimeout` em `localhost:5432`. Ele espera empresa 1, SKU `PROD-001` e estoque 100. A P00 passou a preparar esse cenário e validou a consulta. A recuperação após reinício e a integração com o provedor real continuam fora dessa validação.
