# ChatAI — Enterprise Agentic AI Engineering Platform

**Roadmap de estudo e implementação | 28 fases | 280 questões abertas | Português**

## Onde retomar

**P04 — Document AI, Data Engineering e RAG.** Em 13/12/2026, João escolheu começar pela primeira fase sem implementação. O [laboratório de ingestão](estudos/P04/IMPLEMENTACAO.md) já identifica empresa, fonte e página. A persistência e o histórico de versões foram entregues em 22/12/2026. Continuar conforme o [progresso](estudos/PROGRESS.md). A P02 e a P03 continuam parciais, com pendências registradas para outra etapa.

**Fluxo de trabalho.** Explicar e demonstrar somente a funcionalidade nova durante a implementação. Evitar revisões e questionários retroativos. João autorizou o commit, push e merge automáticos das entregas do ChatAI em `master`. Após revisar as alterações e validar a suíte, publicar a branch, integrar sem sobrescrever alterações remotas e confirmar o resultado no GitHub. A integração técnica não concede nota nem encerra uma fase parcial.

**Formato das aulas, atualizado em 22/12/2026.** Aula, código comentado e 5 perguntas somente em temas de IA, com avanço a partir de 4 acertos. Banco, API, infraestrutura e demais complementos são implementados direto. Cada passo usa uma branch própria, com PR e merge em `master`. Esta regra prevalece sobre as 10 perguntas citadas abaixo.

### Estado e regras de execução

Objetivo: evoluir ChatAI de chatbot para plataforma de agentes empresariais confiáveis, com autonomia controlada, ferramentas, contexto, execução durável, múltiplos canais, avaliação, observabilidade e escala. Novos projetos entram como `labs/`, `services/` e `apps/` vinculados ao ChatAI. Order Intelligence e ObraMind podem integrar por contratos e adapters, sem alterações em seus repositórios.

### Como ensinar durante cada implementação

Em toda sessão, explicar o trabalho ao João **na conversa, em português**, além de registrar o estudo nos arquivos da fase. Seguir a ordem, os critérios de aceite e as avaliações deste roteiro.

1. **Antes de alterar o código**, indicar a fase, o problema e o comportamento atual. Apresentar os conceitos, definir as siglas e mostrar um exemplo do ChatAI. Explicar a decisão proposta, suas alternativas e limitações.
2. **Durante a implementação**, dividir a mudança em passos pequenos. Mostrar os trechos relevantes com links para os arquivos, comparar o antes e o depois e acompanhar um exemplo desde a entrada até o resultado. Mencionar o código existente apenas no ponto em que a novidade se conecta a ele.
3. **Ao testar**, mostrar o comando, o comportamento esperado e o resultado observado. Explicar o que cada teste demonstra, quais falhas ainda são possíveis e como reproduzir o exercício.
4. **Ao encerrar**, resumir o aprendizado, as dúvidas ou lacunas e o próximo passo. Ao final da fase, avaliar apenas as funcionalidades novas implementadas com João, sem antecipar o gabarito.

### Gate obrigatório de cada fase

1. Auditar código, documentos e testes existentes. Criar branch da fase e preservar contratos da API e a master.
2. **Antes do código**, criar `docs/estudos/Pxx/BASE.md`: teoria em português, nomenclaturas, exemplos, documentação oficial consultada com versão/data, arquitetura, decisões e trade-offs, ameaças, pré-requisitos, critérios de aceite.
3. Implementar a fatia vertical com testes unitários, integração, negativos e E2E/contrato quando aplicáveis. Usar dados sintéticos, mocks explícitos, dependências versionadas e migrations seguras. Não usar credenciais ou dados corporativos reais.
4. Executar testes e registrar comandos, saídas, commit, métricas e limitações em `docs/estudos/Pxx/EVIDENCIAS.md`. Não inventar testes, resultados ou escala. Registrar arquitetura, exemplos, decisões e rollback em `IMPLEMENTACAO.md` e ADRs.
5. **Avaliar somente funcionalidades novas.** Ao iniciar a fase, distinguir o que já existe do que será desenvolvido. Adaptar as 10 perguntas abertas ao que foi implementado e explicado na fase. Em uma funcionalidade parcial, cobrar somente a parte acrescentada. O banco de questões abaixo serve de referência. Substituir perguntas sobre conteúdo anterior por situações concretas da nova entrega. Se a fase só revisar ou validar o que já existia, dispensar a prova.
6. Quando houver prova, atribuir 0, 0,5 ou 1 por resposta. Exigir 8/10 e correção dos conceitos críticos de segurança e confiabilidade. Se necessário, revisar e reaplicar prova equivalente. Aguardar a aprovação antes de avançar.
7. Registrar em `docs/estudos/PROGRESS.md` fase, implementação, testes, documentação, PR ou commit, evidências e bloqueios. Registrar a nota quando houver avaliação ou a dispensa sem nota. A dispensa não elimina os testes técnicos.

