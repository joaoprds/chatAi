# Progresso do ChatAI

Atualizado em 22/12/2026. [Roadmap e avaliações](../ROADMAP-AGENTIC-AI.md) · Código analisado em `master` no commit `a2135d5`.

## Próxima sessão

**P04 em andamento.** A primeira entrega, `a314e10`, importa documentos sintéticos em memória. Consulte [implementação](P04/IMPLEMENTACAO.md) e [evidências](P04/EVIDENCIAS.md). A segunda, `d00943d`, persiste documentos, versões e trechos no PostgreSQL. As perguntas da aula 2 foram encerradas por orientação de João, porque o tema é complementar. A primeira rodada teve 2 de 5, sem efeito sobre o avanço. A exclusão remove o documento com todo o histórico. A API permite importar, consultar e excluir documentos, com limite de 1 MB e ainda sem autenticação. A aula 3 acrescentou embeddings e busca vetorial. Avaliação em 22/12/2026: 4 de 5, aprovada. A importação já indexa o documento. A aula 4 ligou a busca ao assistente com o prompt v3 e fontes conferidas. Avaliação: 5 perguntas aplicadas, aguardando respostas. Próxima entrega: P05, medir a qualidade da busca com um conjunto rotulado.

**P02 e P03 parciais.** O gateway e o versionamento foram criados em `11ee9c2` e `a5480dc`. A integração direta com o modelo e as ferramentas de consulta já existiam em `a2135d5`. As pendências dessas fases ficam no inventário. Sem prova retroativa, nota ou conclusão presumida.

**Rotina autorizada.** Ensinar apenas a nova entrega. Após revisar e testar, fazer commit, push e merge em `master` e conferir o remoto. Usar a avaliação pessoal apenas para conteúdos novos ao final da fase.

## Inventário por fase

| Fase | O que encontramos | O que falta |
|---|---|---|
| P00 | FastAPI, serviços, repositórios, modelos, quatro migrations Alembic, Compose e pytest. API de empresas, clientes, produtos e pedidos. | Instalação, dados sintéticos, migrations e contratos exercitados. Prova retroativa dispensada. |
| P01 | Laboratório offline com 104 exemplos, tokenização, cosseno, regras, modelo linear e matriz de confusão. | Laboratório concluído em `39308e2`. Sem avaliação retroativa, por orientação de João. |
| P02 | Gateway, adaptador OpenAI, simulador determinístico, contrato interno tipado e tratamento de timeout. Prompts v1, v2 e v3 com hash no checkpoint. | Saídas estruturadas de negócio, streaming, cancelamento, tokens e custo. |
| P03 | Consultas `get_product_stock` e `get_customer_orders` com entradas tipadas. | Registro de ferramentas, autorização por ação, testes negativos e ERP simulado. |
| P04 | Laboratório local de ingestão. Documentos, versões e trechos persistidos por empresa, com bloqueio de importações simultâneas, API e exclusão. Embeddings, busca vetorial e assistente que cita fontes. | Validação com modelo real e documentos digitalizados. |
| P05 | Ainda não iniciada. | Busca híbrida, isolamento na recuperação, citações e avaliação. |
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
