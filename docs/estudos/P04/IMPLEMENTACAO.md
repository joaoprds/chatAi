# P04 · Ingestão de uma política fictícia

Execute `python -m labs.documents.ingest` na raiz com o ambiente da P00. O [arquivo de exemplo](../../../labs/documents/politica.json) representa duas páginas. O [importador](../../../labs/documents/ingest.py) recebe a empresa e o caminho de arquivo pelo código local. Não há endpoint de upload.

1. Calcular SHA-256 dos bytes e localizar a cópia atual pela empresa e pelo nome do arquivo. Se o conteúdo for idêntico, retornar `False` e preservar os trechos.
2. Validar o documento completo antes de substituir a cópia atual. Exigir uma lista de páginas de texto e recusar campos extras.
3. Separar parágrafos por linha em branco dentro de cada página. A numeração começa em 1. Guardar a empresa, a origem, o hash e a posição junto do texto.
4. Trocar a cópia atual apenas depois de preparar os trechos. Conferir o prazo em `politica.json`, página 2, parágrafo 1.

Para reproduzir o teste de isolamento, rode `python -m pytest tests/test_documents.py -q`. Ele importa a mesma política para duas empresas e altera o prazo para uma delas.

O encerramento do processo descarta os dados. Para retirar o laboratório, reverta `a314e10` em uma branch de trabalho e atualize as referências da documentação. Não houve migration ou alteração da aplicação.

## Aula 2 · Persistência no PostgreSQL

Implementação `d00943d`. O [serviço](../../../app/services/document_service.py) valida o arquivo, cria e bloqueia a identidade, compara o hash com a versão atual e insere a próxima versão. Os [modelos](../../../app/models/document.py) definem as três tabelas, e o [separador de trechos](../../../app/domain/document_parser.py) passou a ser compartilhado com o laboratório em memória.

Para reproduzir, rode `python -m pytest tests/test_document_persistence.py -q` com o Docker ativo. Para criar as tabelas no banco local, rode `python -m alembic upgrade head`. Para voltar atrás, `python -m alembic downgrade c9ecf102ecca` remove as tabelas e seus dados.

## Complemento · API de documentos

Em `/api/v1/companies/{company_id}/documents/{key}`, `PUT` importa o JSON de páginas com o parâmetro `source`, `GET` devolve a versão atual ou a indicada em `version`, e `DELETE` apaga todo o histórico. `PUT` responde 201 ao criar uma versão e 200 quando o conteúdo já é o atual. A autorização por empresa continua pendente na P12.

## Aula 3 · Embeddings e busca vetorial

O [contrato de embeddings](../../../app/ai/embeddings.py) isola o provedor. O [serviço de recuperação](../../../app/services/retrieval_service.py) indexa os trechos que faltam e busca os mais próximos. O [embedder offline](../../../app/ai/fake_embedder.py) só compara palavras em comum e serve para testes.

Rode `python -m labs.documents.search` para ver as notas sem custo. Com `--openai`, o mesmo laboratório envia a política fictícia e três perguntas à OpenAI e gera uma cobrança pequena. A busca ainda não está ligada ao assistente.

## Complemento · Indexação ao importar

`PUT` salva o documento e depois gera os embeddings, o que envia o texto dos trechos à OpenAI. O campo `indexed` informa se ele já pode ser encontrado na busca. Se o provedor falhar, o documento continua salvo e o reenvio do mesmo conteúdo tenta de novo.

## Aula 4 · RAG no assistente

O [grafo](../../../app/ai/graph.py) guarda os trechos recuperados no estado da execução. As [citações](../../../app/ai/citations.py) são conferidas antes de salvar a resposta. O [prompt v3](../../../app/ai/prompts/v3.txt) ensina quando buscar, como citar e quando admitir que não encontrou.

Para usar, rode `python -m alembic upgrade head`, defina `ASSISTANT_PROMPT_VERSION=v3` no `.env` e inicie com `python -m uvicorn app.main:app`. Em `/docs`, importe a política com `PUT` e pergunte ao assistente. Isso usa a OpenAI e gera cobrança.