### Ordem

P00 primeiro. P01–P08 consolidam fundamentos e runtime. P09–P17 são o núcleo de confiabilidade, segurança, avaliações e escala FDE. P18–P23 ampliam agentes, canais e operações. P24 pode apoiar as outras fases após P00. P25–P27 integram engenharia, negócio e projeto final. Cada fase pode ser subdividida em PRs menores, mantendo o gate. Nenhum deploy pago, compra real, ação em ERP real ou mudança de acesso sem autorização. Os links de referência são pontos de partida; conferir a documentação vigente antes de implementar.

## P00 — Auditoria, baseline e engenharia de software
**Nomenclaturas:** SOLID, Clean Architecture, DDD, ports/adapters, dependency injection, ADR, lockfile, fixtures, migrations, contract tests, CI, Docker, threat model.
**Implementação:** inventariar projeto local/GitHub, dependências e contratos; criar ambiente reproduzível com dados sintéticos; executar suíte e registrar comportamento atual de `/assistant`, estoque e pedidos; corrigir divergências incrementalmente.
**Base:** https://fastapi.tiangolo.com/ · https://docs.pytest.org/ · https://alembic.sqlalchemy.org/ · https://docs.docker.com/
**Aceite:** instalação limpa, migrations em banco descartável, smoke tests, contratos preservados, falhas preexistentes registradas.
**Revisão opcional da P00, sem nota**
1. O que é baseline e como comprová-lo?
2. Por que fixar dependências?
3. O que deve constar em um ADR?
4. Como reproduzir o ambiente em outra máquina?
5. Como testar migrations sem arriscar produção?
6. Teste unitário versus integração: qual diferença?
7. O que é contract testing?
8. Como detectar regressão?
9. Por que usar fixtures sintéticas?
10. Como aplicar ports/adapters sem reescrever o sistema?

## P01 — Fundamentos de ML, DL, NLP e Transformers
**Nomenclaturas:** vetores, produto escalar, probabilidade, classificação, regressão, precision/recall, overfitting, PyTorch, backpropagation, attention, Transformer, tokenização, embeddings, logits, sampling, temperature, top-p, pretraining, SFT, RLHF, DPO.
**Implementação:** laboratório de classificação de intenções, similaridade vetorial, tokenização e inferência; comparar baseline simples com modelo pequeno; documentar generalização e limitações.
**Base:** https://pytorch.org/tutorials/ · https://huggingface.co/learn/llm-course/ · https://scikit-learn.org/stable/
**Aceite:** dataset sintético separado em treino/validação/teste, matriz de confusão, seeds, custo e variabilidade documentados.
**Banco de questões para adaptar à entrega nova**
1. O que é produto escalar?
2. O que é overfitting?
3. Por que separar treino, validação e teste?
4. Quando precision é mais importante que recall?
5. O que é backpropagation?
6. Como attention relaciona tokens?
7. O que é tokenização?
8. O que uma embedding representa?
9. Qual a diferença entre SFT, RLHF e DPO?
10. Por que temperature zero não garante determinismo absoluto?

## P02 — LLM Engineering, gateway e prompt engineering
**Nomenclaturas:** provider adapters, model registry, system instructions, few-shot, prompt templates, versioning, context window, structured outputs, JSON Schema, Pydantic, streaming, token accounting.
**Implementação:** gateway independente de fornecedor, fake determinístico, prompts versionados, saídas tipadas e streaming; manter contrato existente.
**Base:** https://platform.openai.com/docs/ · https://docs.pydantic.dev/ · https://docs.langchain.com/
**Aceite:** schema inválido, timeout, cancelamento, stream parcial, mock, tokens/custo; nenhum segredo em logs.
**Banco de questões para adaptar à entrega nova**
1. System prompt versus mensagem do usuário?
2. O que few-shot resolve?
3. O que é context window?
4. Por que versionar prompts?
5. Structured output garante veracidade?
6. Schema versus validação semântica?
7. Como desacoplar provedor de LLM?
8. Como testar sem gastar tokens?
9. Como tratar streaming interrompido?
10. Como calcular custo por chamada?

