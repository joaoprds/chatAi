# P02 · Aula 1 · Um contrato para conversar com modelos

## O que precisa mudar

O nó do agente decide quando pedir uma resposta ao modelo. Hoje ele também conhece o método do SDK (biblioteca de integração) e percorre objetos específicos do fornecedor. Se o formato da chamada mudar, a lógica do grafo também precisa mudar. Vamos separar essas responsabilidades dentro do mesmo processo Python.

**Gateway de LLM** é a entrada que o ChatAI oferece ao seu próprio código para solicitar uma geração a um grande modelo de linguagem. O contrato é uma porta, aqui um `Protocol` Python com um método `generate`. Um **adaptador** implementa esse contrato para um fornecedor específico. **Injeção de dependência** permite que quem inicia uma execução forneça uma implementação diferente. O grafo recebe o objeto em tempo de execução. A conexão e a chave ficam fora dos dados persistidos.

| Camada | Decisão que lhe pertence |
|---|---|
| Grafo | Pedir uma geração, responder ou executar ferramentas dentro do limite de rodadas |
| Contrato interno | Representar mensagem, ferramenta disponível, chamada proposta, resultado e texto final |
| Adaptador OpenAI | Traduzir para a API Responses, configurar modelo e timeout e interpretar retorno ou falha |
| Simulador | Reproduzir uma sequência conhecida de respostas para verificar o fluxo sem rede |

## Exemplo de duas chamadas

Ao perguntar “Qual é o saldo de PROD-001?”, o agente envia instruções, conversa e ferramentas permitidas ao gateway. Pode receber uma proposta para consultar o estoque com identificador `c1`. A aplicação continua responsável por validar os argumentos e executar a consulta. Na segunda rodada, o resultado deve mencionar o mesmo `c1`. O modelo pode então responder “100 unidades”.

Uma resposta pode incluir várias propostas. A ordem e os identificadores importam. O adaptador mantém os itens de continuação exigidos pelo fornecedor como dados opacos para o grafo. Uma troca de fornecedor no meio da execução precisaria de uma estratégia de conversão. O objetivo desta fatia é trocar a implementação entre execuções.

## Decisões, riscos e critérios

Usar Python 3.12 e as versões já instaladas. O contrato tipado valida a estrutura da troca interna. Ele não garante a veracidade do texto nem substitui a validação de negócio. Tratar respostas incompletas, identificadores duplicados e falhas de comunicação sem incluir mensagens privadas ou credenciais nos erros públicos. O gateway não autoriza ferramentas.

Aceite desta aula: resposta direta, rodadas com ferramentas, simulação repetível e isolamento por execução, falhas controladas, mesmo contrato HTTP e suíte anterior preservada. Usar dados sintéticos e transporte simulado. O Docker é necessário apenas para os testes de integração com PostgreSQL. A fase continua com prompts versionados, saídas estruturadas de negócio, streaming, cancelamento e contabilização de uso e custo.

## Referências consultadas em 13/12/2026

