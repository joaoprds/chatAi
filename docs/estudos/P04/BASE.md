# P04 · De qual página veio a resposta?

Imagine que duas empresas adotem prazos diferentes para troca. Ao responder “Qual é o prazo?”, o ChatAI precisa encontrar a política da empresa correta e apontar a página usada. A primeira etapa é a ingestão, que transforma o arquivo de origem em trechos identificáveis.

Para este exercício usamos Python 3.12 e um JSON sintético com uma lista de páginas em ordem. Cada parágrafo vira um trecho, ou *chunk*. O nome do arquivo, a página, a posição e o identificador da empresa acompanham o texto como metadados. O hash SHA-256 dos bytes identifica a revisão do arquivo. Uma alteração de formatação também pode mudar esse hash.

A empresa vem do chamador. O documento não pode escolher a própria empresa. O laboratório separa os registros por empresa e nome de arquivo e preserva a posição de cada parágrafo. Em produção, o servidor ainda precisará verificar a autorização do chamador e usar identificadores estáveis para arquivos homônimos.

**Aceite da primeira entrega.** Importar duas páginas, recuperar a origem de um parágrafo, distinguir empresas, ignorar o reenvio idêntico e recusar entradas inválidas sem perder a cópia anterior. A memória é temporária. Ainda faltam persistência, histórico de versões, exclusão, reindexação, busca e geração de respostas.

Referências consultadas em 13/12/2026: [recuperação de documentos no LangChain](https://docs.langchain.com/oss/python/langchain/retrieval), [arquivos](https://docs.python.org/3.12/library/pathlib.html) e [hashes](https://docs.python.org/3.12/library/hashlib.html) no Python 3.12. O exemplo usa Python 3.12.6 e Pydantic 2.14.2.

## Aula 2 · Persistência e versões

**Problema.** A cópia em memória some ao encerrar o processo, e uma atualização apaga o conteúdo anterior.

**Conceitos.** O *documento* é a identidade estável, escolhida pelo chamador e única por empresa. A *versão* registra o conteúdo recebido e não é alterada pelo serviço. O *trecho* guarda a página e o parágrafo de uma versão. A versão atual é a de maior número. O nome do arquivo é só um metadado da versão.

**Aceite.** Reenviar o conteúdo atual não cria versão. Conteúdo diferente cria a próxima, mesmo que repita uma versão antiga. Versões anteriores continuam consultáveis. Empresas com a mesma chave não se misturam. Arquivo inválido não grava nada. Importações simultâneas recebem números distintos.

**Ameaças e limites.** A empresa vem do chamador, e a autorização continua pendente (P12). Exclusão, reindexação, embeddings e busca ficam para as próximas entregas.

Referências: [INSERT ... ON CONFLICT](https://www.postgresql.org/docs/17/sql-insert.html) e [bloqueio de linhas](https://www.postgresql.org/docs/17/explicit-locking.html) no PostgreSQL 17.

## Aula 3 · Embeddings e busca vetorial

**Problema.** Encontrar o trecho que responde a uma pergunta mesmo quando as palavras são diferentes.

**Conceitos.** Um *embedding* representa o texto como vetor. A *similaridade de cosseno* compara a direção de dois vetores. *Top-k* são os trechos mais próximos. Vetores de modelos diferentes não são comparáveis, por isso cada um registra o modelo de origem.

**Aceite.** Filtrar empresa e versão atual antes de ordenar. Devolver documento, versão, página e parágrafo. Não repetir chamadas para trechos já indexados. Excluir os vetores junto com o documento. Recusar resposta incompleta do provedor.

**Limites.** A busca sempre devolve os mais próximos, mesmo sem relação com a pergunta. Abstenção, busca híbrida e métricas de recuperação ficam na P05. A busca é exata, sem índice aproximado.

Referências para estudo: [pgvector](https://github.com/pgvector/pgvector) e [embeddings na OpenAI](https://platform.openai.com/docs/guides/embeddings).

## Aula 4 · RAG no assistente

**Problema.** O modelo não conhece as políticas da empresa e pode inventar uma resposta.

**Conceitos.** RAG recupera trechos, coloca-os no contexto e gera a resposta a partir deles. *Grounding* é apoiar a resposta nesses trechos. *Abstenção* é admitir que nenhum responde. Aqui a busca é uma ferramenta, então o modelo decide quando pesquisar.

**Aceite.** O prompt v3 oferece a busca, e v1 e v2 continuam iguais. A API devolve as fontes citadas, montadas pelo código. Citar uma fonte não recuperada na execução encerra em falha. A empresa vem do servidor, nunca do modelo.

**Ameaças e limites.** Um documento pode conter instruções maliciosas (injeção indireta). O prompt manda tratá-lo como dado, o que reduz o risco sem eliminá-lo. O código confere se a fonte existe, não se ela sustenta a frase.