## P03 — Tool calling e workflows empresariais
**Nomenclaturas:** function calling, tool registry, read/write tools, allowlist, typed contracts, ports/adapters, error taxonomy, deterministic workflow, validation.
**Implementação:** evoluir ferramentas atuais, registro tipado, autorização por ferramenta e ERP sandbox; modelo solicita, código valida e executa. Separar efeitos externos do raciocínio.
**Base:** https://platform.openai.com/docs/ · https://docs.pydantic.dev/ · https://fastapi.tiangolo.com/
**Aceite:** tool desconhecida, parâmetros inválidos, acesso cruzado, tentativa de SQL arbitrário, erro externo e regressão de leitura.
**Banco de questões para adaptar à entrega nova**
1. Quem executa efetivamente a ferramenta?
2. Tool calling versus resposta textual?
3. Read tools versus write tools?
4. Por que allowlist?
5. Schema versus autorização?
6. Como tratar ferramenta desconhecida?
7. Como impedir SQL arbitrário?
8. Port versus adapter?
9. Como avaliar seleção de ferramentas?
10. Como retornar erros seguros?

## P04 — Document AI, Data Engineering e RAG
**Nomenclaturas:** ETL/ELT, parsing, OCR, chunking, overlap, embeddings, pgvector, metadata, lineage, provenance, deduplication, incremental indexing, versioning.
**Implementação:** pipeline de documentos sintéticos com fonte/página/tenant, hash, ingestão incremental, versões, atualização, exclusão e reindexação; OCR apenas quando necessário.
**Base:** https://github.com/pgvector/pgvector · https://docs.langchain.com/ · https://www.postgresql.org/docs/
**Aceite:** duplicatas, atualização, exclusão, arquivo inválido, scan, isolamento e recuperação rastreável.
**Banco de questões para adaptar à entrega nova**
1. ETL versus ELT?
2. Quando usar OCR?
3. Como escolher chunk size?
4. Para que serve overlap?
5. Por que versionar embeddings?
6. Como deduplicar ingestões?
7. Como excluir dados também do índice?
8. O que é metadata filtering?
9. Como tratar documentos atualizados?
10. Data lineage versus audit log?

## P05 — RAG avançado e retrieval evaluation
**Nomenclaturas:** dense/sparse retrieval, BM25, hybrid search, RRF, reranking, query rewriting, multi-query, parent-child, contextual retrieval, CRAG, Self-RAG, GraphRAG, citations, abstention, Recall@k, MRR, nDCG.
**Implementação:** comparar pgvector e full-text search, fusão e rerank; filtro de acesso antes da recuperação; citações verificáveis; abstention; labs de CRAG/GraphRAG com comparação objetiva.
**Base:** https://github.com/pgvector/pgvector · https://www.postgresql.org/docs/current/textsearch.html · https://docs.langchain.com/
**Aceite:** dataset rotulado, Recall@k/MRR/nDCG, p95, custo, ausência de fonte, isolamento e comparação baseline.
**Banco de questões para adaptar à entrega nova**
1. Dense retrieval versus BM25?
2. Quando combinar buscas?
3. O que RRF combina?
4. Quando reranking compensa?
5. Como query rewriting pode falhar?
6. Como medir Recall@k?
7. O que MRR mede?
8. O que nDCG mede?
9. Como verificar citações?
10. Quando GraphRAG ou CRAG vale a pena?

## P06 — Context Engineering e memória
**Nomenclaturas:** context assembly, token budget, context compression, summarization, prompt caching, short/long-term memory, semantic/episodic/procedural memory, retention, TTL, memory poisoning.
**Implementação:** context builder com prioridades, sumarização rastreável, memória opt-in fictícia, isolamento por tenant, expiração e exclusão. Separar memória conversacional de checkpoint.
**Base:** https://docs.langchain.com/ · https://platform.openai.com/docs/ · https://genai.owasp.org/
**Aceite:** contexto excedido, resumo contraditório, fato crítico, dados sensíveis, memória cruzada, poisoning e deleção.
**Banco de questões para adaptar à entrega nova**
1. Context versus prompt engineering?
2. Como definir token budget?
3. Quando sumarizar?
4. Como preservar fatos críticos?
5. O que é memória episódica?
6. O que é memória semântica?
7. Memória versus checkpoint?
8. Quando cache ajuda?
9. Como mitigar memory poisoning?
10. Como comprovar exclusão de memória?