- [Python 3.12, Protocol](https://docs.python.org/3.12/library/typing.html#typing.Protocol) e [Pydantic, modelos](https://docs.pydantic.dev/latest/concepts/models/). Versão instalada do Pydantic 2.14.2.
- [OpenAI, chamadas de funções](https://developers.openai.com/api/docs/guides/function-calling/) e [biblioteca Python, erros e timeouts](https://github.com/openai/openai-python#handling-errors). SDK instalado 3.51.0.
- [LangGraph, API de grafos e contexto](https://docs.langchain.com/oss/python/langgraph/graph-api). Versão instalada 1.2.22.

## Aula 2 · Engenharia e versionamento de prompts

O objetivo é saber quais instruções orientaram cada execução e poder restaurar uma versão anterior sem editar o grafo. Pré-requisitos da aula são o gateway, Python 3.12 e o ambiente de testes da P00. Os exemplos usam dados sintéticos.

### Transforme um pedido vago em uma hipótese

Imagine uma conversa nova em que o usuário pergunta “Tem em estoque?”. A ferramenta de estoque exige o SKU, o código do produto. A primeira versão orienta o assistente a consultar as ferramentas para obter dados de negócio. A hipótese da segunda versão é que uma instrução explícita e exemplos reduzam as consultas com códigos inventados, sem criar perguntas desnecessárias quando o código já foi informado.

| Situação | Comportamento que queremos avaliar na v2 |
|---|---|
| “Tem em estoque?” sem contexto | Perguntar pelo SKU antes de consultar |
| “Qual o saldo de CX-83?” | Solicitar a ferramenta com o SKU fornecido |
| “E o preço?” após menção inequívoca de CX-83 | Reaproveitar o SKU disponível no histórico |
| “E o preço?” após dois produtos | Esclarecer qual deles o usuário quer |
| “Liste meus pedidos” sem cliente identificado | Pedir o identificador do cliente |
| Informação ausente ou falha de consulta | Explicitar a limitação sem inventar um saldo zero |

### Separe as partes da entrada

**Instruções da aplicação** descrevem tarefa, limites e critérios de decisão. O adaptador OpenAI as envia em `instructions`. **Mensagens** trazem o pedido do usuário e o histórico. **Ferramentas** declaram operações e parâmetros. A entrada completa é maior que o texto versionado. A mesma versão pode produzir resultados diferentes com outro histórico, modelo ou retorno de ferramenta.

Um **template** é uma estrutura reutilizável. Aqui as instruções são estáticas, e o gateway recebe mensagens e ferramentas em campos separados. Não há necessidade de interpolar dados do usuário nas instruções. A **janela de contexto** é o orçamento de tokens que o modelo comporta. Instruções, exemplos, ferramentas, histórico e espaço para resposta disputam esse orçamento. O limite atual de 20 mensagens não mede tokens.

**Zero-shot** descreve a tarefa sem demonstrá-la. **Few-shot** mostra exemplos curtos de entrada e comportamento desejado. Um bom par de exemplos muda uma condição de cada vez, como a presença do SKU. Os exemplos são orientações para a inferência. Os pesos do modelo permanecem iguais.

### O que versionar e como validar

Guardar cada versão em um arquivo próprio, manter a v1 como padrão e ativar a v2 por configuração do servidor. Fixar a escolha por execução, incluindo as rodadas após ferramentas. Um hash SHA-256 identifica o conteúdo efetivo. O Git registra a revisão completa do código. Versão inválida ou texto alterado sem atualização do registro deve falhar explicitamente.

**Riscos.** Um exemplo pode induzir o modelo a copiar o SKU ilustrativo. Mensagens e resultados de ferramentas podem conter instruções enganosas. O backend continua responsável pelas permissões, pela validação de argumentos e pelo isolamento entre empresas. O prompt sozinho não oferece essas garantias.

**Aceite desta entrega.** Preservar a v1, selecionar e reverter versões, rejeitar versões desconhecidas, conferir a identidade no checkpoint, manter instruções e mensagens separadas e preservar a API. Testes offline verificam a montagem do pedido. Para medir a hipótese de qualidade, comparar as duas versões com o mesmo modelo e os mesmos casos inéditos, repetindo as execuções e contando consultas indevidas, pedidos de esclarecimento desnecessários e identificadores inventados. O simulador não mede essas taxas.

Fontes consultadas em 13/12/2026 para a aula 2: [OpenAI, engenharia de prompts](https://developers.openai.com/api/docs/guides/prompt-engineering), [OpenAI, prompts e versões](https://developers.openai.com/api/docs/guides/prompting), [LangGraph, persistência](https://docs.langchain.com/oss/python/langgraph/persistence) e [Pydantic Settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/). Versões locais do SDK OpenAI 3.51.0, LangGraph 1.2.22 e pydantic-settings 2.16.2. O registro será local ao ChatAI.
