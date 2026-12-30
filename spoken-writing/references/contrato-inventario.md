# Contrato de escuta e inventário falado

Antes de trocar uma palavra: contrato diz para quem o texto soa; inventário separa **travado** de **livre** e marca **risco sonoro**. Prepare para o ouvido só o livre.

```text
invariante: sentido(travado na saída) = sentido(travado no texto revisado)
            forma literal idêntica  ∧  fato novo = ∅
            risco sonoro resolvido ou declarado fora do texto
```

Contrato e inventário são internos, salvo pedido ou modo `auditoria`. Texto já falável volta igual.

## 1. Contrato: para quem soa

Preencha só o que o pedido dá ou o destino implica. Faltou algo que muda o centro: pergunte. No resto, use padrão declarado (uma escuta, sem tela, sem duração fechada, monólogo, registro do autor), anotado fora do texto quando decidir alguma troca. Diagnóstico e ajuste pontual usam contrato curto (destino e tela bastam).

| campo | decide |
|---|---|
| quem ouve | vocabulário e contexto antes do detalhe; familiaridade, idade, segunda língua, ruído, legenda e atenção dividida mudam densidade, repetição, pausa e reancoragem, sem simplificar fato |
| uma vez ou pode voltar | repetição de referente, sinal de virada, número que precisa pousar |
| tela ou só áudio | referência visual fica, vira instrução ouvível ou sai (com `Notas acompanhantes:` opcional se houver link/tabela útil) |
| participantes | monólogo ou diálogo/multi-speaker (muda identificação de falante, tamanho de turno e API do motor) |
| duração | cortar palavra livre, nunca acelerar a voz; estimativa é faixa, nunca promessa |
| humano, TTS ou os dois | no TTS, pontuação e palavra carregam tudo; no humano, a página ajuda |
| registro e voz do autor | contração e palavra comum onde o registro permite, sem gíria inventada |
| motor nomeado | só registra aqui; marcação é do adaptador, no fim |

## 2. Reuso do inventário e schema

Se o texto veio da `human-writing`, **reaproveite** o inventário sem refazê-lo do zero e acrescente `risco_sonoro` a cada item. Guarde o inventário original para a comparação final. Na transição da página para o áudio, número, hora, moeda e porcentagem passam de `travado na forma` para `travado` + `risco_sonoro` (saem por extenso mantendo o valor exato); código, placa, telefone e sigla/marca literal seguem `travado na forma`.

Para uma quantidade, guarde o valor **com unidade e sinal** em `item`, coloque `literal: null` e registre a leitura em `risco_sonoro`. Para um código como LA 3412, preserve o literal mesmo com dígitos. Separe do inventário da fala os itens transferidos para notas e confira cada um contra a fonte. Passe ao verificador apenas o inventário correspondente ao texto narrado.

Se rodar sem inventário prévio, classifique cada item (menor informação capaz de mudar sentido) como **travado** (sentido fixo; forma pode variar no mesmo grau), **travado na forma** (literal caractere a caractere) ou **livre** (forma sem sentido, voz nem ênfase), perguntando se mudar afeta: quem afirma/atribui; o quê/quanto/quando/onde; condição/exceção/ordem; certeza ou obrigação (`pode`, `deve`, `é vedado`, `talvez`, `até`, `nunca`); negação/quantificador e alcance; avaliação/conclusão do autor; relação entre ideias; objetivo da pergunta; voz/registro. Qualquer "sim" ou dúvida marca **travado**; nenhum "sim" marca **livre**.

Pergunta adicional do ouvido: **ouvido uma vez, sem ver, entende-se e pronuncia-se sem ambiguidade?** Não ou dúvida → `risco_sonoro` nomeado (número/unidade, data/hora, nome difícil, sigla, termo estrangeiro, homófono, símbolo, link, referência visual).

Só `auditoria` escreve JSON em schema fechado (sete campos exatos; `marca` só `travado`, `travado na forma` ou `livre`; `literal` só em `travado na forma`, `null` nos outros; demais campos texto curto ou `null`):

```json
[
  {"item": "fechamento às 21h", "marca": "travado", "literal": null,
   "referente": "a clínica", "relacao": null, "restricao": null,
   "risco_sonoro": "ler às vinte e uma horas"},
  {"item": "instrução do link", "marca": "livre", "literal": null,
   "referente": "o formulário", "relacao": null, "restricao": "só áudio, sem tela",
   "risco_sonoro": "referência visual: 'abaixo' não se ouve"},
  {"item": "nome da agência", "marca": "travado na forma", "literal": "NASA",
   "referente": "a agência espacial", "relacao": null, "restricao": null,
   "risco_sonoro": null}
]
```

## 3. Exemplos no ponto de decisão

| texto revisado | item | marca e risco | por quê |
|---|---|---|---|
| "a clínica passou a fechar às 21h" | horário | travado + risco | valor igual; "nove da noite" só se registro e precisão permitirem |
| "clique no link abaixo" (só áudio) | referência visual | livre + risco | vira instrução ouvível ou sai para `Notas acompanhantes:`; com tela, fica |
| "a NASA confirmou" | sigla conhecida | travado na forma, sem risco | teste a grafia original antes de considerar uma expansão |
| "foram 1.250 inscritos" | número | travado + risco | por extenso, mesmo valor: "mil duzentos e cinquenta inscritos" |
| "segundo a prefeitura, até 300 pessoas podem ter sido afetadas" | atribuição, `até`, `podem` | travado | possibilidade atribuída não pode virar fato |
| texto já falável, ritmo bom | tudo | — | volta igual; mexer sem ganho ouvido reprova |

Par contrário: número decisivo nunca arredonda por economia ("cerca de mil" por 1.250 reprova). Atribuição nunca some para encurtar. Nome difícil sem pronúncia confirmada não ganha grafia inventada: declare o risco fora do texto.

## 4. Limites da camada

1. Não re-humaniza e não começa sem a etapa anterior: a entrada exige texto já humanizado pela `human-writing` (sempre, mesmo se parecer limpo). Sem essa passagem, ou com característica de IA residual, volte para `human-writing` e só depois retorne aqui.
2. Não cria gancho nem reordena revelação do autor.
3. Não inventa pronúncia, gíria, hesitação nem intimidade.
4. Na dúvida, travado; entre parar e inventar, parar.

## 5. Conferência

- [ ] contrato só com pedido e destino (incluindo participantes); padrão declarado onde faltou
- [ ] travados iguais ao texto revisado: número, negação, condição, grau e atribuição
- [ ] risco sonoro listado; número/hora/moeda migrados de `travado na forma` no handoff sem mudar valor
- [ ] referência visual só com tela; links/tabelas descartados separados em `Notas acompanhantes:` quando útil
- [ ] nenhum fato, gíria, hesitação ou intimidade inventados
- [ ] texto já falável voltou igual
