# P01 · Experimento guiado

Comece pela [base conceitual](BASE.md). Na raiz do repositório, com Python 3.12, experimente as consultas abaixo. Não é necessário iniciar a API ou o Docker para o laboratório.

```powershell
.\.venv\Scripts\python -m labs.intents "Tem ABC-44?"
.\.venv\Scripts\python -m labs.intents "Como acompanho o pedido 856?"
.\.venv\Scripts\python -m labs.intents "Cancele o pedido 42"
.\.venv\Scripts\python -m labs.intents "Não cancele o pedido 42"
.\.venv\Scripts\python -m labs.intents
.\.venv\Scripts\python -m pytest tests/test_intents.py -q
```

## Leia a saída de cima para baixo

1. Em [messages.csv](../../../labs/intents/messages.csv), cada linha tem partição, intenção e mensagem. O conjunto de treino contém “Tem PROD-001 em estoque?”. A pergunta “Tem ABC-44?” foi reservada para teste.
2. Em [model.py](../../../labs/intents/model.py), `tokenize` produz `tem` e `<sku>`. A função `vector` atribui 1/√2 a cada token dessa pergunta. O exemplo de treino tem quatro tokens com peso 1/2. O cosseno é 2 × (1/√2 × 1/2) ≈ 0,707. A frase mais próxima serve para inspeção. Quem decide a classe é o modelo linear.
3. Compare `rules` e `prediction`. A regra volta para `outro` porque faltam palavras como “estoque”. O modelo aprendeu a associar as pistas presentes a estoque e produziu 0,957 nessa classe. É a pontuação do modelo para essa frase específica.
4. Para a consulta sobre o pedido 856, o maior valor foi 0,587 para pedidos. Abaixo de 0,65, o laboratório devolve `revisar`. Na interface futura poderíamos esclarecer a intenção antes de buscar dados.
5. Compare `tokens` e `known` nas duas últimas frases com texto. A negação aparece nos tokens e fica de fora do vetor. A palavra normalizada `nao` nunca apareceu no treino. O classificador atribui o mesmo escore de alteração às duas mensagens. Nenhum comando é executado.

## Por dentro do treino

O [programa](../../../labs/intents/__main__.py) usa um gerador aleatório local para definir a ordem de apresentação em 35 passagens pelos dados, chamadas épocas. O modelo começa com pesos zero. Para cada exemplo, o vetor x produz um logit por classe pela soma dos pesos ativos multiplicados pelas componentes de x. O softmax converte esses valores em uma distribuição.

Na primeira previsão, cada classe recebe 0,25. Para o rótulo correto, a diferença entre alvo e previsão é 1 − 0,25 = 0,75. Para cada classe incorreta é 0 − 0,25 = −0,25. A atualização soma ao peso essa diferença multiplicada pela taxa de aprendizagem 0,25 e pelo valor do token. Assim o treinamento modifica as previsões futuras. Cada execução do programa treina novamente em memória.

A validação compara 0,35, 0,45, 0,55 e 0,65. Usamos +1 por acerto, −2 por classificação errada e 0 por abstenção, com preferência pelo maior limiar em empate. É uma hipótese didática de custo. O exemplo mostra que favorecer a abstenção pode sobrecarregar a revisão. Veja [evidências](EVIDENCIAS.md).

## Evolução no ChatAI

Hoje o agente usa a mensagem e o histórico para decidir se deve solicitar ferramentas. Uma futura comparação em paralelo poderia registrar, com dados sintéticos, a intenção sugerida e a escolha do grafo. Antes de influenciar o fluxo, testar negações, frases com mais de um objetivo e mensagens dependentes de histórico em dados inéditos. Uma previsão de estoque ainda exigiria identificar o produto e verificar permissões. As ferramentas continuam responsáveis por consultar a fonte real.

Para reverter, retirar o módulo `labs/intents` e os testes correspondentes por reversão do commit `39308e2`, considerando os documentos que apontam para ele. Não há modelo persistido, dependências instaladas, migration ou modificação da API.
