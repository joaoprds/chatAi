# P04 · De qual página veio a resposta?

Imagine que duas empresas adotem prazos diferentes para troca. Ao responder “Qual é o prazo?”, o ChatAI precisa encontrar a política da empresa correta e apontar a página usada. A primeira etapa é a ingestão, que transforma o arquivo de origem em trechos identificáveis.

Para este exercício usamos Python 3.12 e um JSON sintético com uma lista de páginas em ordem. Cada parágrafo vira um trecho, ou *chunk*. O nome do arquivo, a página, a posição e o identificador da empresa acompanham o texto como metadados. O hash SHA-256 dos bytes identifica a revisão do arquivo. Uma alteração de formatação também pode mudar esse hash.

A empresa vem do chamador. O documento não pode escolher a própria empresa. O laboratório separa os registros por empresa e nome de arquivo e preserva a posição de cada parágrafo. Em produção, o servidor ainda precisará verificar a autorização do chamador e usar identificadores estáveis para arquivos homônimos.

**Aceite da primeira entrega.** Importar duas páginas, recuperar a origem de um parágrafo, distinguir empresas, ignorar o reenvio idêntico e recusar entradas inválidas sem perder a cópia anterior. A memória é temporária. Ainda faltam persistência, histórico de versões, exclusão, reindexação, busca e geração de respostas.

Referências consultadas em 13/12/2026: [recuperação de documentos no LangChain](https://docs.langchain.com/oss/python/langchain/retrieval), [arquivos](https://docs.python.org/3.12/library/pathlib.html) e [hashes](https://docs.python.org/3.12/library/hashlib.html) no Python 3.12. O exemplo usa Python 3.12.6 e Pydantic 2.14.2.
