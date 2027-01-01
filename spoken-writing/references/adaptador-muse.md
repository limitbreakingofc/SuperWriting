# Adaptador Muse: texto puro, intenção em pontuação e palavra

Só entra com destino nomeado sobre o texto limpo fechado (regras comuns em `SKILL.md`). O contrato de síntese aceita apenas texto puro (`pt_BR`), sem SSML, audio tags nem campo de estilo; velocidade padrão no meio da faixa; texto longo fatiado em fronteira de frase.

Toda intenção de pausa, ênfase e pronúncia cabe em pontuação, quebra e escolha de palavra. Tag de outro motor aqui vira texto comum e pode ser lida em voz alta. Conversa ao vivo é outra superfície: não presuma o mesmo motor.

## Tradução da intenção

| intenção | aqui |
|---|---|
| pausa curta / longa | vírgula sintática ou travessão de aparte; ponto final e frase nova / parágrafo para pausa maior |
| ênfase | palavra forte no fim da frase com respiro antes; sem caixa alta por padrão |
| número, hora, sigla | quantidade por extenso, identificador literal e sigla vindos do núcleo |
| pronúncia ambígua | equivalente ou contexto claro; respelling só como hipótese testada ouvindo |
| estilo e duração | escolha de palavra e ritmo; corte livre para caber no tempo, velocidade só ajuste fino |

Markdown, link, tabela e artefato de página ficam fora da fala (o que precisar acompanhar vai em `Notas acompanhantes:`). Endereço e abreviatura vão como devem soar.

## Regras

- **Texto limpo é a entrega.** Sem marcação para acrescentar; inventar colchete, asterisco ou caixa alta em série gera ruído.
- **Fatia em fronteira de frase.** Divida onde a ideia fecha, mantendo referente claro em cada trecho.
- **Ouvir quando importa.** Pronúncia e ritmo decisivos só se confirmam ouvindo na prova; sem ouvir, não prometa resultado.
- **Velocidade comedida.** Ajuste extremo tira naturalidade e não resolve texto longo.

## Conferência

Confira: zero sintaxe de outro motor (valide em `verificar_falado.py` com `--motor` e `--limpo`), pausa/ênfase só por pontuação e posição, quantidades por extenso, links fora da fala, fatias em fronteira de frase, pronúncia conferida ou risco declarado e palavras idênticas ao texto limpo.
