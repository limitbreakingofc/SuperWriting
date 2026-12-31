# Contrato de escuta e inventário falado

Antes de adaptar: contrato define para quem soa; inventário separa **travado** de **livre** e marca **risco sonoro**. Mexa só no livre.

```text
sentido(saída) = sentido(revisado)  ∧  literal idêntico  ∧  fato novo = ∅  ∧  risco sonoro resolvido ou declarado
```

Interno por padrão; JSON só em `auditoria` ou se pedido. Texto já falável volta igual.

## Contrato

Preencha só o que o pedido dá ou o destino implica (falta central vira pergunta; no resto, assuma padrão declarado: uma escuta, sem tela, sem duração fechada, monólogo, registro do autor).

| campo | decide |
|---|---|
| quem ouve / uma vez | contexto, densidade, repetição de referente e respiro em números (sem simplificar fato) |
| tela ou só áudio | referência visual fica, vira instrução ouvível ou vai para `Notas acompanhantes:` |
| participantes | monólogo ou diálogo/multi-speaker (identificação de falante, turno curto, API) |
| duração / humano ou TTS | cortar livre (nunca acelerar); no TTS, pontuação e palavra carregam tudo |
| registro e motor | contração só no registro do autor; motor só entra no adaptador |

## Reuso do inventário e JSON de 7 campos

Reaproveite o inventário da `human-writing` acrescentando `risco_sonoro`. No handoff, número, hora, moeda e porcentagem migram de `travado na forma` para `travado` + `risco_sonoro` (por extenso, valor exato; guarde valor com unidade/sinal em `item`, `literal: null` e leitura em `risco_sonoro`); código (`LA 3412`), placa, telefone e sigla/marca literal seguem `travado na forma`. Separe itens movidos para `Notas acompanhantes:` antes de rodar o verificador.

Sem inventário prévio, marque **travado** (sentido, atribuição, quantidade, tempo, condição, certeza/obrigação, negação/alcance, avaliação, relação, voz — na dúvida, travado), **travado na forma** (literal) ou **livre**. Pergunta do ouvido: ouvido uma vez, sem ver, entende-se e pronuncia-se sem ambiguidade? Não ou dúvida -> `risco_sonoro` nomeado.

Só `auditoria` usa JSON fechado de 7 campos (`item`, `marca`, `literal`, `referente`, `relacao`, `restricao`, `risco_sonoro`):

```json
[
  {"item": "fechamento às 21h", "marca": "travado", "literal": null, "referente": "a clínica", "relacao": null, "restricao": null, "risco_sonoro": "ler às vinte e uma horas"},
  {"item": "nome da agência", "marca": "travado na forma", "literal": "NASA", "referente": "a agência espacial", "relacao": null, "restricao": null, "risco_sonoro": null}
]
```

## Exemplos

| texto revisado | marca e risco | por quê |
|---|---|---|
| "a clínica passou a fechar às 21h" | travado + risco | valor exato ("nove da noite" só se registro permitir) |
| "clique no link abaixo" (só áudio) | livre + risco | instrução ouvível ou `Notas acompanhantes:` |
| "a NASA confirmou" | travado na forma | grafia normal primeiro |
| "foram 1.250 inscritos" | travado + risco | "mil duzentos e cinquenta inscritos" |
| "segundo a prefeitura, até 300 pessoas podem ter sido afetadas" | travado | possibilidade atribuída não vira fato |

Par contrário: número decisivo não arredonda ("cerca de mil" por 1.250 reprova), atribuição não some e nome difícil sem confirmação não ganha respelling inventado.

## Conferência

Exige passagem prévia pela `human-writing` (IA residual volta para lá); não cria gancho nem inventa gíria/hesitação/intimidade. Confira contrato, travados, `risco_sonoro`, `Notas acompanhantes:` e devolução igual de texto já falável.