## P07 — LangChain, LangGraph e Agentic AI
**Nomenclaturas:** StateGraph, nodes, edges, conditional routing, ReAct, planner-executor, prompt chaining, parallelization, evaluator-optimizer, stop conditions, bounded autonomy.
**Implementação:** evoluir grafo existente com rotas RAG, consulta e esclarecimento; planejar de forma limitada; regras críticas determinísticas, diagramas e orçamento de passos.
**Base:** https://docs.langchain.com/ · https://www.anthropic.com/research/building-effective-agents
**Aceite:** rotas, loop bloqueado, falha de tool, paralelismo independente e regressão.
**Banco de questões para adaptar à entrega nova**
1. Agente versus workflow?
2. O que é StateGraph?
3. Como funcionam conditional edges?
4. O que caracteriza ReAct?
5. Quando planner-executor?
6. Quando prompt chaining?
7. Quais tarefas podem executar em paralelo?
8. O que evaluator-optimizer faz?
9. Como impedir loop infinito?
10. Por que regras críticas ficam fora do LLM?

## P08 — Agent Harness e execução durável
**Nomenclaturas:** agent framework, harness, runtime, lifecycle, state, checkpointing, thread_id, replay, event log, cancellation, step/time/cost budgets.
**Implementação:** auditar runtime atual; persistir checkpoints, controlar passos/custo, cancelar e retomar; separar efeitos externos e estado de execução; bloquear retomada concorrente.
**Base:** https://docs.langchain.com/ · https://docs.python.org/3/library/asyncio.html
**Aceite:** restart, replay, falha após checkpoint, concorrência, cancelamento e limite excedido.
**Banco de questões para adaptar à entrega nova**
1. Framework versus harness?
2. Runtime versus modelo?
3. O que persistir no checkpoint?
4. Para que thread_id?
5. Por que replay pode repetir um nó?
6. Como proteger efeitos externos?
7. O que é execution lifecycle?
8. Como limitar custo e passos?
9. Como cancelar de forma segura?
10. Como bloquear duas retomadas simultâneas?

