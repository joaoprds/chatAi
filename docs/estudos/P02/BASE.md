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
