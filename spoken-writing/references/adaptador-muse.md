# Adaptador Muse: texto puro, intenção em pontuação e palavra

Só entra com o destino nomeado: a resposta em áudio daqui. O que dá para saber sem inventar é o contrato da ferramenta de síntese, não o motor por trás dela: entrada é texto puro, sem SSML, audio tag nem campo de estilo documentados. Português está entre os idiomas suportados, com locale `pt_BR`; velocidade ajustável com padrão no meio da faixa; roteiro longo se fatia em trechos cortados em fronteira de frase.

Consequência direta: toda intenção de pausa, ênfase e pronúncia precisa caber na pontuação, na quebra de frase e na escolha da palavra, porque não há marcação para onde traduzir. Tag de outro motor colada aqui é texto comum e pode ser lida em voz alta. A conversa por voz ao vivo é outra superfície: não presuma mesmo motor nem mesmo controle.

## Tradução da intenção

| intenção | aqui |
|---|---|
| pausa curta | vírgula onde se respira, ou travessão curto |
| pausa longa | ponto final e frase nova; parágrafo para pausa maior |
| ênfase | palavra forte no fim da frase, respiro antes dela; sem caixa alta por padrão |
| número, hora, sigla | por extenso, como saíram do núcleo |
| pronúncia ambígua | palavra equivalente ou contexto que desambigua; respelling só como hipótese testada ouvindo o resultado |
| estilo do turno | escolha da palavra e do ritmo no texto; não há campo de estilo |
| duração | cortar palavra livre; velocidade é ajuste fino, não conserto de texto longo |

Markdown, citação, link e artefato de página ficam fora do texto falado; o que precisa acompanhar vai em texto separado, fora do áudio. Endereço e abreviatura se escrevem do jeito que devem soar.

## Regras

- **Texto limpo é a versão do motor.** Sem marcação para acrescentar, a entrega é o texto limpo igual, conferido para este destino. Inventar sintaxe — colchete, asterisco, caixa alta em tudo — reprova: vira leitura literal ou ruído.
- **Fatia em fronteira de frase.** Roteiro longo se divide onde a ideia fecha, nunca no meio da oração; cada trecho precisa se sustentar ouvido sozinho, com referente claro.
- **Ouvir quando importa.** Pronúncia e ritmo decisivos se conferem ouvindo o áudio gerado, na peça de prova. Sem ouvir, não prometa que a pausa ou a pronúncia saíram como o esperado.
- **Velocidade comedida.** Ajuste de velocidade é calibração da voz, não regra do texto; extremo cobra naturalidade e não resolve texto que não cabe — corta-se palavra.

## Exemplos no ponto de decisão

| intenção | texto para o Muse |
|---|---|
| pausa antes da conclusão | "…e o resultado foi esse. Ninguém esperava." |
| ênfase no número | "Foram mil duzentos e cinquenta inscritos. Um recorde." |
| nome difícil sem pronúncia confirmada | manter grafia normal e declarar o risco fora do áudio; testar ouvindo |
| link para acompanhar | fora do texto falado, em texto separado |

Par contrário: `[long pause]` ou `<break>` colados aqui podem ser lidos em voz alta, palavra por palavra. Caixa alta em toda palavra forte não garante ênfase e suja o texto que acompanha o áudio. Reticências em toda frase vira hesitação plantada. O controle portátil — pontuação, quebra e palavra bem escolhida — é todo o controle que existe aqui, e é suficiente quando o núcleo fez o trabalho.

## Conferência

- [ ] nenhuma sintaxe de outro motor no texto
- [ ] pausa e ênfase só em pontuação, posição e palavra
- [ ] número, hora e sigla por extenso; markdown e link fora da fala
- [ ] fatia em fronteira de frase, referente claro em cada trecho
- [ ] pronúncia decisiva conferida ouvindo, ou risco declarado
- [ ] palavras iguais às do texto limpo
