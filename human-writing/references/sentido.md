# Sentido: por último, reler o texto inteiro

Releia o texto inteiro após inventário, palavra, ritmo e visual; corrija só onde o sentido quebra, sem mudar travado nem inventar fato.

```text
correção válida ⇔ quebra nomeável ∧ sentido da fonte restaurado ∧ nenhum fato novo ∧ voz igual
```

Corrija em correção local mínima, numa passada, sem reabrir etapa. Se arriscar item travado, anote o conflito fora do texto. Confere-se sentido contra a fonte, não verdade do mundo.

## Leitura e delta do gate

Releia inteiro marcando tropeços e compare com o inventário. Quebra dispara quando obriga a reler; estranheza intencional (poesia, ficção, humor, jurídico/acadêmico, retórica) é voz. Confira trocas silenciosas reconstruindo pares da saída contra a fonte (em "Ana paga 30 e Bia paga 40", inverter nomes preserva os números mas quebra as obrigações).

Vale o gate global (`SKILL.md`): a correção restaura a fonte; explicite só ligação afirmada (vizinhança não é causa afirmada); dado ausente se aponta ou pergunta; clareza que apaga ênfase, suspense ou ambiguidade construída reprova.

## Quebras e correção

| quebra no texto | correção | limite |
|---|---|---|
| referência sem dono ("ele", "isso", "o mesmo" ambíguo) | repita o nome da fonte | se a fonte não resolve, declare dúvida |
| ligação ausente / tempo ou ordem invertidos | explicite relação afirmada; restaure ordem dos fatos | duas frases vizinhas não viram causa; suspense fica |
| salto ou promessa não paga / fecho extrapolado | aponte; ajuste só se nasceu na edição ou pedido autoriza | não inventar premissa/entrega nem apagar conclusão do autor |
| contradição interna | restaure o lado do inventário | contradição da fonte se declara ou pergunta |
| condição, exceção ou ressalva solta | devolva junto da ação limitada | condição antes da ação se obrigação depende dela |
| quantificador ou grau trocado ("todos"/"muitos", "pode"/"vai") | restaure quantificador, certeza e grau | sem reforçar nem enfraquecer |
| sujeito longe do verbo / negação incerta / pergunta desencontrada | correção local mínima aproximando termos ou nomeando objeto | risco em travado vira nota fora |

## Exemplos

Par contrastivo completo:

- **Antes:** "Até 300 pessoas podem ter sido afetadas, segundo a prefeitura, e o prazo de retorno é sexta, se a água baixar."
- **Depois:** "Segundo a prefeitura, até 300 pessoas podem ter sido afetadas. Se a água baixar, o prazo de retorno é sexta."
- **Ganho:** fonte explícita na estimativa e condição colada ao prazo, sem atribuir o prazo à prefeitura.
- **Antes (quebra de revisão apressada):** "A escola atualizou o calendário e cortou as faltas pela metade. Ela anunciou que o novo horário vale para todos os alunos." *(fonte: "A escola atualizou o calendário em março. No mesmo bimestre, as faltas caíram pela metade. A diretora anunciou que o novo horário vale para os alunos do turno da tarde.")*
- **Depois:** "A escola atualizou o calendário em março; no mesmo bimestre, as faltas caíram pela metade. A diretora anunciou que o novo horário vale para os alunos do turno da tarde."
- **Ganho:** desfez causa inventada, devolveu o sujeito ("a diretora") e restaurou o alcance ("turno da tarde").
- **Não mexer:** poema com "ela" sem antecedente (efeito construído).

| trecho (e fonte) | ação | decisão | por quê |
|---|---|---|---|
| "O diretor falou com o gerente e ele aprovou." (fonte não diz quem) | escolher o diretor | reprova | ambiguidade da fonte se declara |
| "A espera caiu de 14 para 3 dias. As reclamações caíram." (sem causa) | "Como a espera caiu..." | reprova | vizinhança não é causa afirmada |
| ensaio guarda posição pro fim | antecipar na abertura | reprova | ordem de revelação é voz |
| "Todos aprovaram." (fonte: "a maioria") | restaurar "a maioria" | aprova | quantificador muda fato |
| abertura promete erro que o corpo não tem | inventar o erro | reprova | fato novo proibido |
| "A entrega sai amanhã, mas o prazo oficial continua indefinido." | apagar a indefinição | reprova | previsão ≠ prazo oficial |

Fato novo é proibido; contradição e ambiguidade da fonte se declaram. Com Python 3: `scripts/verificar_travados.py fonte saida` (`--inventario inv.json` em `auditoria`).
