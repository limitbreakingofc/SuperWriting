# Prova: só quando vai gerar áudio

Marcação aceita pelo motor ainda pode soar diferente do esperado. Prova confere o áudio gerado contra o inventário antes da rodada completa. Sem geração, esta peça não entra: o texto limpo conferido na escuta já é a entrega.

## Ordem

1. **Aprovação do texto exato e consentimento.** Aprove o texto exato do motor antes de gastar crédito/cota; qualquer edição pede nova aprovação e prévia não aprova o todo. Voz clonada exige voz própria ou consentimento documentado.
2. **Prévia e A/B por risco.** Teste primeiro linhas arriscadas: abertura, primeira ocorrência de cada marcação, leitura não confirmada de nome/número/sigla, retorno após trecho baixo e fechamento. Prévias econômicas (ex.: `Flash v2.5`) servem para rascunho de ritmo, mas aprove sempre o trecho crítico no modelo e voz finais. Declare custo e o que não foi testado antes.
3. **Mesma base nas variantes.** Mude uma variável por teste mantendo voz, modelo e semente; alterne ordem, oculte identificação e aceite empate. Confira primeiro fidelidade (dados e condições); só compare naturalidade entre versões fiéis. Registre modelo e voz por trecho; troca silenciosa no meio reprova.
4. **Geração e transcrição.** Transcreva de volta contra o inventário: palavra comida/trocada, tag lida em voz alta, número errado ou sotaque errado bloqueiam. Transcrição não mede emoção nem naturalidade — o ouvido humano decide.
5. **Reparo mínimo.** Falhou um trecho: regenere só ele (com contexto vizinho quando o motor aceita). Mudou texto, nova aprovação; não regere o aprovado.

## Diagnóstico de áudio ruim (do mais provável ao mais caro)

1. respelling ou artefato no texto;
2. marcação incompatível, excessiva ou em linha de clareza;
3. calibração de voz (estabilidade, estilo, velocidade);
4. roteiro de página (dono perdido, fôlego estourado -> volta ao núcleo);
5. quebra de trecho no meio da ideia ou sem referente.

Não pule direto para o roteiro antes de checar respelling e marcação, nem tente corrigir texto de página com tag.

## Exemplos

| achado | decisão |
|---|---|
| transcrição mostra "[long pause]" falado | tag incompatível: remova, volte a pausa para pontuação e regenere o trecho |
| número ouvido diferente do inventário | bloqueia; revise extenso no núcleo e linha de clareza |
| prévia econômica boa, final mudou timbre | aprove a amostra crítica no modelo e voz finais, sem misturar modelos |
| voz exagerou na tag de reação | tire/espace a tag, recalibre e faça novo A/B só na linha |

Par contrário: gerar tudo "para ver como fica" desperdiça crédito e multiplica erro; aprovar texto parecido não aprova o exato; transcrição limpa não garante entonação natural.

## Conferência

Confira: texto exato e consentimento aprovados; prévia/A-B com custo e modelo declarados; registro de voz/modelo/semente por trecho; fidelidade antes de preferência; transcrição contra inventário + escuta humana; reparo só no trecho falho na ordem do diagnóstico.
