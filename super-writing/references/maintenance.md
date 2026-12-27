# Manutenção da skill

Consultar apenas ao revisar ou evoluir a própria skill. Dispensar em qualquer tarefa comum de escrita.

Conversas comuns não autorizam editar estes arquivos, salvar dados privados do autor nem publicar alterações. Sem permissão de escrita, devolva apenas a correção proposta junto com o caso de teste.

## Processo de melhoria

1. Reproduzir a falha: registre o problema com amostra fictícia ou anonimizada.
2. Classificar a origem: fato, contexto, promessa, interpretação, voz, forma, estrutura, ritmo, criatividade ou conflito entre instruções.
3. Separar preferência de falha geral: preferências pessoais ficam no perfil privado; preferências de um uso ficam locais e não entram na skill universal.
4. Enxugar antes de crescer: ache a regra que falhou e corrija, funda ou remova antes de aumentar o núcleo. Criar referência nova exige um problema recorrente que a justifique.
5. Escrever teste antes ou junto: crie um caso reproduzível e faça a menor mudança eficaz.
6. Conferir controles: compare antes e depois no caso novo e nos controles básicos (descrição de canal, descrição de vídeo, mensagem curta e preservação integral da voz).
7. Tratar regressão: desfaça só a alteração problemática, registre a causa e teste uma alternativa melhor, preservando trabalho de terceiros.
8. Documentar: registre no `CHANGELOG.md` com o ID do teste. Pesquise fonte externa só quando o problema exigir; busca externa não é rotina de mensagem comum.

## Formato de registro

`ID | falha | causa | escopo | teste | mudança | resultado | reversão`

Exemplo:
`SEG-04 | 2 frases contadas como 4 | divisão no ponto de Dr. e 1.500 | analisador | caso combinado em tests/test_analyze.py | proteger pontos internos | frases=2, bateria verde | reverter só o ajuste do segmentador`
