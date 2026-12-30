# Adaptador Muse: texto puro, intenção em pontuação e palavra

Só entra com o destino nomeado, sobre o texto limpo fechado (regras comuns em `SKILL.md`, seção *Intenção e adaptador*). O contrato conhecido é o da ferramenta de síntese: entrada em texto puro, sem SSML, audio tag nem campo de estilo documentados. Locale `pt_BR` suportado; velocidade ajustável com padrão no meio da faixa; texto longo fatiado em fronteira de frase.

Toda intenção de pausa, ênfase e pronúncia precisa caber na pontuação, na quebra de frase e na escolha da palavra. Tag de outro motor colada aqui é texto comum e pode ser lida em voz alta. Conversa por voz ao vivo é outra superfície: não presuma mesmo motor nem mesmo controle.

## Tradução da intenção

| intenção | aqui |
|---|---|
| pausa curta | vírgula se a sintaxe permitir, ou travessão em um aparte |
| pausa longa | ponto final e frase nova; parágrafo para pausa maior |
| ênfase | palavra forte no fim da frase, respiro antes dela; sem caixa alta por padrão |
| número, hora, sigla | quantidade por extenso, identificador literal e sigla como saíram do núcleo |
| pronúncia ambígua | palavra equivalente ou contexto que desambigua; respelling só como hipótese testada ouvindo |
| estilo do turno | escolha de palavra e ritmo no texto; não há campo de estilo |
| duração | cortar palavra livre; velocidade é ajuste fino, não conserto de texto longo |

Markdown, citação, link, tabela e artefato de página ficam fora do texto falado; o que precisa acompanhar vai em `Notas acompanhantes:`, fora do áudio. Endereço e abreviatura escrevem-se como devem soar.

## Regras

- **Texto limpo é a versão do motor.** Sem marcação para acrescentar, a entrega é o texto limpo igual. Inventar sintaxe (colchete, asterisco, caixa alta em série) vira leitura literal ou ruído.
- **Fatia em fronteira de frase.** Divida onde a ideia fecha, nunca no meio da oração; cada trecho precisa se sustentar ouvido sozinho, com referente claro.
- **Ouvir quando importa.** Pronúncia e ritmo decisivos conferem-se ouvindo o áudio gerado na peça de prova. Sem ouvir, não prometa que pausa ou pronúncia saíram como esperado.
- **Velocidade comedida.** Ajuste extremo cobra naturalidade e não resolve texto longo — corte palavra livre.

## Exemplos no ponto de decisão

| intenção | texto para o Muse |
|---|---|
| pausa antes da conclusão | "O teste terminou na sexta-feira. Ninguém esperava aquele resultado." |
| ênfase no número, com recorde confirmado | "Foi um recorde. Foram mil duzentos e cinquenta inscritos." |
| nome difícil sem pronúncia confirmada | manter grafia normal e declarar o risco fora do áudio; testar ouvindo |
| link para acompanhar | fora do texto falado, em `Notas acompanhantes:` |

Par contrário: `[long pause]` ou `<break>` colados aqui podem ser lidos em voz alta, palavra por palavra. Caixa alta em toda palavra forte não garante ênfase e suja o texto que acompanha o áudio. Reticências em toda frase viram hesitação plantada.

## Conferência

- [ ] nenhuma sintaxe de outro motor no texto (`verificar_falado.py --motor muse --limpo limpo.txt texto.txt`)
- [ ] pausa e ênfase só em pontuação, posição e palavra
- [ ] quantidade por extenso e sigla conferida no texto limpo. Links e marcação visual ficam fora da fala
- [ ] fatia em fronteira de frase, referente claro em cada trecho
- [ ] pronúncia decisiva conferida ouvindo, ou risco declarado
- [ ] palavras iguais às do texto limpo
