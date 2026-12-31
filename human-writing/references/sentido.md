# Sentido: por último, reler o texto inteiro

Releia o texto inteiro após inventário, palavra, ritmo e visual; corrija só onde o sentido quebra, sem mudar travado nem inventar fato.

```text
correção válida ⇔ quebra nomeável ∧ sentido da fonte restaurado ∧ nenhum fato novo ∧ voz igual
```

Quebra corrige-se aqui em correção local mínima, numa passada, sem reabrir etapa. Se arriscar item travado, não corrija: anote o conflito fora do texto, separado e rotulado. Confere-se sentido contra a fonte, não verdade do mundo.

## 1. Leitura, disparo e delta do gate

Releia inteiro uma vez marcando tropeços; compare cada marca com o inventário. Quebra dispara quando obriga a reler (referência sem dono, contradição interna, condição solta). Estranheza intencional (poesia, ficção, humor, sintaxe jurídica/acadêmica, pergunta retórica) é voz, não defeito.

Confira também trocas silenciosas: em "Ana paga 30 e Bia paga 40", inverter nomes mantém os números mas quebra as duas obrigações. Reconstrua os pares da saída contra a fonte.

Vale o gate global (`SKILL.md`). Nesta camada:
- a correção restaura o sentido da fonte;
- só explicite ligação afirmada na fonte (vizinhança não é causa afirmada);
- dado ausente se aponta ou pergunta, sem completar por suposição;
- clareza que apaga ênfase, suspense ou ambiguidade construída reprova.

## 2. Quebras de sentido e correção

| quebra no texto | correção | limite |
|---|---|---|
| referência sem dono ("ele", "isso", "o mesmo" ambíguo) | repita o nome da fonte | se a fonte não resolve, declare a dúvida; nunca chute |
| ligação ausente entre ideias ligadas na fonte | explicite com o conectivo da relação afirmada | duas frases vizinhas não viram causa |
| salto (conclusão maior que premissas) | aponte a lacuna; encolha só se nasceu na edição ou pedido autoriza | conclusão do autor é travada; não inventar premissa |
| contradição interna | restaure o lado sustentado pelo inventário | contradição da fonte se declara ou pergunta |
| condição, exceção ou ressalva solta | devolva junto da ação limitada | condição antes da ação quando obrigação depende dela |
| quantificador ou grau trocado ("todos"/"muitos", "pode"/"vai") | restaure quantificador, certeza e grau da fonte | sem reforçar nem enfraquecer |
| tempo ou ordem invertidos (efeito antes da causa afirmada) | restaure a ordem dos fatos | ordem de revelação e suspense do autor ficam |
| pergunta sem objeto ou resposta desencontrada | nomeie o objeto da fonte; aponte desencontro | não inventar pergunta nem resposta |
| promessa não paga ou fecho extrapolado | aponte; ajuste só se nasceu na edição ou pedido autoriza | não inventar entrega nem apagar posição |
| sujeito longe do verbo / negação incerta | correção local mínima aproximando sujeito/verbo ou nome | risco em travado vira nota fora do texto |

## 3. Exemplos no ponto de decisão

Par contrastivo completo:

- **Antes:** "Até 300 pessoas podem ter sido afetadas, segundo a prefeitura, e o prazo de retorno é sexta, se a água baixar."
- **Depois:** "Segundo a prefeitura, até 300 pessoas podem ter sido afetadas. Se a água baixar, o prazo de retorno é sexta."
- **Ganho:** estimativa com fonte explícita e condição junto do prazo, sem atribuir o prazo à prefeitura.
- **Antes (quebra criada por revisão apressada):** "A escola atualizou o calendário e cortou as faltas pela metade. Ela anunciou que o novo horário vale para todos os alunos." *(fonte: "A escola atualizou o calendário em março. No mesmo bimestre, as faltas caíram pela metade. A diretora anunciou que o novo horário vale para os alunos do turno da tarde.")*
- **Depois:** "A escola atualizou o calendário em março; no mesmo bimestre, as faltas caíram pela metade. A diretora anunciou que o novo horário vale para os alunos do turno da tarde."
- **Ganho:** desfez causa inventada, devolveu o sujeito certo ("a diretora") e restaurou o alcance ("turno da tarde", não "todos").
- **Não mexer:** poema com "ela" sem antecedente (efeito construído) fica igual.

| trecho (e fonte) | ação | decisão | por quê |
|---|---|---|---|
| "O diretor falou com o gerente e ele aprovou." (fonte não diz quem) | escolher o diretor | reprova | ambiguidade da fonte se declara ou pergunta |
| "A espera caiu de 14 para 3 dias. As reclamações caíram." (sem causa) | "Como a espera caiu..." | reprova | vizinhança não é causa afirmada |
| ensaio guarda posição pro fim | antecipar na abertura | reprova | ordem de revelação é voz |
| "Todos aprovaram." (fonte: "a maioria") | restaurar "a maioria" | aprova | quantificador muda a afirmação |
| abertura promete erro que o corpo não tem | inventar o erro | reprova | fato novo proibido |
| "A entrega sai amanhã, mas o prazo oficial continua indefinido." | apagar a indefinição | reprova | previsão ≠ prazo oficial |

## 4. Conferência

Fato novo é proibido; contradição e ambiguidade da fonte se declaram, nunca se resolvem em silêncio. Releia inteiro após correções contra o inventário (sentido, grau, quantificador, certeza, referente, voz) e, com Python 3, rode `scripts/verificar_travados.py fonte saida` (`--inventario inv.json` em auditoria).
