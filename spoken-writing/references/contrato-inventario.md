# O que o ouvinte precisa entender

Retome a fonte e a revisão da `human-writing`. Defina o que a pessoa deve reconhecer, decidir ou fazer ao ouvir. Se o pedido deixar uma questão decisiva em aberto, pergunte. Para o restante, assuma uma escuta, sem tela, uma voz, sem tempo fechado e no registro do autor. Informe a suposição se ela alterar a entrega.

## Condições da escuta

| Decisão | Efeito na fala |
|---|---|
| Familiaridade do público | Explique só o que falta para acompanhar a ideia seguinte. |
| Presença de imagem | Sem tela, diga o que a imagem prova e de onde veio a informação. |
| Participantes | Em diálogo, distinga as vozes e confira quem é responsável por cada afirmação. |
| Duração | Descubra se o tempo é uma meta ou um limite. Preserve todas as condições decisivas. |
| Narrador ou motor | Confirme o registro, a variante de português e as pronúncias que exigem teste. |

## Como aproveitar o inventário

Reaproveite os seis campos da `human-writing` e acrescente `risco_sonoro`. Registre o que o ouvido pode confundir e, quando conhecida, a leitura pretendida. Se a revisão anterior foi mental, reconstrua as restrições a partir da fonte.

- **Travado.** Preserve o sentido, a autoria, o referente, o tempo, a certeza, a obrigação, a negação, a ordem e a relação entre os fatos. Inclua a opinião do autor com a mesma força. Na dúvida, trate o item como travado.
- **Travado na forma.** Copie exatamente citações, códigos, placas, telefones, siglas e marcas que exigem grafia literal. Registre separadamente como devem soar.
- **Livre.** Ajuste só a parte cuja forma pode mudar sem mexer no conteúdo nem na voz.

Para narrar número, hora, data, moeda ou porcentagem, passe o item de `travado na forma` para `travado` quando a quantidade for o que importa. Mantenha valor, precisão, sinal e unidade em `item`. Use `null` em `literal` e descreva a leitura por extenso em `risco_sonoro`. Um número que identifica algo continua literal.

Separe os itens exclusivos de `Notas acompanhantes:` antes de verificar a fala. Confira depois se os originais continuam disponíveis nas notas e se a informação necessária para agir permaneceu audível.

## JSON para auditoria

Use uma lista de objetos com exatamente sete campos. Mantenha a lista fora do áudio.

| Campo | Conteúdo |
|---|---|
| `item` | descrição em texto não vazio |
| `marca` | `travado`, `travado na forma` ou `livre` |
| `literal` | texto exato não vazio se `travado na forma`, caso contrário `null` |
| `referente` | pessoa ou assunto em texto, ou `null` |
| `relacao` | vínculo em texto, ou `null` |
| `restricao` | limite em texto, ou `null` |
| `risco_sonoro` | dificuldade ou leitura em texto, ou `null` |

## Conferência

Compare cada dado com a fonte. A saída preserva o sentido, a grafia protegida e o alcance de cada condição? Registre qualquer pronúncia incerta fora da fala antes de avançar.
