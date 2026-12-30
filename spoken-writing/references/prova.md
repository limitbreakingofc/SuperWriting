# Prova: só quando vai gerar áudio

Uma marcação aceita pelo motor ainda pode ter efeito diferente do esperado. Prova é conferir o áudio gerado contra o inventário antes de gastar a rodada completa. Sem geração, esta peça não entra — texto limpo conferido na escuta é a entrega.

## Ordem

1. **Aprovação do texto exato e consentimento.** A pessoa aprova o texto exato na versão do motor escolhido antes de geração que custa crédito ou cota. Qualquer edição depois pede aprovação nova; escolher uma prévia não aprova o todo. Voz clonada ou replicada exige voz própria ou consentimento documentado.
2. **Prévia e A/B por risco com calibração de custo.** Teste primeiro as linhas arriscadas nesta ordem: abertura; primeira ocorrência de cada marcação; leitura não confirmada de nome, número ou sigla; retorno depois de trecho baixo; fechamento. Rascunhos iniciais de ritmo e pronúncia podem usar modelo econômico da mesma família (ex.: `Flash v2.5` no ElevenLabs) quando compatível, mas aprove sempre a amostra crítica no modelo e na voz finais. Custo e o que não foi testado são declarados antes.
3. **Mesma base nas variantes.** Altere uma variável por comparação. Mantenha a voz, o modelo e, quando possível, a semente. Alterne a ordem de reprodução, oculte a identificação e aceite empate. Primeiro confira se quem ouviu recorda os dados e as condições. Só compare naturalidade entre versões fiéis. Modelo e voz ficam registrados por trecho; troca silenciosa de modelo no meio reprova.
4. **Geração e transcrição.** Gere e transcreva de volta contra o inventário: palavra comida ou trocada, tag lida em voz alta, número ouvido errado, idioma ou sotaque errados bloqueiam a entrega. Transcrição não julga emoção, ênfase nem naturalidade: ouvido humano decide.
5. **Correção mínima no trecho.** Falhou um trecho, regenere só ele, com contexto anterior e seguinte quando o motor aceita. Texto mudou, aprovação nova no trecho; não regere o aprovado.

## Diagnóstico de áudio ruim

Do mais provável e barato ao mais caro:

1. respelling e artefato no texto (grafia estranha lida ao pé da letra);
2. marcação incompatível com o modelo, excessiva ou em linha de clareza;
3. ajuste de voz (estabilidade, estilo ou velocidade fora da calibração);
4. roteiro (frase de página, dono perdido, fôlego estourado — volta às peças do núcleo);
5. quebra de trecho (fatia no meio da ideia ou referente perdido entre trechos).

Não pule para o roteiro sem caçar respelling e marcação. E não corrija no adaptador o que é do núcleo: tag sobre texto de página soa lido, só que encenado.

## Exemplos no ponto de decisão

| achado | decisão |
|---|---|
| transcrição mostra "[long pause]" lido em voz alta | marcação incompatível: tira a tag, pausa volta para pontuação, regenera o trecho |
| número ouvido diferente do inventário | bloqueia; confere forma por extenso no núcleo e linha de clareza limpa |
| prévia boa no modelo econômico, mas áudio final mudou timbre | aprovar a amostra crítica no modelo e voz finais; não misturar modelos no mesmo áudio |
| voz exagerou na tag de reação | tag sai ou espaça, ajuste recalibra, novo A/B só na linha |

Par contrário: gerar a rodada completa para "ver como fica" gasta crédito e entrega erro em lote. Aprovar texto parecido com o gerado não é aprovação do exato. Transcrição perfeita não prova leitura humana: palavra certa com emoção errada só o ouvido pega.

## Conferência

- [ ] texto exato aprovado antes de custo; consentimento confirmado para voz clonada
- [ ] prévia/A/B nas linhas arriscadas; custo, modelo e não-testado declarados
- [ ] voz, modelo e semente quando disponível registrados por trecho. Dados e condições corretos antes de avaliar preferência
- [ ] transcrição conferida contra o inventário; ouvido decidiu o resto
- [ ] correção só no trecho que falhou, com contexto
- [ ] diagnóstico na ordem: respelling, marcação, ajuste, roteiro, quebra
