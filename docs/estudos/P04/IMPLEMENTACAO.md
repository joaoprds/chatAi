# P04 · Ingestão de uma política fictícia

Execute `python -m labs.documents.ingest` na raiz com o ambiente da P00. O [arquivo de exemplo](../../../labs/documents/politica.json) representa duas páginas. O [importador](../../../labs/documents/ingest.py) recebe a empresa e o caminho de arquivo pelo código local. Não há endpoint de upload.

1. Calcular SHA-256 dos bytes e localizar a cópia atual pela empresa e pelo nome do arquivo. Se o conteúdo for idêntico, retornar `False` e preservar os trechos.
2. Validar o documento completo antes de substituir a cópia atual. Exigir uma lista de páginas de texto e recusar campos extras.
3. Separar parágrafos por linha em branco dentro de cada página. A numeração começa em 1. Guardar a empresa, a origem, o hash e a posição junto do texto.
4. Trocar a cópia atual apenas depois de preparar os trechos. Conferir o prazo em `politica.json`, página 2, parágrafo 1.

Para reproduzir o teste de isolamento, rode `python -m pytest tests/test_documents.py -q`. Ele importa a mesma política para duas empresas e altera o prazo para uma delas.

O encerramento do processo descarta os dados. Para retirar o laboratório, reverta `a314e10` em uma branch de trabalho e atualize as referências da documentação. Não houve migration ou alteração da aplicação.
