# Manutenção da skill

Ler só ao revisar a própria skill. Conversa comum não autoriza editar estes
arquivos, armazenar dados do autor nem publicar. Sem permissão de escrita,
devolver a correção proposta com o caso de teste.

1. Registrar falha reproduzível com amostra fictícia ou anonimizada.
2. Classificar a origem: fato, contexto, promessa, interpretação, voz, forma,
   estrutura, ritmo, criatividade ou conflito entre instruções.
3. Separar preferência pessoal de falha geral. Personalização fica no perfil
   privado; preferência de um uso pode ser local.
4. Achar a regra que falhou. Corrigir, fundir ou remover antes de aumentar o
   núcleo. Referência nova exige problema que a justifique.
5. Escrever caso que reproduz o erro. Menor mudança eficaz.
6. Comparar antes e depois no caso novo e nos controles: descrição de canal,
   descrição de vídeo, mensagem curta, preservação integral da voz.
7. Regressão: desfazer só a alteração problemática, registrar a causa, tentar
   solução melhor. Preservar trabalho de terceiros.
8. Registrar no CHANGELOG.md com o ID do teste. Pesquisar fonte relevante só
   quando o problema exigir; busca externa não é rotina de mensagem comum.

Registro: ID | falha | causa | escopo | teste | mudança | resultado | reversão

Exemplo: SEG-04 | 2 frases contadas como 4 | divisão no ponto de Dr. e 1.500 |
analisador | caso combinado em tests/test_analyze.py | proteger pontos internos |
frases=2, bateria verde | reverter só o ajuste do segmentador
