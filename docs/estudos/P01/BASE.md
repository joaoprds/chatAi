# P01 · Qual é a intenção da mensagem?

Compare “Tem PROD-001?” e “Reserve PROD-001”. O código de produto é idêntico. O primeiro pedido busca informação, o segundo pretende mudar o estado do negócio. Para escolher uma resposta útil, precisamos distinguir a finalidade da frase dos detalhes que a acompanham.

## O problema que vamos resolver

**Classificação de intenções** é atribuir uma categoria à finalidade de uma mensagem. É uma tarefa de processamento de linguagem natural (NLP). Na aprendizagem supervisionada fornecemos exemplos de entradas e seus rótulos corretos. Uma classificação escolhe uma categoria. Uma regressão estima um valor numérico contínuo, como o tempo de entrega. O saldo real precisa ser consultado na fonte de dados.

| Mensagem | Intenção | Entidade ou parâmetro | Possível conduta futura |
|---|---|---|---|
| Tem PROD-001 em estoque? | estoque | SKU PROD-001 | Consultar saldo se autorizado |
| Liste os pedidos do cliente 42 | pedidos | cliente 42 | Consultar histórico se autorizado |
| Cancele o pedido 42 | alteracao | pedido 42 | Informar o limite de leitura do agente |
| Bom dia | outro | nenhuma | Responder sem consulta de negócio |

**Escopo.** Uma frase isolada, em português, recebe um único rótulo. A classe `outro` cobre saudações, temas alheios, mensagens insuficientes e pedidos múltiplos sem uma única classe adequada. Um pedido explícito de alteração tem prioridade. A saída `revisar` indica abstenção por falta de evidência. É uma decisão do classificador, separada dos quatro rótulos de treino. “Quais pedidos?” pode ter intenção clara e ainda carecer do cliente. A extração do identificador é outra tarefa.

Hoje [agent_node](../../../app/ai/graph.py) envia histórico e [ferramentas](../../../app/ai/tool_definitions.py) ao modelo. [execute_tool](../../../app/ai/agent.py) valida os argumentos e chama a função selecionada. O laboratório roda fora desse fluxo. Uma integração futura poderia comparar a sugestão local com a escolha do agente, antes de decidir se vale usá-la no roteamento. Nenhuma classe concede acesso, escolhe a empresa ou executa uma ação.

## Acompanhe uma frase até a previsão

1. **Tokenização.** Converter “Tem PROD-001?” em unidades. Normalizamos caixa e acentos e representamos o código por `<sku>`. Um identificador inédito pode assim usar o mesmo padrão. A normalização serve ao classificador. O valor original continua necessário para a consulta. Tokenizadores de modelos de linguagem também podem dividir palavras em subpalavras.
2. **Vetorização.** Imagine um vocabulário com três posições, `estoque`, `pedido` e `cancelar`. A frase “cancelar pedido” produz [0, 1, 1]. Na implementação cada token conhecido ocupa uma posição e palavras repetidas contam uma vez. Normalizamos o vetor dividindo pelo comprimento. Essa representação perde a ordem das palavras.
3. **Similaridade.** O produto escalar multiplica posições correspondentes e soma os resultados. Com vetores de comprimento 1, ele equivale à similaridade de cosseno. “pedido” e “cancelar pedido” têm cosseno 1/√2 no exemplo. Compartilhar palavras pode aproximar objetivos opostos. Mostramos o vizinho mais próximo para inspeção.
4. **Treino.** Uma regra procura pistas escritas por nós. A regressão logística multiclasse aprende um peso para cada par de token e classe. A cada exemplo, calcula um escore bruto (logit) por classe, aplica softmax e ajusta os pesos para reduzir a perda de entropia cruzada. Na atualização, uma classe correta com probabilidade baixa recebe o maior reforço. Fazemos esse cálculo diretamente em Python.
5. **Inferência.** Com os pesos fixos, calculamos a distribuição para uma frase nova. Softmax produz valores entre 0 e 1 que somam 1. Um resultado de 0,8 não garante 80% de acertos reais. Ausência de vocabulário conhecido ou escore máximo baixo leva a `revisar`. Nenhum limiar substitui autorização.

## Como medir aprendizagem

Separar antes de treinar. O treino define o vocabulário e os pesos. A validação escolhe um limiar entre alternativas predefinidas. O teste mede o resultado depois da escolha. Reajustar regras olhando os erros desse teste exige outro conjunto independente para medir o efeito. **Overfitting** ocorre quando o ajuste melhora nos exemplos conhecidos e falha em frases novas.

Leia a matriz por linha real e coluna prevista. Para alterações, precisão é a fração de alertas corretos entre todos os alertas de alteração. Revocação (recall) é a fração das alterações reais detectadas. F1 combina as duas pela média harmônica. Macro-F1 dá o mesmo peso a cada classe. Abstenções reduzem a cobertura e contam como erro na acurácia e como falso negativo na classe real.

## Relação com redes neurais

O modelo linear permite ver a matemática sem infraestrutura externa. Em uma rede profunda, embeddings aprendidos representam tokens com vetores densos. A atenção de um Transformer combina informações de diferentes posições e pode ajudar a interpretar “não cancele”. O treinamento por retropropagação calcula gradientes ao longo das camadas. PyTorch automatiza essa diferenciação. Aqui usamos a derivada explícita da camada linear com softmax.

Em modelos de linguagem, o pré-treino aprende padrões em grandes conjuntos de dados. SFT ajusta com exemplos supervisionados. RLHF usa feedback humano em treinamento por reforço e DPO ajusta preferências a partir de pares de respostas. Ao gerar texto, temperatura reescala logits e top-p restringe as alternativas por massa acumulada antes da amostragem. O nosso classificador escolhe a maior pontuação sem gerar texto.

## Plano e limites

Pré-requisito do laboratório local é Python 3.12. Usar dados sintéticos, nenhum segredo ou API paga. Comparar regras e modelo pequeno, registrar partições, sementes, custo, variabilidade, matriz e erros. Incluir testes de vocabulário desconhecido, isolamento dos dados e inferência. Negação, gíria, erros ortográficos, ambiguidade e contexto ausente são riscos explícitos. Uma avaliação pequena não autoriza implantação.

## Fontes consultadas em 13/12/2026

- scikit-learn 1.10.0 sobre [vetores textuais](https://scikit-learn.org/stable/modules/feature_extraction.html), [cosseno](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html) e [regressão logística](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html).
- [Otimização no tutorial do PyTorch 2.15.0](https://docs.pytorch.org/tutorials/beginner/basics/optimization_tutorial.html) e [tokenização no curso da Hugging Face](https://huggingface.co/learn/llm-course/chapter2/4). São referências conceituais. O laboratório usa a biblioteca padrão do Python.
