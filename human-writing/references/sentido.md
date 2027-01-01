# Sentido: por último, reler o texto inteiro

Releia o texto inteiro após inventário, palavra, ritmo e visual; corrija só onde o sentido quebra, sem mudar travado nem inventar fato.

```text
correção válida ⇔ quebra nomeável ∧ sentido da fonte restaurado ∧ nenhum fato novo ∧ voz igual
```

Faça a correção local mínima, numa passada, sem reabrir etapa. Se arriscar item travado, anote o conflito fora do texto. Confere-se sentido contra a fonte, não verdade do mundo.

## Leitura e delta do gate

Releia o texto e compare cada trecho com o inventário. Corrija o que obriga a reler, respeitando a estranheza intencional do autor. Reconstrua as ligações entre sujeitos, valores e obrigações para localizar trocas silenciosas. Distinga previsão de prazo oficial.

Vale o gate global (`SKILL.md`): a correção restaura a fonte; explicite só ligação afirmada (vizinhança não é causa afirmada); dado ausente se aponta ou pergunta; clareza que apaga ênfase, suspense ou ambiguidade construída reprova.

## Quebras e correção

| quebra no texto | correção | limite |
|---|---|---|
| referência sem dono | repita o nome da fonte | se a fonte não resolve, declare dúvida |
| ligação ausente / tempo ou ordem invertidos | explicite relação afirmada; restaure ordem dos fatos | duas frases vizinhas não viram causa; suspense fica |
| salto ou promessa não paga / fecho extrapolado | aponte; ajuste só se nasceu na edição ou pedido autoriza | não inventar premissa/entrega nem apagar conclusão do autor |
| contradição interna | restaure o lado do inventário | contradição da fonte se declara ou pergunta |
| condição, exceção ou ressalva solta | devolva junto da ação limitada | condição antes da ação se obrigação depende dela |
| quantificador ou grau trocado | restaure quantificador, certeza e grau | sem reforçar nem enfraquecer |
| sujeito longe do verbo / negação incerta / pergunta desencontrada | correção local mínima aproximando termos ou nomeando objeto | risco em travado vira nota fora |

Fato novo é proibido. Declare a contradição ou ambiguidade da fonte. Use `scripts/verificar_travados.py` com Python 3 e informe `--inventario` em auditoria.
