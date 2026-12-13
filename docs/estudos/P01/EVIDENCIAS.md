# P01 · Resultados de 13/12/2026

Branch local `codex/p01-intencoes`, implementação `39308e2`, Python 3.12.6. [Resultados brutos](resultados.json) e [comandos de reprodução](IMPLEMENTACAO.md).

- `python -m labs.intents` executou cinco treinos e avaliações em 0,749 s no total medido dentro do programa, sem a inicialização do Python. Nenhuma requisição a provedor, nenhum token faturado. Uso local de CPU e energia sem medição financeira.
- `python -m pytest tests/test_intents.py -q` registrou 6 testes aprovados em 0,39 s.
- `python -m pytest -q --tb=short` registrou 26 testes aprovados em 60,37 s, incluindo a suíte da P00 com Docker.

## Comparação

Foram usadas 104 frases sintéticas, com 16 de treino, 4 de validação e 6 de teste **por classe**. O treino produziu 145 tokens distintos. Mantivemos as partições fixas e variamos a ordem do treino com sementes 7, 17, 27, 37 e 47. Todas selecionaram 0,65 e alcançaram macro-F1 de 0,6381 com desvio padrão populacional zero. Isso mede só a variação da ordem de treino na mesma amostra.

| Método | Acertos em 24 | Erros de classe | Abstenções | Cobertura | Macro-F1 |
|---|---:|---:|---:|---:|---:|
| Palavras-chave | 17 | 7 | 0 | 100% | 0,703 |
| Modelo linear com limiar, semente 7 | 12 | 0 | 12 | 50% | 0,638 |
| Modelo linear sem limiar de escore, semente 7 | 22 | 2 | 0 | 100% | 0,919 |

O cenário sem limiar foi inspecionado após o primeiro resultado para entender o custo da abstenção. É uma análise exploratória. Para escolher uma política de implantação seria necessário outro teste independente. Frases inteiramente desconhecidas ainda geram revisão mesmo com limiar zero.

## Matriz de confusão com limiar de 0,65

Leia cada linha como a intenção real e cada coluna como a previsão.

| Real | Estoque | Pedidos | Alteração | Outro | Revisar |
|---|---:|---:|---:|---:|---:|
| Estoque | 4 | 0 | 0 | 0 | 2 |
| Pedidos | 0 | 1 | 0 | 0 | 5 |
| Alteração | 0 | 0 | 4 | 0 | 2 |
| Outro | 0 | 0 | 0 | 3 | 3 |

Para pedidos, o modelo acertou a única previsão automática dessa classe, mas identificou apenas 1 de 6 pedidos reais. A precisão observada de 100% precisa ser lida junto com o recall de 16,7%. Sem limiar, “O café acabou?” e “A loja abre no domingo?” viraram alteração por engano.

Fora do teste reservado, “Não cancele o pedido 42” obteve 0,872 para alteração e cosseno 1 com “Cancele o pedido 42”. A negação estava ausente do vocabulário aprendido. O limiar não resolveu esse caso. Nenhum dos resultados permite extrapolar para tráfego real ou autorizar ações. Nenhuma chamada do assistente foi redirecionada.
