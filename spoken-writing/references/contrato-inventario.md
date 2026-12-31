# Contrato de escuta e inventário falado

Antes de adaptar: contrato define para quem soa; inventário separa **travado** de **livre** e marca **risco sonoro**. Mexa só no livre.

```text
sentido(saída) = sentido(revisado)  ∧  literal idêntico  ∧  fato novo = ∅  ∧  risco sonoro resolvido ou declarado
```

Interno por padrão; escrito em JSON só em `auditoria` ou se pedido. Texto já falável volta igual.

## 1. Contrato

Preencha só o que o pedido dá ou o destino implica. Falta central vira pergunta; no resto, assuma padrão declarado (uma escuta, sem tela, sem duração fechada, monólogo, registro do autor). Diagnóstico e ajuste pontual usam contrato curto (destino e tela).

| campo | decide |
|---|---|
| quem ouve | contexto, densidade, repetição e pausa (idade, ruído, segunda língua, legenda), sem simplificar fato |
| uma vez ou pode voltar | repetição de referente, sinal de virada e respiro em número decisivo |
| tela ou só áudio | referência visual fica, vira instrução ouvível ou vai para `Notas acompanhantes:` |
| participantes | monólogo ou diálogo/multi-speaker (identificação de falante, turno curto, API) |
| duração | cortar palavra livre, nunca acelerar a voz; duração é faixa, nunca promessa |
| humano ou TTS | no TTS, pontuação e palavra carregam tudo |
| registro e motor | contração só no registro do autor; motor só entra no adaptador |

## 2. Reuso do inventário e schema

Reaproveite o inventário da `human-writing` e adicione `risco_sonoro`. No handoff, número, hora, moeda e porcentagem passam de `travado na forma` para `travado` + `risco_sonoro` (saem por extenso, valor exato; guarde valor com unidade/sinal em `item`, `literal: null` e leitura em `risco_sonoro`); código (`LA 3412`), placa, telefone e sigla/marca literal seguem `travado na forma`. Separe itens movidos para `Notas acompanhantes:` antes de passar o JSON ao verificador.

Sem inventário prévio, marque **travado** (sentido, atribuição, quantidade, tempo, condição/exceção, certeza/obrigação, negação/alcance, avaliação, relação, voz/registro — na dúvida, travado), **travado na forma** (literal) ou **livre**. Pergunta do ouvido: **ouvido uma vez, sem ver, entende-se e pronuncia-se sem ambiguidade?** Não ou dúvida -> `risco_sonoro` nomeado.

Só `auditoria` usa JSON fechado de 7 campos (`item`, `marca`, `literal`, `referente`, `relacao`, `restricao`, `risco_sonoro`):

```json
[
  {"item": "fechamento às 21h", "marca": "travado", "literal": null,
   "referente": "a clínica", "relacao": null, "restricao": null,
   "risco_sonoro": "ler às vinte e uma horas"},
  {"item": "nome da agência", "marca": "travado na forma", "literal": "NASA",
   "referente": "a agência espacial", "relacao": null, "restricao": null,
   "risco_sonoro": null}
]
```

## 3. Exemplos

| texto revisado | marca e risco | por quê |
|---|---|---|
| "a clínica passou a fechar às 21h" | travado + risco | valor exato; "nove da noite" só se o registro permitir |
| "clique no link abaixo" (só áudio) | livre + risco | vira instrução ouvível ou vai para `Notas acompanhantes:` |
| "a NASA confirmou" | travado na forma | teste grafia normal antes de expandir |
| "foram 1.250 inscritos" | travado + risco | por extenso: "mil duzentos e cinquenta inscritos" |
| "segundo a prefeitura, até 300 pessoas podem ter sido afetadas" | travado | possibilidade atribuída não vira fato |

Par contrário: número decisivo não arredonda ("cerca de mil" por 1.250 reprova), atribuição não some e nome difícil sem confirmação não ganha respelling inventado.

## 4. Conferência

Esta camada exige passagem prévia pela `human-writing` (IA residual volta para lá), não cria gancho nem reordena revelação e não inventa gíria, hesitação nem intimidade. Confira contrato (com participantes), travados, `risco_sonoro`, `Notas acompanhantes:` e devolução igual de texto já falável.
