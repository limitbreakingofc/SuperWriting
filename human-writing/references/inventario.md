# Inventário: primeiro, o que não pode mudar

Separe **travado**, **travado na forma** e **livre** antes de editar. Humanize só o livre.

```text
sentido(travado na saída) = sentido(travado na fonte)  ∧  forma literal idêntica  ∧  fato novo = ∅
```

Interno por padrão; JSON apenas em `auditoria` ou se pedido. Sem rascunho prévio, a fonte são os fatos dados e o pedido.

- **Travado**: sentido fixo; troca só por equivalente no mesmo grau.
- **Travado na forma**: literal caractere a caractere (citação, nome/grafia, termo definido, código, link, placeholder, formato estrito).
- **Livre**: forma sem sentido, voz nem ênfase. Conectivo/layout só entram sem criar relação ausente na fonte.

No handoff para `spoken-writing`: número, hora, moeda e porcentagem migram de `travado na forma` para `travado` + `risco_sonoro` (por extenso, valor exato); código, placa, telefone e sigla/marca literal seguem `travado na forma`.

## JSON em schema fechado (só `auditoria`)

```json
[
  {"item": "atribuição, teto e possibilidade", "marca": "travado", "literal": null, "referente": "pessoas afetadas", "relacao": "atribui à prefeitura", "restricao": null},
  {"item": "endereço do formulário", "marca": "travado na forma", "literal": "https://exemplo.com/formulario", "referente": "formulário", "relacao": null, "restricao": null},
  {"item": "elogio final sem referente", "marca": "livre", "literal": null, "referente": null, "relacao": null, "restricao": null}
]
```

Exatamente os 6 campos (`item`, `marca`, `literal`, `referente`, `relacao`, `restricao`); `marca` só `travado`, `travado na forma` ou `livre`; `literal` exato só em `travado na forma` (`null` nos demais). Campo extra, marca nova ou `literal` em livre reprova.

## Teste da marca

Se mudar isto, altera algum destes? Quem fala/atribui; o quê/quanto/quando/onde; condição/exceção/ordem; certeza/obrigação (`pode`, `deve`, `é vedado`, `talvez`, `até`, `quase`, `sempre`, `nunca`); negação/quantificador e alcance; avaliação/conclusão do autor; relação (soma, prioridade, exclusão, insuficiência, causa, contraste) ou pressuposto de pergunta; voz/registro. Algum "sim" -> **travado**; nenhum -> **livre**. Não saber responder marca **travado**.

Avaliação sobre coisa nomeada com grau ("foi um marco") é travada; cauda elogiosa sem referente (", destacando compromisso robusto") é livre. Categoria não decide a marca: "mas"/"portanto" carregam relação; condição antes da ação carrega obrigação; repetição pode ser ênfase; maneirismo de IA não é voz do autor.

## Exemplos

| fonte | item | marca | por quê |
|---|---|---|---|
| "foi um marco para a empresa" | grau da importância | travado | "passo" rebaixa a avaliação |
| "não só vendeu mais, também fidelizou" | relação de soma | travado | virar "vender não basta" vira insuficiência |
| "segundo a prefeitura, até 300 pessoas podem ter sido afetadas" | atribuição, `até`, `podem` | travado | sem eles, possibilidade vira fato |
| "a clínica passou a fechar às 21h, destacando seu compromisso robusto" | elogio final | livre | sem fato; o travado é o horário |
| "atualizou o servidor, reduzindo a resposta de 480 ms para 190 ms" | gerúndio final | travado | carrega dado mensurável |
| "É vedado o compartilhamento de credenciais. O acesso será revogado imediatamente em caso de descumprimento." | obrigação e consequência | travado | suavizar enfraquece a norma |
| "A entrega sai amanhã, mas o prazo oficial continua indefinido." | previsão e prazo oficial | travado | não fundir previsão com prazo |

## Lacunas e conferência

Falta central ou contradição/ambiguidade que muda sentido: pergunte ou declare fora do texto (ambiguidade intencional é travada; erro óbvio de digitação sem risco pode corrigir). Com Python 3: `scripts/verificar_travados.py fonte saida --inventario inv.json`.
