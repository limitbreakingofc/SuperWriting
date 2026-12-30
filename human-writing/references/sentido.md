# Sentido: por último, reler o texto inteiro

Critério: reler o texto inteiro depois de inventário, palavra, ritmo e visual, e corrigir só onde o sentido quebra, sem mudar item travado nem inventar fato. Sem quebra nomeável, não mexe.

```text
correção válida ⇔ quebra nomeável ∧ sentido da fonte restaurado
                   ∧ nenhum fato novo ∧ voz igual
```

Quebra de palavra, ritmo ou visual corrige-se aqui, em correção local mínima, numa passada só, sem reabrir etapa. Se a correção local arrisca alterar item travado, não corrija: anote o conflito fora do texto, separado e rotulado. O sentido conferido é o do texto contra a fonte, não a verdade do mundo.

## 1. Vocabulário da camada

- **Quebra**: ponto que obriga a reler — frase sem sustento, ligação faltando, referência sem dono, contradição interna.
- **Ligação**: relação afirmada entre duas ideias (causa, contraste, soma, ordem, condição, exemplo).
- **Referência**: a quem ou a que um pronome, "isso" ou retomada aponta.
- **Salto**: conclusão maior que as premissas dadas, ou ligação afirmada sem passo que a sustente.
- **Ganho**: em uma frase curta, qual quebra saiu.

## 2. Leitura e disparo

Releia o texto inteiro uma vez, na ordem, sem corrigir, marcando tropeços; depois compare cada marca com o inventário. Quebra dispara sozinha quando obriga a reler (referência sem dono, contradição interna, condição separada do que limita). Estranheza sem quebra — frase incomum, ordem inesperada ou ambiguidade construída pelo autor — é voz, não defeito.

No modo `auditoria`, faça em seguida uma conferência opcional com olhos limpos (em subagente fresco quando o host permitir, ou releitura fria isolada) caçando apenas tique residual, *pattern swap* e *over-correction* sobre voz real, sem reabrir etapas.

## 3. Delta do gate nesta camada

Vale o gate global do `SKILL.md`. Nesta camada:
- a correção restaura o sentido da fonte, não troca por outro;
- ligação explicitada é só a que a fonte afirma (vizinhança não é causa afirmada);
- falta dado que fecharia o sentido: aponte ou pergunte, sem completar com suposição;
- clareza que apaga ênfase, suspense ou ambiguidade construída reprova.

## 4. Quebras de sentido e a correção

Guarda: ambiguidade em poesia, ficção e humor pode ser efeito construído; frase longa subordinada em texto jurídico ou acadêmico pode ser precisão; pergunta sem resposta pode ser retórica do autor. Citação, código, dado de tabela e termo definido não se corrigem por estranheza.

| quebra no texto | correção | limite |
|---|---|---|
| referência sem dono: "ele", "isso", "o mesmo" com dois candidatos | repita o nome que a fonte afirma | se a fonte não resolve, declare a dúvida; nunca chute |
| ligação que falta entre ideias relacionadas na fonte | explicite com o conectivo da relação afirmada | duas frases vizinhas não viram causa |
| salto: conclusão maior que as premissas | aponte o passo que falta; encolha só se nasceu na humanização ou o pedido autoriza | conclusão do autor é travada; não invente premissa nem dado |
| contradição interna | restaure o lado que o inventário sustenta | contradição da fonte se declara ou pergunta, sem escolher lado |
| condição, exceção ou ressalva separada do que limita | devolva junto da ação ou regra limitada | condição antes da ação quando a obrigação depende dela |
| quantificador ou grau trocado: "todos" por "muitos", "pode" por "vai" | restaure quantificador, certeza e grau da fonte | correção não reforça nem enfraquece a afirmação |
| tempo ou ordem trocados: efeito antes da causa afirmada | restaure a ordem dos fatos afirmados | ordem de revelação e suspense do autor ficam |
| pergunta sem objeto ou resposta desencontrada | nomeie o objeto com palavra da fonte; aponte o desencontro | não invente pergunta nem resposta que falta |
| promessa não paga na abertura ou fecho que extrapola o corpo | aponte o desencontro; ajuste a promessa só se nasceu na humanização ou o pedido autoriza | não invente entrega nem apague posição do autor |
| frase que obriga a reler: sujeito longe do verbo, negação incerta | correção local mínima: aproxime sujeito e verbo ou repita o nome da fonte | se arriscar item travado, anote o conflito fora do texto |

## 5. Exemplos no ponto de decisão

Par contrastivo completo:

- **Antes:** "Segundo a prefeitura, as equipes seguem no local. Até 300 pessoas podem ter sido afetadas, e o prazo de retorno é sexta, se a água baixar."
- **Depois:** "Segundo a prefeitura, até 300 pessoas podem ter sido afetadas, e as equipes seguem no local. Se a água baixar, o prazo de retorno é sexta."
- **Ganho:** atribuição voltou para junto do número e a condição para antes da ação que limita. Nenhum fato novo; possibilidade atribuída continua possibilidade.
- **Não mexer:** poema com "ela" sem antecedente, efeito construído, fica igual.

| trecho (e o que diz a fonte) | ação | decisão | por quê |
|---|---|---|---|
| "O diretor falou com o gerente e ele aprovou o orçamento." (fonte não diz quem aprovou) | escolher o diretor por ser o sujeito | reprova | referência sem dono na fonte: declare a dúvida ou pergunte |
| "A espera caiu de 14 para 3 dias. As reclamações caíram." (sem causa afirmada) | "Como a espera caiu, as reclamações caíram." | reprova | vizinhança não é causa afirmada |
| ensaio que guarda a posição para o último parágrafo | antecipar a posição para a abertura | reprova | ordem de revelação do autor é voz |
| "Todos os clientes aprovaram." (fonte: "a maioria aprovou") | restaurar "a maioria" | aprova | quantificador trocado muda a afirmação |
| "Se o cliente aprovar, envie. O contrato segue anexo." (condição solta após revisão) | devolver a condição junto da ação | aprova | restaura relação da fonte |
| abertura promete "o erro que custou o emprego dele" (corpo não mostra erro) | inventar o erro | reprova | fato novo proibido; ajuste a promessa ou aponte |
| "A entrega sai amanhã, mas o prazo oficial continua indefinido." (fonte contraditória) | escolher "amanhã" e apagar a indefinição | reprova | contradição da fonte vai com ressalva fora do corpo |

## 6. Limites da camada

1. Correção que altera item travado se desfaz, mesmo deixando mais claro.
2. Fato novo é proibido: falta de dado se aponta ou pergunta.
3. Contradição e ambiguidade da fonte se declaram ou perguntam, nunca se resolvem em silêncio.

## 7. Conferência final

- [ ] texto relido inteiro depois das correções, na ordem, sem tropeço novo
- [ ] inventário conferido item a item: sentido, grau, quantificador e certeza iguais
- [ ] nenhuma ligação afirma relação ausente na fonte; nenhum fato novo entrou
- [ ] referência resolvida onde a fonte resolve; dúvida declarada onde não resolve
- [ ] voz, ênfase, suspense e ambiguidade construída preservados
- [ ] quebra local corrigida no trecho mínimo, sem reabrir etapa; risco em travado anotado fora
- [ ] texto que já fazia sentido voltou igual

Havendo Python 3, rode `scripts/verificar_travados.py fonte saida` (com `--inventario inv.json` no modo `auditoria`) para pegar número, link, citação, código e placeholder alterados antes de entregar.
