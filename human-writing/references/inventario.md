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

Entregue uma lista JSON de objetos. Cada objeto tem exatamente os 6 campos a seguir.

| Campo | Valor |
| --- | --- |
| `item` | descrição em texto não vazio |
| `marca` | `travado`, `travado na forma` ou `livre` |
| `literal` | trecho exato e não vazio para `travado na forma`, `null` nos demais casos |
| `referente` | texto ou `null` |
| `relacao` | texto ou `null` |
| `restricao` | texto ou `null` |

Campo extra, campo ausente, marca desconhecida ou literal incompatível invalidam o inventário.

## Teste da marca

A mudança afeta autoria, atribuição, fato, valor, tempo, lugar, condição, exceção, ordem, certeza, obrigação, negação, quantidade ou alcance? Altera avaliação, conclusão, relação lógica, pressuposto, voz ou registro? Qualquer mudança nesses pontos exige a marca **travado**. Sem alteração, a forma pode ser **livre**. Não saber responder marca **travado**.

Categoria não decide a marca. Preserve a avaliação do autor e seu grau quando o referente estiver identificado. Um elogio sem referente pode ser livre. Mantenha o vínculo entre condição e ação, a relação expressa pelo conectivo e a ênfase da repetição autoral. Distinga a voz do autor de padrões artificiais.

## Lacunas e conferência

Se faltar informação essencial ou houver contradição ou ambiguidade que mude o sentido, pergunte ou sinalize fora do texto. Preserve a ambiguidade intencional. Corrija erro de digitação evidente quando não houver risco. Na auditoria com Python 3, passe o inventário a `scripts/verificar_travados.py` com `--inventario`.
