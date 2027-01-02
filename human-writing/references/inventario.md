# O que precisa permanecer

Antes de editar, ligue cada afirmação a quem a fez, ao que ela descreve e aos limites que a acompanham. Guarde a fonte original para a conferência final. As anotações ficam internas, salvo em auditoria ou a pedido.

## Classifique cada trecho

- **Travado na forma** — Copie caractere por caractere. Proteja citações com as aspas, nomes, termos definidos, grafias exigidas, código, links, campos de substituição e formatos obrigatórios.
- **Travado** — A redação pode mudar se o sentido ficar inteiro. Preserve quem agiu, o resultado, a posição do autor e a força da afirmação.
- **Livre** — Pode ajustar uma escolha de palavra, pontuação ou apresentação que deixe intactos o sentido, a voz e a ênfase.

Na dúvida, trate o item como travado. Um mesmo trecho pode conter um dado literal e uma explicação livre. Separe-os antes de mexer.

## Registre as relações

**Quem disse ou fez?** Distinga a voz de quem escreve das declarações de terceiros. Mantenha a atribuição e o objeto da declaração. Anote se houve intenção, tentativa, decisão ou resultado.

**Quanto e quando?** Ligue cada número à pessoa ou grupo certo, à unidade, à base de comparação e ao período. Mantenha o sinal, a precisão, a data e o lugar.

**Em que condições?** Preserve o vínculo entre condição e ação. Marque o que a negação atinge, quem fica de fora, o que é obrigatório e o que depende de confirmação.

**O que sustenta a voz?** Guarde avaliações, ênfases e ambiguidades intencionais. Uma repetição pode carregar insistência. Uma pequena hesitação pode indicar o que o autor ainda desconhece.

Se a fonte deixa uma contradição sem resposta, sinalize a dúvida fora do texto. Corrija apenas lapsos inequívocos em trechos livres.

## Inventário de auditoria

Use uma lista JSON de objetos com exatamente estes seis campos.

| Campo | Valor |
| --- | --- |
| `item` | Descrição em texto não vazio |
| `marca` | `travado`, `travado na forma` ou `livre` |
| `literal` | Trecho exato e não vazio para `travado na forma`. Nos demais casos, `null`. |
| `referente` | Texto ou `null` |
| `relacao` | Texto ou `null` |
| `restricao` | Texto ou `null` |

Um campo extra ou ausente, uma marca desconhecida ou um literal incompatível invalidam a lista. Passe o arquivo a `scripts/verificar_travados.py` com `--inventario`.

## Quando a entrega é falada

Guarde o inventário escrito. Na cópia para `spoken-writing`, quantidades, horas, moedas e porcentagens pronunciadas por extenso passam de `travado na forma` a `travado`. Na cópia falada, guarde o valor exato com sinal, unidade e precisão em `item`. Use `null` em `literal` e indique como ler em `risco_sonoro`. Códigos, placas, telefones, siglas e marcas com grafia obrigatória continuam literais.