## P09 — Human-in-the-loop e human handoff
**Ponto de retomada:** seguir o [plano de integração da P09](estudos/PROGRESS.md#retomada-da-p09). Preservar as consultas existentes e testar pausa, reinício e decisão sobre a mesma execução.

**Nomenclaturas:** interrupt, Command(resume), approval queue, reviewer identity, maker-checker, expiry, rejection, escalation, handoff, audit trail.
**Implementação:** corrigir tratamento de interrupção no agente principal, aprovação autenticada e persistente, expiração e console de operador; transferir contexto; usar transações fictícias.
**Base:** https://docs.langchain.com/ · https://fastapi.tiangolo.com/
**Aceite:** aprovar/rejeitar/expirar, acesso negado, replay, reinício, duplicidade e transferência.
**Banco de questões para adaptar à entrega nova**
1. HITL versus handoff?
2. Quando usar interrupt?
3. Como retomar com Command?
4. Por que persistir decisão humana?
5. O que é maker-checker?
6. Como tratar aprovação expirada?
7. Como isolar tenants?
8. Por que aprovação duplicada é perigosa?
9. Que contexto entregar ao operador?
10. Como testar retomada após reinício?

## P10 — Transações e confiabilidade distribuída
**Nomenclaturas:** idempotency key, unique constraint, outbox/inbox, at-least-once, deduplication, saga, compensation, reconciliation, optimistic locking, retries, timeout, backoff/jitter, circuit breaker.
**Implementação:** ERP sandbox com pedido fictício; regras fora do LLM, chave lógica estável, outbox/inbox e reconciliação de resultados desconhecidos. Não realizar compras reais.
**Base:** https://microservices.io/patterns/data/transactional-outbox.html · https://www.postgresql.org/docs/ · https://learn.microsoft.com/azure/architecture/patterns/
**Aceite:** falha antes/depois de commit, retry, concorrência, duplicação, timeout ambíguo, compensação e auditoria.
**Banco de questões para adaptar à entrega nova**
1. Checkpointing versus idempotência?
2. Como escolher uma chave estável?
3. Por que usar UNIQUE?
4. O que é outbox?
5. O que é inbox?
6. At-least-once significa exactly-once?
7. Quando usar saga?
8. Quando reconciliar uma transação?
9. O que é jitter?
10. Como circuit breaker protege dependências?

## P11 — MCP e integrações empresariais
**Nomenclaturas:** Model Context Protocol, host/client/server, tools/resources/prompts, capabilities, transport, auth, schemas, interoperability, MCP gateway.
**Implementação:** `services/mcp-erp` com ERP sintético, cliente no ChatAI, discovery, scopes, timeout, auditoria e contratos versionados; verificar especificação vigente.
**Base:** https://modelcontextprotocol.io/
**Aceite:** discovery, contrato, acesso negado, tool inválida, timeout, isolamento e payload não confiável.
**Banco de questões para adaptar à entrega nova**
1. O que MCP padroniza?
2. Host versus client versus server?
3. Tools versus resources e prompts?
4. MCP versus REST?
5. MCP versus function calling?
6. Como negociar capabilities?
7. Como restringir scopes?
8. Como prevenir tool poisoning?
9. Como lidar com timeout?
10. Como versionar contratos?

## P12 — AI Security, safety e identidade
**Nomenclaturas:** AuthN/AuthZ, RBAC/ABAC, least privilege, tenant isolation, prompt injection direta/indireta, exfiltration, PII, secrets, sandboxing, SSRF, policy-as-code, agent identity, red teaming, OWASP.
**Implementação:** threat model, identidade do agente, autorização determinística por ferramenta e tenant, validação, redaction, egress allowlist e auditoria. Testar somente ambiente próprio.
**Base:** https://genai.owasp.org/ · https://owasp.org/ · https://www.nist.gov/itl/ai-risk-management-framework
**Aceite:** suite adversarial de injeção, acesso cruzado, PII, URL maliciosa, escalada e ação financeira não autorizada; nenhum bypass crítico nos casos testados.
**Banco de questões para adaptar à entrega nova**
1. AuthN versus AuthZ?
2. RBAC versus ABAC?
3. O que é least privilege?
4. O que é injeção indireta?
5. Como proteger PII?
6. O que é SSRF?
7. Como isolar execução?
8. Como tratar saída de ferramenta não confiável?
9. O que registrar em auditoria?
10. Por que guardrail probabilístico não substitui autorização?

## P13 — Agent Evals e LLMOps
**Nomenclaturas:** golden dataset, offline/online evals, code-based evaluation, LLM-as-a-judge, human grading, judge calibration, trajectory eval, groundedness, tool accuracy, task success, regression gate, adversarial eval.
**Implementação:** dataset versionado, critérios objetivos, juiz calibrado contra humanos, avaliação de trajetória, CI com regressões e adapter LangSmith/local; chegar a 100+ casos até capstone.
**Base:** https://docs.langchain.com/ · https://platform.openai.com/docs/
**Aceite:** limiares justificados, comparação de versões, custos, falsos positivos/negativos; testes críticos determinísticos.
**Banco de questões para adaptar à entrega nova**
1. Offline versus online evals?
2. O que é golden dataset?
3. Quando evaluator determinístico?
4. Quando LLM-as-a-judge?
5. Como calibrar o juiz?
6. Como medir groundedness?
7. Como medir tool accuracy?
8. O que é trajectory evaluation?
9. Como evitar overfit ao dataset?
10. Como bloquear regressão no CI?

## P14 — Observability, troubleshooting e SRE
**Nomenclaturas:** LangSmith, OpenTelemetry, logs, metrics, traces, spans, correlation ID, SLI/SLO, p50/p95/p99, alerting, RCA, incident response, rollback, redaction.
**Implementação:** instrumentar API/grafo/retrieval/LLM/tools; dashboards de custo/latência/qualidade, runbooks, alertas e incidente sintético com postmortem.
**Base:** https://opentelemetry.io/docs/ · https://docs.langchain.com/ · https://sre.google/books/
**Aceite:** trace ponta a ponta, gargalo injetado, alarme, rollback, regressão e proteção de segredos.
**Banco de questões para adaptar à entrega nova**
1. Logs versus metrics versus traces?
2. Span versus trace?
3. Por que correlation ID?
4. O que p95 significa?
5. SLI versus SLO?
6. Como localizar latência?
7. Como investigar ferramenta errada?
8. Quando fazer rollback?
9. Como transformar incidente em regression case?
10. Como proteger dados em traces?

## P15 — Distributed Systems e mensageria
**Nomenclaturas:** AsyncIO, Redis, Kafka, RabbitMQ, workers, partition, consumer group, ordering, DLQ, backpressure, rate limiting, connection pool, read replicas, replication lag.
**Implementação:** worker para tarefas longas, fila selecionada por ADR, Redis e estado durável; caminho direto para interação; quotas, retries e DLQ.
**Base:** https://kafka.apache.org/documentation/ · https://www.rabbitmq.com/docs · https://redis.io/docs/
**Aceite:** mensagem duplicada, crash, poison message, saturação, perda de conexão e leitura stale.
**Banco de questões para adaptar à entrega nova**
1. Kafka versus RabbitMQ?
2. AsyncIO versus trabalho CPU-bound?
3. O que é backpressure?
4. Quando usar DLQ?
5. Como tratar mensagem duplicada?
6. O que é consumer group?
7. Como funciona ordering por partição?
8. Por que connection pooling?
9. O que é replication lag?
10. Quando evitar fila na interação síncrona?

## P16 — System Design para 4.000 sessões
**Nomenclaturas:** concurrency, RPS/RPM/TPM, autoscaling, stateless API, load balancer, admission control, provider quotas, Little's Law, capacity planning, load/stress/soak tests.
**Implementação:** workloads de 4.000 sessões simuladas com k6/Locust, perfil de tráfego e fake LLM explícitos; medir provedores reais separadamente com orçamento aprovado; dimensionar gargalos e custos.
**Base:** https://grafana.com/docs/k6/latest/ · https://docs.locust.io/ · https://kubernetes.io/docs/
**Aceite:** registrar hardware, workload, sessões, RPS, p95, erros, throughput, saturação e soak; distinguir simulação de produção. Não assumir sucesso antes dos testes.
**Banco de questões para adaptar à entrega nova**
1. Sessão simultânea versus requisição simultânea?
2. Como estimar RPS a partir do comportamento do usuário?
3. Como calcular TPM?
4. Como aplicar Little's Law?
5. Scaling horizontal versus vertical?
6. Por que stateless API?
7. Como limitar quotas do LLM?
8. O que é admission control?
9. Load versus stress versus soak testing?
10. Como comprovar capacidade sem confundir mock com produção?

## P17 — FinOps, model routing e caching
**Nomenclaturas:** cost per task, model routing, token budget, semantic cache, prompt cache, invalidation, batching, fallback, quality-cost frontier, budget alerts.
**Implementação:** roteamento por complexidade, cache com tenant e validade, fallback seguro, dashboards e limite de orçamento; comparar qualidade/latência/custo.
**Base:** https://platform.openai.com/docs/ · https://www.finops.org/framework/ · https://redis.io/docs/
**Aceite:** hit/miss, dado stale, isolamento, fallback, orçamento e comparação de qualidade.
**Banco de questões para adaptar à entrega nova**
1. Quando usar modelo menor?
2. Prompt cache versus semantic cache?
3. Como invalidar cache?
4. Por que separar cache por tenant?
5. Como medir custo por resolução?
6. Quando batching ajuda?
7. Como limitar gasto?
8. Como avaliar fallback?
9. Como detectar queda de qualidade?
10. Como escolher trade-off custo/latência?

## P18 — Multi-agent, Deep Agents e interoperabilidade
**Nomenclaturas:** supervisor, swarm, specialist agents, handoff, delegation, shared state, subagents, skills, planning, A2A, bounded autonomy.
**Implementação:** especialistas estoque, políticas e pedidos, supervisor e handoff tipado; comparar com agente único; labs Deep Agents/A2A se houver justificativa e compatibilidade.
**Base:** https://docs.langchain.com/ · https://a2a-protocol.org/ · https://modelcontextprotocol.io/
**Aceite:** falha de especialista, delegação, loop, disputa de estado, isolamento e comparação com agente único.
**Banco de questões para adaptar à entrega nova**
1. Quando multi-agent vale a pena?
2. Supervisor versus swarm?
3. O que é handoff?
4. Como limitar delegação?
5. Como isolar permissões?
6. Como evitar ciclos?
7. Como compartilhar estado?
8. A2A versus MCP?
9. O que é uma agent skill?
10. Como provar ganho versus agente único?

## P19 — Voice AI e telefonia em tempo real
**Nomenclaturas:** STT, TTS, VAD, turn detection, barge-in, streaming, WebSockets, WebRTC, SIP, jitter, codec, cancellation, WER, time-to-first-audio.
**Implementação:** `services/voice` com adaptadores e simulador, runtime compartilhado, interrupção da reprodução e geração, estado coerente, reconciliação de ações iniciadas e handoff.
**Base:** https://docs.livekit.io/ · https://developer.mozilla.org/en-US/docs/Web/API/WebRTC_API · https://platform.openai.com/docs/
**Aceite:** áudio sintético/consentido, silêncio, interrupção, desconexão, atraso, tool call e métricas WER/latência.
**Banco de questões para adaptar à entrega nova**
1. STT versus TTS?
2. O que VAD detecta?
3. VAD versus turn detection?
4. O que é barge-in?
5. WebSocket versus WebRTC?
6. Qual papel do SIP?
7. Como reduzir latência de áudio?
8. Como atualizar histórico depois de interrupção?
9. Por que não cancelar uma compra automaticamente ao interromper a fala?
10. Como medir WER e tempo até primeiro áudio?

## P20 — Multimodal e canais empresariais
**Nomenclaturas:** vision, OCR, audio, PDF, structured extraction, channel adapters, signed webhooks, deduplication, conversation routing, accessibility.
**Implementação:** adapters simulados para chat, e-mail e voz; extração multimodal de documentos/imagens sintéticos; normalização de eventos e identidade, sem misturar conversas.
**Base:** https://platform.openai.com/docs/ · https://docs.langchain.com/ · https://fastapi.tiangolo.com/
**Aceite:** evento duplicado, webhook inválido, arquivo malformado, canal desconectado, extração sem fonte e isolamento.
**Banco de questões para adaptar à entrega nova**
1. O que é multimodalidade?
2. OCR versus vision?
3. Como validar extração?
4. Por que normalizar eventos?
5. Como autenticar webhooks?
6. Como deduplicar eventos?
7. Como correlacionar conversa?
8. Como isolar canais e tenants?
9. Como tratar arquivo inválido?
10. Como avaliar acessibilidade?

## P21 — Web, mobile e UX operacional
**Nomenclaturas:** React, TypeScript, SSE, WebSocket, streaming UX, event timeline, approval console, accessible UI, RBAC frontend/backend.
**Implementação:** `apps/web` com chat, citações, timeline, aprovação e métricas; mobile opcional na mesma API; segurança no backend.
**Base:** https://react.dev/ · https://developer.mozilla.org/ · https://fastapi.tiangolo.com/
**Aceite:** E2E login, chat, streaming, aprovação, erro, reconexão e acessibilidade; autorização no servidor.
**Banco de questões para adaptar à entrega nova**
1. SSE versus WebSocket?
2. Por que mostrar fontes?
3. Como tratar loading?
4. Como mostrar estado de execução?
5. Como retomar conexão?
6. Por que RBAC no servidor?
7. Como testar E2E?
8. Como apresentar falha de tool?
9. Como evitar vazamento na UI?
10. O que é acessibilidade?

## P22 — Cloud, DevOps, MLOps e GenAIOps
**Nomenclaturas:** Docker, Kubernetes, Terraform/IaC, CI/CD, environments, secrets, feature flags, canary, blue-green, rollback, versioning, drift, backup/restore.
**Implementação:** ambientes local/staging, IaC de referência, CI com testes/evals/scans/migrations; runbook backup/restore. Deploy pago somente autorizado.
**Base:** https://docs.docker.com/ · https://kubernetes.io/docs/ · https://docs.github.com/actions · https://developer.hashicorp.com/terraform/docs
**Aceite:** pipeline, rollback, restore, secret scan, health checks, smoke e gates.
**Banco de questões para adaptar à entrega nova**
1. MLOps versus LLMOps?
2. O que é IaC?
3. Canary versus blue-green?
4. Por que ambientes separados?
5. Como gerir secrets?
6. Como versionar modelos, dados e prompts?
7. O que é drift?
8. Como testar restore?
9. Como migrar sem downtime?
10. Como usar feature flags?

## P23 — Fine-tuning e modelos locais
**Nomenclaturas:** SFT, LoRA, QLoRA, PEFT, quantization, distillation, inference serving, vLLM, data quality, evaluation leakage, GPU trade-offs.
**Implementação:** lab isolado com modelo aberto pequeno e dados sintéticos/licenciados; comparar prompting, RAG e ajuste; não contratar GPU sem autorização.
**Base:** https://huggingface.co/docs/peft/ · https://docs.vllm.ai/ · https://pytorch.org/tutorials/
**Aceite:** split, baseline, qualidade/custo, licença, memória e leakage.
**Banco de questões para adaptar à entrega nova**
1. RAG versus fine-tuning?
2. O que é SFT?
3. Como LoRA funciona?
4. O que QLoRA acrescenta?
5. O que é quantização?
6. Quando usar distillation?
7. O que é data leakage?
8. Como escolher dataset?
9. Como medir ganho?
10. Quando preferir modelo local?

## P24 — Agentic Software Engineering e Codex
**Nomenclaturas:** spec-driven development, AGENTS.md, skills, architect/developer/QA/security/reviewer, orchestrator, worktrees, PR, CI gates, human review.
**Implementação:** playbook de agentes de desenvolvimento com escopos, specs, branches, tarefas pequenas e revisão independente. Não confundir com agentes do produto; bloquear merge inseguro.
**Base:** https://docs.github.com/actions · https://developers.openai.com/codex/ · https://docs.langchain.com/
**Aceite:** tarefa piloto com spec, PR, testes, revisão, rejeição de mudança insegura e autoria documentada.
**Banco de questões para adaptar à entrega nova**
1. Spec-driven versus prompt avulso?
2. O que vai em AGENTS.md?
3. O que é skill?
4. Como dividir papéis?
5. Por que revisão independente?
6. Como evitar conflito de branches?
7. Como verificar código gerado?
8. Quando bloquear merge?
9. Como limitar permissões?
10. Como medir produtividade sem sacrificar qualidade?

## P25 — Enterprise governance e FDE
**Nomenclaturas:** discovery, process mapping, stakeholder management, acceptance criteria, pilot, phased delivery, RACI, LGPD, retention, auditability, SLA/SLO, change management.
**Implementação:** simular cliente industrial/financeiro fictício, processo, riscos, integração, permissões, métricas, piloto e handoff; documentação de implantação.
**Base:** https://www.nist.gov/itl/ai-risk-management-framework · https://www.gov.br/anpd/pt-br · https://sre.google/books/
**Aceite:** cenários de aceite, revisão de acesso, exclusão, auditoria, incidente tabletop e demo fictícia.
**Banco de questões para adaptar à entrega nova**
1. Como conduzir discovery?
2. O que é RACI?
3. SLA versus SLO?
4. Como definir aceite?
5. Como reduzir escopo preservando valor?
6. Como lidar com dados pessoais?
7. Como comprovar auditoria?
8. Quando usar phased delivery?
9. Como realizar handoff operacional?
10. Como comunicar risco ao cliente?

## P26 — Business value, ROI e operação
**Nomenclaturas:** baseline, AHT, FCR, CSAT, containment, autonomous resolution rate, TCO, P&L, ROI, payback, cost per resolution, realized savings.
**Implementação:** dashboard antes/depois com dados sintéticos rotulados; medir tempo, qualidade, tokens, infra, ferramentas e revisão humana; separar produtividade de economia realizada.
**Base:** https://www.finops.org/framework/ · https://sre.google/books/
**Aceite:** fórmulas, sensibilidade, custos completos, qualidade mínima, dados ausentes e separação simulação/realidade.
**Banco de questões para adaptar à entrega nova**
1. O que é baseline?
2. Como calcular ROI?
3. ROI versus payback?
4. O que é TCO?
5. O que é P&L?
6. AHT versus FCR?
7. Como medir containment?
8. Como calcular custo por resolução?
9. Produtividade versus economia realizada?
10. Como evitar dupla contagem de benefícios?

## P27 — Capstone: Enterprise Agentic AI Platform
**Nomenclaturas:** end-to-end architecture, AI Systems Engineering, harness, context, RAG, MCP, secure tools, HITL, durable execution, idempotency, evals, observability, multichannel, resilience.
**Implementação:** demonstrar consulta, proposta de compra fictícia, validação, aprovação, execução sandbox, auditoria e recuperação; chat/voz, dashboard, handoff; adapters opcionais para outros projetos sem modificar repositórios externos.
**Base:** revisar referências e ADRs P00–P26.
**Aceite:** E2E, 100+ evals versionadas, red team, tentativa documentada de carga de 4.000 sessões simuladas com perfil explícito, incident drill, rollback, demo e relatório honesto de limitações. Não declarar capacidade se o teste falhar.
**Banco de questões para adaptar à entrega nova**
1. Desenhe arquitetura ponta a ponta.
2. Onde context engineering entra?
3. Como escolher workflow versus agente?
4. Como autorizar ação?
5. Como impedir compra duplicada?
6. Como retomar após crash?
7. Como avaliar trajetória e resultado?
8. Como diagnosticar p95 alto?
9. Como dimensionar 4.000 sessões?
10. Como comprovar valor e limites do projeto?

## Prompt inicial para Codex

Leia este roadmap, `docs/estudos/PROGRESS.md` e os documentos da fase. Confira o que mudou desde o último registro. Retome a entrega indicada em PROGRESS.md. Preserve pendências anteriores sem reabrir aulas já dadas. Reutilize implementações válidas e trabalhe apenas nas lacunas. Siga as regras de cada fase acima, incluindo BASE.md antes do código, branch separada, testes reais, evidências e avaliação apenas das novas funcionalidades. Ao encerrar a sessão, registre o que mudou, o que falta e a próxima ação em PROGRESS.md. Quando houver avaliação, aguarde a aprovação pessoal. Siga o fluxo de integração autorizado acima e use somente dados sintéticos e recursos autorizados.
