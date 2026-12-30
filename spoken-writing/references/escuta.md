# Escuta: a primeira passagem inteira

Peça por peça acerta o trecho; só a passagem inteira mostra ambiguidade, cansaço e duração real. Escuta é reler em voz alta — ou simular a primeira escuta sem voltar — contra o inventário, e corrigir o mínimo onde o ouvido tropeçou. Sem reabrir etapa: tropeço local, correção local, uma passada.

## Teste de saída

Por frase e pelo todo, quem ouve uma vez, sem ver e sem voltar:

- sabe do que é e de quem é a afirmação antes do detalhe;
- acompanha uma ideia conectada por frase, sem frase aberta ocupando memória;
- reconhece cada referente sem procurar o dono;
- ouve número, negação e condição certos, com espaço para pousar;
- percebe a virada quando ela acontece, e o fecho quando pousa;
- não cansa: ritmo variado, sem metralhadora nem frase que não acaba;
- em texto longo ou denso, depois de trecho pesado há pouso e reancoragem curta do ponto decisivo — segmentar ajuda a integrar, repetir tudo vira eco;
- **teste do distraído**: quem vagou por alguns segundos reentra no início do bloco seguinte sem precisar voltar — bloco que só se entende com o anterior inteiro pede reancoragem curta na abertura, não repetição do bloco.

Pulou o teste se houver: frase com duas ideias sem relação, nome sem papel, atribuição depois da afirmação, virada sem sinal, número colado em número, ou leitura em sequência de frases iguais. Achou, corrige no trecho mínimo e relê só o entorno.

## Verificador determinístico

Código caça o mecânico; ouvido julga o resto. `scripts/verificar_falado.py` lê o texto limpo e devolve achados nomeados com severidade e trecho — erro bloqueia, aviso pede justificativa dita:

- dígito, símbolo, moeda e porcentagem não expandidos;
- sigla crua para conferir leitura;
- parêntese, markdown e artefato visual;
- referência a tela ("abaixo", "clique aqui") quando o contrato é só áudio;
- frase acima do alarme de comprimento, sequência uniforme de frases e bloco longo sem quebra nem reancoragem;
- vírgula em excesso, reticências e exclamação por cota;
- marcação de motor vazada no texto limpo, caixa alta por cota e lista de página.

Não decide naturalidade, ênfase, voz nem pronúncia dependente de contexto. Nota-resumo, se aparecer, resume achados mecânicos: prontidão mecânica não é qualidade da leitura, e verificador verde não prova leitura humana.

## Correção mínima

1. Marque onde o ouvido tropeçou e nomeie o tropeço: dono perdido, fôlego estourado, número não pousou, virada invisível, palavra que a boca embaralhou.
2. Corrija só o trecho e suas dependências, na peça dona do problema — orientação, respiração ou palavra — sem redesenhar o todo.
3. Risco em item travado não se corrige em silêncio: anota-se o conflito fora do texto.
4. Relê o entorno uma vez. Tropeço que volta depois da correção mínima é problema de estrutura: declara-se fora do texto em vez de remendar em loop.

Diagnóstico para aqui: contrato curto, tropeço apontado e nomeado, sem reescrever.

## Duração

Estimativa é faixa, calibrada pela voz que vai ler — narrador, motor e registro mudam o ritmo. Duração fechada se confere lendo no ritmo real ou gerando prévia; estourou, corta palavra livre na peça de respiração, nunca acelera a voz nem corta travado. Prometer segundos exatos sem ouvir a voz reprova.

## Exemplos no ponto de decisão

| achado na escuta | correção mínima | por quê |
|---|---|---|
| "ele disse que ela aprovou" — dono perdido no meio | substantivo repetido só nesse trecho | orientação local, sem reabrir o texto |
| três frases iguais seguidas soando metralhadora | juntar duas ou variar a abertura de uma | ritmo se corrige no entorno |
| número decisivo engolido entre dois outros | frase própria ou pausa antes dele | número precisa pousar |
| verificador acusa dígito em código de voo | fica, com justificativa: forma é o dado | aviso pede justificativa, não obediência cega |

Par contrário: escuta que vira segunda revisão completa desfaz o trabalho das peças e reintroduz frase de página. E corrigir o que o ouvido não tropeçou — "melhorar" por gosto — reprova no gate: sem tropeço nomeável, mantém.

## Delta do gate nesta camada

As cinco perguntas uma vez, sobre o todo: sentido igual ao revisado, referente claro numa escuta, fôlego cabendo, pronúncia sem ambiguidade, ganho ouvido nomeável em cada troca que ficou. Troca sem ganho nomeável volta atrás.

## Conferência

- [ ] primeira passagem inteira feita, sem voltar, contra o inventário
- [ ] verificador rodado ou conferência mecânica feita item a item
- [ ] cada tropeço corrigido no trecho mínimo, uma passada, entorno relido
- [ ] conflito em travado anotado fora do texto, nunca corrigido em silêncio
- [ ] duração como faixa calibrada; nenhum segundo exato prometido sem ouvir
- [ ] texto já falável confirmado igual, sem correção por gosto
