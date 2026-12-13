# P00 · Como saber se o ChatAI continua funcionando?

Imagine que João pergunta “Quantas unidades de PROD-001 temos?”. Hoje a ferramenta consulta o estoque. Amanhã vamos acrescentar aprovação humana. Se uma consulta simples passar a exigir aprovação ou devolver o saldo de outra empresa, teremos uma regressão. Para percebê-la, precisamos registrar o comportamento atual em condições que outra pessoa consiga repetir.

## Siga a pergunta pelo código

1. **Entrada HTTP.** Em [assistant.py](../../../app/api/assistant.py), FastAPI recebe `POST /api/v1/companies/{company_id}/assistant`. Pydantic valida `message` e o identificador opcional da conversa. `Depends(get_db)` pede uma sessão de banco. Isso é injeção de dependência. A rota declara o recurso e o framework o fornece e encerra.
2. **Coordenação.** [run_agent](../../../app/ai/agent.py) cria ou recupera a conversa da empresa, lê até 20 mensagens, salva a pergunta e registra uma execução. Uma conversa pode ter várias execuções. Cada execução tem seu próprio `thread_id` para localizar o estado do grafo.
3. **Decisão.** Em [graph.py](../../../app/ai/graph.py), o modelo pode responder ou solicitar uma ferramenta. O grafo alterna entre modelo e ferramentas, com até cinco rodadas de ferramentas. O modelo propõe nome e argumentos. O Python valida o JSON e seleciona a função permitida.
4. **Dado de negócio.** [tools.py](../../../app/ai/tools.py) filtra por empresa e SKU (código de produto). Para pedidos, verifica cliente e empresa e carrega os itens. O saldo vem do PostgreSQL. O modelo recebe o resultado para formular a resposta.
5. **Saída.** A aplicação salva a resposta, conclui a execução e devolve `conversation_id`, `execution_id` e `answer`. O histórico serve ao diálogo. O checkpoint guarda o estado do processamento. A tabela de execuções permite consultar o andamento.
6. **Limite atual.** O protótipo de aprovação pausa em memória nos testes. No fluxo principal uma interrupção ainda gera erro. Essa integração pertence à P09.

## Como ler a arquitetura existente

**DDD** (Domain-Driven Design) começa pela linguagem do negócio. Pedido, item e estoque representam conceitos diferentes. A regra que impede reabrir uma execução concluída está em [execution_transitions.py](../../../app/domain/execution_transitions.py) e pode ser testada sem HTTP. Ter pastas de domínio por si só não comprova adoção completa de DDD.

**Clean Architecture** procura manter regras independentes de detalhes externos. Aqui há rotas, serviços, repositórios e modelos, mas as ferramentas ainda consultam SQLAlchemy diretamente. Uma porta é o contrato de uma operação como consultar saldo por empresa e SKU. Um adaptador implementa essa operação com PostgreSQL. Podemos introduzir a porta quando precisarmos de outro fornecedor, preservando a resposta pública.

| Princípio SOLID | Pergunta prática |
|---|---|
| Responsabilidade única | Mudar o formato HTTP deveria alterar a regra de transição? |
| Aberto/fechado | Consigo incluir outra ferramenta sem espalhar condicionais? |
| Substituição de Liskov | Um adaptador alternativo respeita o mesmo comportamento para SKU ausente? |
| Segregação de interfaces | A consulta precisa receber permissão de escrita? |
| Inversão de dependência | A regra pode depender de uma operação de consulta em vez de conhecer o driver? |

## O laboratório

Pré-requisitos do exercício em Windows x64 são Python 3.12, Git, Docker com contêineres Linux e acesso inicial aos pacotes e à imagem. Execute na raiz. Consulte [instruções](IMPLEMENTACAO.md) e [resultados](EVIDENCIAS.md).

- **Baseline** reúne revisão do código, ambiente, entradas, comandos, saídas e limitações. Compare duas execuções com os mesmos dados. Investigue diferenças antes de atualizar o resultado esperado.
- **Dependências** diretas são escolhidas pelo projeto. As transitivas vêm com elas. Um arquivo de versões fixas reduz variações. Ainda importam plataforma, versão do Python e origem dos pacotes. Uma atualização deliberada exige repetir a suíte.
- **Docker** inicia um processo isolado a partir de uma imagem. O Compose de desenvolvimento mantém um volume permanente. Para o laboratório escolhemos um PostgreSQL temporário separado. Isso custa tempo de inicialização e evita depender de registros antigos.
- **Migration** é uma alteração versionada no esquema. Alembic aplica a cadeia até a revisão mais recente. Criar tabelas diretamente pelo ORM esconderia uma migration ausente. LangGraph instala suas próprias tabelas separadamente.
- **Fixture** prepara um cenário controlado. Exemplo com saldo 100 e pedido de duas unidades a 12,50. A consulta de pedidos deve devolver 25,00. Consultar a empresa errada deve ocultar os dados.
- **Testes** respondem a perguntas diferentes. Um unitário verifica uma transição isolada. Uma integração executa SQL real. Um contrato verifica campos, tipos, erros e significado da resposta. Um smoke test faz uma verificação rápida. O sucesso de `/health` sozinho não comprova conexão com o banco.
- **CI** (integração contínua) executa verificações em cada mudança. O procedimento local fornece os comandos para uma futura execução automatizada. Registrar o resultado local separadamente.
- **ADR** registra uma decisão arquitetural, contexto, alternativas, consequências e condições para revisão. Exemplo nesta fase é a escolha de PostgreSQL real com modelo simulado.

## Riscos e critérios de aceite

O modelo de ameaças identifica ativos, fronteiras de confiança e falhas plausíveis. Proteger dados entre empresas, chaves e o banco de desenvolvimento. Usar dados fictícios, restringir a porta ao computador local, evitar chamadas pagas e testar consultas cruzadas. Filtrar por empresa não comprova que o usuário tem direito de escolher aquele identificador.

Para aceitar a parte técnica, instalar em ambiente limpo, aplicar as quatro migrations em banco vazio, verificar saúde, estoque, pedidos e assistente, comparar contratos e registrar falhas anteriores. Distinguir o que foi simulado. As perguntas desta fase ficam disponíveis para [revisão opcional](../../ROADMAP-AGENTIC-AI.md).

## Leituras oficiais consultadas em 10/12/2026

Versões do ambiente local indicadas para reprodução. As páginas contínuas podem mudar.

- [FastAPI 0.162.0, dependências](https://fastapi.tiangolo.com/tutorial/dependencies/) e [pytest 9.2.0, fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html).
- [Alembic 1.20.1, revisões](https://alembic.sqlalchemy.org/en/latest/tutorial.html) e [SQLAlchemy, transações na documentação 2.0](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html), com 2.1.6 instalado.
- [Docker Engine 29.5.3, execução de contêineres](https://docs.docker.com/reference/cli/docker/container/run/) e [pip, instalações repetíveis](https://pip.pypa.io/en/stable/topics/repeatable-installs/).
