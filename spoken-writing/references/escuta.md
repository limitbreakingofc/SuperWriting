# Escuta: a primeira passagem inteira

Peça por peça acerta o trecho; só a passagem inteira mostra ambiguidade, cansaço e duração real. Escuta é reler em voz alta — ou simular a primeira escuta sem voltar — contra o inventário, e corrigir o mínimo onde o ouvido tropeçou. Uma passada, sem reabrir etapa.

## Teste de saída

Por frase e pelo todo, quem ouve uma vez, sem ver e sem voltar:

- sabe do que é e de quem é a afirmação antes do detalhe;
- acompanha uma ideia conectada por frase, sem frase aberta ocupando memória;
- reconhece cada referente sem procurar o dono;
- ouve número, negação e condição certos, com espaço para pousar;
- percebe a virada quando ela acontece, e o fecho quando pousa;
- não cansa: ritmo variado, sem metralhadora nem frase que não acaba;
- em texto longo ou denso, há pouso e reancoragem curta depois de trecho pesado;
- **teste do distraído**: quem vagou por alguns segundos reentra no início do bloco seguinte sem precisar voltar.
- **teste do molde**: os blocos repetem o mesmo desenho — anuncia, descreve, fecha com benefício — com peso igual para item grande e item menor? E alguma frase continua verdadeira trocando o nome do assunto por outro? Molde e frase portátil reprovam mesmo com cada frase clara: quem ouve percebe apresentador lendo lista, não pessoa que entendeu. Correção é estrutural no trecho: encolher o item menor, cortar o benefício genérico, deixar o item importante respirar mais.

Pulou o teste: frase com duas ideias sem relação, nome sem papel, atribuição depois da afirmação, virada sem sinal, número colado em número ou sequência de frases iguais. Achou, corrige no trecho mínimo e relê só o entorno.

## Verificador determinístico

`scripts/verificar_falado.py` confere o que código decide — erro bloqueia, aviso pede justificativa dita:

- **Texto limpo** (`--sem-tela --inventario inv.json`): marcação de motor vazada (SSML, `<tags>`, `[tags]`, IPA), artefato visual (markdown, link, e-mail, código, colchete), parêntese, referência a tela, moeda/porcentagem/hora/data/ordinal não expandidos, dígito, caixa alta em sequência, sigla crua, símbolo, frase longa, ritmo uniforme, bloco longo, cotas de vírgula/reticências/exclamação e schema/literais do inventário de 7 campos.
- **Versão marcada** (`--motor MOTOR --limpo limpo.txt --inventario inv.json`): estrutura XML de trechos SSML e compatibilidade básica de sintaxe por motor (3 rotas Google, ElevenLabs `v4`/`v3`/`v2`, Muse), orçamento de tags, linha de clareza limpa, limite de bytes e divergência de palavra contra o texto limpo.

Antes de consultar a fonte, responda a partir da fala: quem afirmou, o que aconteceu, quanto e sob qual condição? Compare as respostas com o inventário, inclusive sinal, unidade e grau de certeza. O verificador não confirma números por extenso. Sem áudio, declare apenas revisão textual se houver pedido de avaliação. Uma simulação não comprova o resultado do motor.

## Correção mínima

1. Marque onde o ouvido tropeçou e nomeie o problema (dono perdido, fôlego estourado, número não pousou, virada invisível, tropeço de boca).
2. Corrija só o trecho e dependências, na peça dona — orientação, respiração ou palavra — sem redesenhar o todo.
3. Risco em item travado não se corrige em silêncio: anota-se fora do texto.
4. Relê o entorno uma vez. Se o tropeço voltar, é problema estrutural: declare fora do texto em vez de remendar em loop.

Diagnóstico para aqui: contrato curto, tropeço apontado e nomeado, sem reescrever.

## Duração

Estimativa é faixa calibrada pela voz que vai ler. Duração fechada confere-se lendo no ritmo real ou gerando prévia; estourou, corta palavra livre em respiração, nunca acelera a voz nem corta travado. Prometer segundos exatos sem ouvir a voz reprova.

## Exemplos no ponto de decisão

| antes (achado na escuta) | depois (correção mínima) | por quê |
|---|---|---|
| "O diretor falou com o gerente e ele aprovou o orçamento." (fonte confirma o diretor) | "O diretor falou com o gerente e o diretor aprovou o orçamento." | dono perdido no meio: substantivo repetido só nesse trecho |
| "Ela abriu a porta. Ela acendeu a luz. Ela pegou a chave." | "Ela abriu a porta e acendeu a luz. Depois, pegou a chave." | metralhadora curta juntada no entorno (se a ordem for temporal confirmada) |
| "O lote tinha 42 caixas, 3 foram devolvidas e o prejuízo foi R$ 1.800,00 no mês." | "O lote tinha quarenta e duas caixas e três foram devolvidas. O prejuízo no mês foi de mil e oitocentos reais." | número decisivo ganha frase própria para pousar |
| "O voo LA 3412 sai às nove da noite." | `LA 3412` fica em dígito, com justificativa | aviso pede justificativa, não obediência cega: código de voo é a forma do dado |

Par contrário: escuta que vira segunda revisão completa desfaz o trabalho das peças e reintroduz frase de página. "Melhorar" onde o ouvido não tropeçou reprova no gate.

## Delta do gate nesta camada

Cinco perguntas sobre o todo: sentido igual ao revisado, referente claro numa escuta, fôlego cabendo, pronúncia sem ambiguidade, ganho ouvido nomeável em cada troca. Troca sem ganho volta atrás.

## Conferência

- [ ] primeira passagem inteira feita, sem voltar, contra o inventário
- [ ] verificador rodado (texto limpo e, com motor, linter + diff) ou conferência mecânica item a item
- [ ] cada tropeço corrigido no trecho mínimo, uma passada, entorno relido
- [ ] conflito em travado anotado fora do texto
- [ ] duração como faixa calibrada; nenhum segundo exato prometido sem ouvir
- [ ] texto já falável confirmado igual, sem correção por gosto
