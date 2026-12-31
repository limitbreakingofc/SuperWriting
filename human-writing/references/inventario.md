# Inventário: primeiro, o que não pode mudar

Separe **travado**, **travado na forma** e **livre** antes de editar. Humanize só o livre.

```text
sentido(travado na saída) = sentido(travado na fonte)  ∧  forma literal idêntica  ∧  fato novo = ∅
```

Interno por padrão; escrito em JSON apenas no modo `auditoria` ou se pedido. Sem rascunho prévio, a fonte são os fatos dados e o pedido.

## 1. Categorias e fluxo

- **Travado**: sentido não muda; palavra troca só por equivalente no mesmo grau.
- **Travado na forma**: literal caractere a caractere — citação, nome/grafia, termo definido, código, link, placeholder e formato estrito.
- **Livre**: forma de contar sem alterar sentido, voz nem ênfase. Conectivo/organização só entram se não afirmarem relação ausente na fonte.

Fluxo: leia fonte e pedido inteiros -> marque itens e ligações decisivos pelo teste abaixo -> resolva falta/contradição antes de editar. No handoff para `spoken-writing`: número, hora, moeda e porcentagem migram de `travado na forma` para `travado` + `risco_sonoro` (saem por extenso, valor exato); código, placa, telefone e sigla/marca literal seguem `travado na forma`.

## 2. JSON em schema fechado (só modo `auditoria`)

```json
[
  {"item": "atribuição, teto e possibilidade", "marca": "travado",
   "literal": null, "referente": "pessoas afetadas",
   "relacao": "atribui à prefeitura", "restricao": null},
  {"item": "endereço do formulário", "marca": "travado na forma",
   "literal": "https://exemplo.com/formulario", "referente": "formulário",
   "relacao": null, "restricao": null},
  {"item": "elogio final sem referente", "marca": "livre",
   "literal": null, "referente": null, "relacao": null, "restricao": null}
]
```

Exatamente os 6 campos (`item`, `marca`, `literal`, `referente`, `relacao`, `restricao`); `marca` só `travado`, `travado na forma` ou `livre`; `literal` exato só em `travado na forma` (`null` nos demais); demais campos texto curto ou `null`. Campo extra, marca nova ou `literal` em item livre reprova: corrija antes de humanizar.

## 3. O teste da marca

Se eu mudar isto, altera algum destes?
- quem fala/afirma ou a quem se atribui;
- o quê, quanto, quando ou onde;
- condição, exceção ou ordem obrigatória;
- certeza ou obrigação (`pode`, `deve`, `é vedado`, `talvez`, `até`, `quase`, `sempre`, `nunca`);
- negação, quantificador (`todos`, `alguns`, `nenhum`) e seu alcance;
- avaliação, importância ou conclusão do autor;
- relação (soma, prioridade, exclusão, insuficiência, causa, contraste) ou pressuposto de pergunta;
- voz do autor ou registro do gênero.

Algum "sim" -> **travado**. Nenhum -> **livre**. Não saber responder marca **travado**.

Avaliação sobre coisa nomeada com grau ("foi um marco") é travada; cauda elogiosa sem referente (", destacando compromisso robusto") é livre (teste: apagar perde juízo decisivo?). Categoria não decide a marca: "mas"/"portanto" carregam relação; condição antes da ação carrega obrigação; repetição pode ser ênfase. Maneirismo de IA não é voz do autor.

## 4. Exemplos no ponto de decisão

| fonte | item | marca | por quê |
|---|---|---|---|
| "foi um marco para a empresa" | grau da importância | travado | "passo" rebaixa a avaliação |
| "não só vendeu mais, também fidelizou" | relação de soma | travado | virar "vender não basta" troca para insuficiência |
| "segundo a prefeitura, até 300 pessoas podem ter sido afetadas" | atribuição, `até` e `podem` | travado | sem eles, possibilidade vira fato |
| "a clínica passou a fechar às 21h, destacando seu compromisso robusto" | elogio final | livre | sem fato novo; o travado é o horário |
| "atualizou o servidor, reduzindo a resposta de 480 ms para 190 ms" | gerúndio final | travado | carrega dado mensurável |
| "É vedado o compartilhamento de credenciais. O acesso será revogado imediatamente em caso de descumprimento." | obrigação e consequência | travado | suavizar enfraquece a norma |
| "A entrega sai amanhã, mas o prazo oficial continua indefinido." | previsão e prazo oficial | travado | podem coexistir; não fundir os dois |

## 5. Lacunas, contradições e conferência

- **Falta central**: pergunte ou entregue só o sustentado e declare a lacuna fora do texto.
- **Contradição/ambiguidade**: não escolha em silêncio; pergunte ou declare fora. Ambiguidade intencional (humor, suspense, poesia) é travada. Erro óbvio de digitação sem risco de sentido pode corrigir.
- **Conferência**: confira 1 a 1 nomes, números, datas, unidades, links, atribuição, negação/alcance, certeza/obrigação, condição/exceção, avaliação/relação, voz e ausência de fato novo. Com Python 3: `scripts/verificar_travados.py fonte saida --inventario inv.json`.
