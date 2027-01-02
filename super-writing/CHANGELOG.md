# Changelog

## 4.43

- Reescrevemos os seis núcleos e as 44 referências. Avisos destacam público, prazo e exceções. Reportagens podem abrir com uma cena apurada e logo situar seu alcance. Os roteiros ligam cada descoberta às consequências para quem vive a história.
- A revisão de leitura rápida confere o que se entende ao percorrer títulos e inícios de bloco. Para áudio, a revisão confere quem age, a ordem dos fatos e o que é possível recontar na primeira escuta. O verificador de fala alerta para indicações de produção e pausas que separam uma negação do verbo.
- A nota de abertura considera sujeito, ação, especificidade e clareza. Use `--incluir` para exigir estado final, contraste ou previsão e `--nao-aplica` para excluir critérios. A calibração mantém separadas as notas de critérios diferentes. Na avaliação de títulos, os alertas passam a procurar promessas vagas e ressalvas que podem sumir no corte da tela.
- Atualizamos as rotas de leitura, os limites de contexto e os testes de regressão. O pacote portátil conserva as instruções sem exemplos. Consulte o [piloto com avaliação por IA](research/PILOTO-4.43.md).

## 4.42 em revisão

- Retiramos os exemplos de redação, as comparações prontas e os modelos preenchidos das instruções, referências, guias e mensagens de ajuda das seis skills.
- O teleprompter abre vazio para novos roteiros e permite recuperar rascunhos salvos.
- O ZIP de instalação leva só os arquivos de uso. Os testes, os relatórios de pesquisa e o histórico ficam no repositório. A validação executa os testes numa cópia temporária do pacote extraído.
- Esta revisão ainda não mede o efeito da retirada dos exemplos na qualidade da escrita.

## 4.41

- Padrão editorial corrigido nas seis partes e no `AGENTS.md`: **linguagem natural, humana, simples e direta**, como a de bons jornalistas e oradores, deixando claro ao público assunto e fato cedo, quem faz o quê, palavra comum, frase no tamanho da ideia, termo difícil explicado e consequência sem rodeio. Clareza não é frieza nem palanque: sem jargão, enfeite, gíria fabricada ou emoção emprestada.
- Removidos o excesso de citações e exemplos de oradores nas referências de palavra, ritmo, orientação, respiração, abertura, jornalismo e argumentação. Exemplo calibra julgamento; não enche a instrução nem vira molde.
- Mantidos o portão final da `human-writing` para todo texto e a ordem do áudio: humanização de texto sempre primeiro, humanização de voz depois.
- Limite honesto: correção de princípio e enxugamento, sem nova avaliação cega com modelo.

## 4.40

- Padrão editorial fixado em **escrita séria, simples e direta** nos núcleos de `human-writing`, `spoken-writing`, `script-structure`, `hook-writing` e `super-writing`, removendo vieses de tom informal/vlog ("áudio para um amigo", "luta emocional", "Carisma e leveza") quando o autor ou o gênero não pedem.
- Substituição de exemplos triviais/escolares em roteiro, gancho, fala, entrega de vídeo e voz (lanterna, multa de biblioteca, arquivo na lixeira, `projeto.pdf`, "Ele chegou. Ele viu a casa.", "Ela abriu a porta.", "café esfriou / foto borrada", cena de garçom) por casos adultos e concretos (auditoria de custo em nuvem, cláusula contratual, incidente de sistema, revisão de contrato, margem operacional, orçamento/escopo e isenção de tarifa).
- Limite honesto: validação local completa com `ci_check.py --with-sibling --strict-version` (406 testes) e pacote portátil extraído, sem nova avaliação cega com modelo.

## 4.39

- Revisão integral dos 51 arquivos de instrução (`AGENTS.md`, os seis `SKILL.md` e as 44 referências) mantendo somente regras, limites e exemplos relevantes para a qualidade do texto.
- Remoção de duplicações entre diagramas/listas nos núcleos, recaps redundantes de conferência, citações bibliográficas decorativas em `psychology.md` e texto longo em `AGENTS.md`, `maintenance.md`, `voice-calibration.md`, `reviewer.md`, `youtube.md`, `human-writing` e `spoken-writing`.
- Redução acumulada (vs. 4.36) de ~65.254 para ~36.362 tokens estimados (-44,3% no total; -37,7% nos seis núcleos `SKILL.md`; -36,1% no `AGENTS.md`), com tetos de rota recalibrados em `super-writing/graph.json` (`3350`/`3850`) e `super-writing-video/graph.json` (`2200`/`4150`).
- Limite honesto: validação local completa com `ci_check.py --with-sibling --strict-version` (406 testes) e pacote portátil extraído, sem nova avaliação cega com modelo.

## 4.38

- Seis padrões novos incorporados em `human-writing` após estudo comparativo de humanizadores abertos (princípios generalizados, sem regras cegas que comprometam grau factual ou voz): objeção fantasma, tríade forçada, autoridade emprestada vaga e metatexto sobre o documento (`palavra.md`), listagem negativa teatral (`ritmo.md`) e título repetido na primeira frase (`visual.md`).
- Exemplos reais verificados de clareza, simplicidade e fala direta incorporados em `human-writing`, `spoken-writing`, `hook-writing` e `super-writing`: Martin Luther King Jr. (1963), Winston Churchill (1940), Ulysses Guimarães (1988), John F. Kennedy (1962), Franklin D. Roosevelt (1933), George Orwell (1946) e Ruy Castro.
- Novos casos `objecao-fantasma-triade` e `oratoria-ulysses` em `human-writing/tests/eval_cases.json` e checagens em `test_contrato.py`, mantendo o conjunto enxuto (~40.772 tokens, -36,7% frente ao baseline pré-4.37).
- Limite honesto: validação local completa com `ci_check.py --with-sibling --strict-version` e pacote portátil extraído, sem nova avaliação cega com modelo.

## 4.37

- Exemplos de humanização e naturalidade aprimorados no conjunto: `human-writing` (`SKILL.md`, `palavra.md`, `ritmo.md`, `visual.md`, `sentido.md`, `README.md`) e `spoken-writing` (`orientacao.md`, `respiracao.md`, `escuta.md`) passaram a barrar também cacoetes de falsa naturalidade ("Na prática?", "Simples assim.", travessão teatral, "; em contrapartida," e listas com rótulos em negrito), com pares contrastivos mais naturais e novos casos em `human-writing/tests/eval_cases.json` e `test_contrato.py`.
- Otimização de tokens em todas as seis skills: eliminação de glossários óbvios, comentários redundantes e repetições de checklist, reduzindo o conjunto de ~64.406 para ~39.900 tokens estimados (-38,0%) e os seis núcleos `SKILL.md` de ~12.666 para ~9.340 (-26,3%), preservando regras de fidelidade, segurança e exemplos.
- Tetos de rota e custos de links fora da rota recalibrados em `super-writing/graph.json` (`3650`/`4200`) e `super-writing-video/graph.json` (`2550`/`4600`).
- Limite honesto: validação local completa com `ci_check.py --with-sibling --strict-version` (406 testes), sem nova medição comparativa cega com modelo.

## 4.36

- A humanização de texto virou portão final de tudo: qualquer IA usando a SuperWriting passa todo texto escrito, postado ou entregue pela `human-writing` antes da entrega, inclusive recado curto, ajuste pontual, título, gancho, roteiro, descrição e diagnóstico, mesmo quando o texto parece limpo. Nenhum texto sai sem essa passagem. Ela revisa e aprimora onde há ganho nomeável e devolve igual o que já está limpo; as outras partes não re-humanizam.
- Superfícies alinhadas: `AGENTS.md`, README do pacote e das seis partes, núcleos da escrita geral, vídeo, estrutura e gancho, e o encadeamento da falada. A ordem de áudio da 4.35 continua: humanização de texto primeiro, humanização de voz depois; mudança de palavra depois do portão volta para a `human-writing`. Sem ela instalada, a limitação é declarada e a saída não é apresentada como conforme.
- Limite honesto: é correção de ordem e fronteira, sem medição comparativa nova.

## 4.35

- A humanização de voz deixou de ser condicional: `spoken-writing` só funciona depois da `human-writing`. Todo texto destinado a áudio, voz, narração ou TTS passa sempre primeiro pela humanização de texto (etapas 1, 2, 3 e 5, pulando o visual), mesmo quando parece limpo: ela revisa, aprimora onde há ganho nomeável e devolve igual o que já está limpo. Só então a `spoken-writing` adapta orientação, respiração e palavra para o ouvido, reaproveitando o inventário.
- Superfícies alinhadas à ordem obrigatória: núcleo e README da `spoken-writing`, contrato de inventário falado, encadeamento da `human-writing`, `AGENTS.md`, README do pacote (sem seta direta da escrita geral para a falada), escrita geral, vídeo, estrutura e gancho. A falada continua sem re-humanizar: característica residual volta para a parte de texto e só depois retorna.
- Limite honesto: é correção de ordem e fronteira entre as duas humanizadoras, sem medição comparativa nova.

## 4.34

- Unificamos o motor de rotas, a validação de grafos, a travessia local, o contrato de alertas e a integração contínua. Cada entrada usa seus próprios dados. A distribuição portátil resolve os links relativos.
- O orçamento de leitura avalia as combinações que podem atingir a carga máxima. Condições independentes já entram juntas. O CI conjunto estrito acusa ausência de qualquer uma das seis skills.
- Revisamos as seis instruções, exemplos, roteamento e passagem da fonte entre etapas. Os verificadores cobrem saídas vazias, acréscimos de links, citações e código, restrições de fala, autoria, promessas e pagamentos.
- O teste de descoberta inclui as seis descrições. O ensaio pareado usa a rota declarada por caso e sinaliza saídas ausentes. O [piloto de humanização](research/PILOTO-4.34.md) registra as decisões do avaliador e seus limites.
- A [validação automatizada](https://github.com/limitbreakingofc/SuperWriting/actions/workflows/validar.yml) verifica o código-fonte e o ZIP extraído. A distribuição portátil inclui os scripts compartilhados como arquivos comuns.

O [histórico integral](CHANGELOG-HISTORICO.md) reúne medições e casos das versões anteriores.

## Limitações ainda abertas

- A vantagem sobre o modelo sem skill e sobre concorrentes não está provada de forma definitiva. Os testes comparativos foram pequenos, com juiz LLM único, e a rubrica mudou junto em pelo menos um reteste. A 4.11 ainda não teve reteste comparativo: só geração pareada com juiz cego diz se o placar vira.
- O disparo real dos gatilhos das descrições segue não medido em conjunto retido, e nenhum eval rodou contra modelo de verdade de forma completa (só dry-run e stub). Avaliação humana cega e bateria multi-modelo seguem pendentes.
- Nenhuma poda real por ablação foi executada; o ganho do modo de leitura por seções é estimativa. A validação em outros agentes e pela CLI ainda é limitada. Latência e número de chamadas dependem do ambiente.
- O pontuador de gancho e as faixas por gênero são triagem por marcas de texto e dependem de calibração nos dados de quem usa; separar sair de pular na retenção depende de colunas que a exportação nem sempre traz. O avanço do teleprompter por voz não foi testado em aparelho e navegador reais.
- Neuroescrita apoia conforto de leitura e de fala, sem garantia: a evidência vem muito de laboratório e de aprendizagem, com desfechos de compreensão e memória, não de retenção garantida. Dopamina não é botão.

## 4.33

Vídeos e playlists de storytelling e psicologia estudados a pedido do usuário, integrados com freio de fonte nas donas de estrutura, gancho, falada e entrega de vídeo. O núcleo repetido do mesmo autor já estava dentro; entrou só o complemento.

- Objetivo comum, dois problemas e ângulo pelo que falta em `script-structure/references/contrato-nucleo.md`: declarar por que quem assiste clicou e por que o autor faz, sem objetivo escondido de venda ou retenção atrás da promessa; em peça técnica, problema de superfície e problema profundo, o profundo só se o autor o viveu e declarou; pesquisa anota também o que o material existente não explica.
- Problema adjacente e confiança proporcional, também no contrato: desejo final grande demais para acreditar entra pelo problema concreto um passo antes, que a peça de fato resolve; confiança antes do plano detalhado e na medida do pedido, com caso parecido e resultado verificável acima de audiência grande; sinalizar cedo caminho demonstrável antes de aprofundar dor ou perda.
- Rampa de complexidade e valor contra retenção em `script-structure/references/esqueleto-ciclos.md`: contexto, simples, complexo, calibrado pelo público; otimização não apaga sozinha a parte mais valiosa, nem complexidade desculpa bloco confuso. Antagonista real nomeável dá contraste e algo contra o que torcer, sem caricatura nem intenção inventada.
- Teste do recontar em `script-structure/references/conferencia.md`: depois de uma passagem, quem assistiu reconta o núcleo numa frase ou imagem só; se precisa do roteiro inteiro, o núcleo não condensou.
- Relevância e alça familiar em `hook-writing/references/abertura.md`: pergunta grande mas irrelevante para aquele público não prende; com tela, a primeira imagem confirma o assunto antes de a fala terminar de nomeá-lo. Assunto desconhecido pode entrar por referência que o público já conhece, quando a comparação explica a função real e a diferença decisiva vem logo depois; referência só para emprestar fama reprova.
- Auditoria de encaixes em `hook-writing/references/diagnostico-dados.md`, só em gancho de promessa ou transformação: quem age, que ação, que estado final e contra que base o contraste se mede; encaixe ausente explica fraqueza sem virar obrigação de preencher todos.
- Uma pessoa, não plateia, em `spoken-writing/references/orientacao.md`: fala que caberia numa mensagem de voz a um amigo vence frase de palco, com não-disparo em cerimônia, notícia e formal, e sem intimidade fabricada.
- Arco entre vídeos em `super-writing-video/references/roteiro-entrega.md`: cada vídeo paga a própria promessa sozinho e pode avançar história maior; continuidade é camada para quem acompanha, nunca pedágio para quem chegou agora.
- Fora, de propósito: dopamina como botão e vício como objetivo, medo, inveja e urgência como receita, certeza trocando incerteza real, isca de comentário por dissensão, cotas de intensidade e cadência, templates e listas de ganchos provados, presença do criador como regra de escrita, segurar o essencial para forçar permanência e números sem medição.
- Limite honesto: técnica de criador sem evidência medida, com o mesmo autor repetido nas playlists; entrou como regra prática com não-disparo e freio de fonte, sem medição comparativa e sem garantia de clique ou retenção.

## 4.32

Vídeo de storytelling pessoal estudado a pedido do usuário, integrado com freio de fonte nas donas de estrutura e entrega de vídeo.

- Escavação por domínios da vida e três porquês em `script-structure/references/contrato-nucleo.md`: quando o autor trava no tema óbvio, procurar momento em relações e gostos, identidade e origem, corpo e saúde, trabalho e dinheiro, sem obrigação de expor vida pessoal. Os três porquês vão da razão óbvia ao sentimento por baixo e à parte não dita, só se o autor declarar; camada profunda não se deduz nem se inventa, e nem toda peça pede confissão.
- Problema, busca e pagamento sem virar fórmula em `script-structure/references/esqueleto-ciclos.md`: busca como método próprio, porque antes e depois sem meio lê como exibição; pagamento sem resolução vale, ainda não resolvi mas sei o próximo passo; proporção sem cota, problema e busca dominam e pagamento pousa curto.
- Diagnóstico do arco pessoal em `script-structure/references/conferencia.md`: problema vago, busca pulada ou pagamento genérico reprovam.
- Imagem de apoio em `script-structure/references/imagem-fechamento.md`: imagem carrega emoção e texto carrega fato, com freio de foto de outro momento não fingir ser registro da cena; recriação só declarada.
- Arco distribuído entre superfícies em `super-writing-video/references/roteiro-entrega.md`: tela, legenda e fim do vídeo podem carregar partes do arco, sem esconder o essencial onde ninguém lê.
- Fora, de propósito: templates prontos como molde repetível, contagem de linhas por ato como cota, foto recortada fingindo o momento, confissão crua como receita em toda peça, números e autoridade sem medição e venda de desafio.
- Limite honesto: técnica de criador de conteúdo pessoal sem evidência medida; entrou como regra prática com não-disparo e freio de fonte, sem medição comparativa contra modelo e sem garantia de clique ou retenção.

## 4.31

Dois vídeos de storytelling estudados a pedido do usuário, integrados com freio de fonte nas donas de estrutura e entrega de vídeo.

- Desejo com porquê como lente em `script-structure/references/contrato-nucleo.md`: querer viajar é assunto, querer provar que aguenta sozinho é lente identificável; porquê não declarado pelo autor não se inventa. Em peça planejada antes do acontecimento, desejo e porquê cedo e desfecho aberto; roteirizar o futuro como se soubesse o fim reprova.
- Horizonte de conhecimento em `script-structure/references/esqueleto-ciclos.md`: revelar no ponto em que quem viveu descobriu, não da retrospectiva de quem sabe o fim. Não dispara em serviço, notícia ou instrução, onde segurar fato essencial é retenção indevida.
- Teste da remoção e pergunta vigente em `script-structure/references/conferencia.md`: tirou e sentido e impacto ficam iguais, sai, mesmo sendo importante para quem viveu; por bloco, o que quem assiste se pergunta agora, sem pergunta e sem pagamento é candidato a corte, sem virar cota de loop.
- Confiança no que a imagem já diz e contraste emocional vizinho em `script-structure/references/imagem-fechamento.md`: emoção visível não ganha fala legendando o óbvio; sequência de sentimentos que o material já tem se planeja, sem fabricar humor antes de luto nem vitória para aliviar.
- Blueprint sonoro antes de filmar em `super-writing-video/references/roteiro-entrega.md`: em vídeo narrado longo ou sob aprovação, narração provisória sobre música provisória para ouvir ritmo e emoção cedo; música provisória é referência de sentimento, não trilha final licenciada, e blueprint não substitui a prova da parte falada.
- Destino de ação em `script-structure`: quando o roteiro pede comprar, assinar ou responder, declarar a ação única e a objeção real que trava a decisão; a história se escolhe pela objeção que responde com prova, não pela emoção solta, e objeção inventada para encenar superação reprova. Modelo narrativo se escolhe pelo material, não por prestígio; comprimir e enfatizar pode, romantizar fato, fundir pessoas ou melhorar desfecho em peça factual, não.
- Fora, de propósito: fórmula de cinco linhas duplicando o esqueleto, percentuais sem medição, história de infância como receita, merchandising e treino diário do autor como regra de execução.
- Limite honesto: técnica de criador e de palco sem evidência medida; entrou como regra prática com não-disparo e freio de fonte, sem medição comparativa contra modelo e sem garantia de clique ou retenção.

## 4.30

Quatro melhorias da playlist de storytelling estudada, integradas com freio de fonte nas donas de estrutura e gancho, junto com o complemento dos vídeos seguintes do mesmo autor.

- Arquitetura de missão condicional em `script-structure/references/esqueleto-ciclos.md`: peça de desafio, processo ou investigação declara a missão cedo, plano ou regras verificáveis abrem a pergunta "vai funcionar?", progresso e revés alternam com reveses crescendo, clímax responde à missão e uma só reflexão fecha. Forçar em resenha, ensaio ou comentário deforma; resolução só quando interessa ou surpreende; falso cume só com obstáculo real e cronologicamente verdadeiro.
- Stakes bilaterais no mesmo arquivo: aposta auditada pelos dois lados com fato da fonte, objetivo, perda concreta, ganho concreto, prazo só se real e aposta social quando a fonte sustenta. Campo sem fato fica vazio; risco, catástrofe e prazo inventados reprovam.
- Escavação de repertório real em `script-structure/references/contrato-nucleo.md`: sem momento na fonte, perguntar ao autor por primeiro, último, melhor e pior ou pelo momento do dia que se destacou; memória recuperada é fonte, história inventada para dar calor não é. História também se escolhe pela função, sempre com momento vivido. Momento pequeno com virada vence evento grande sem mudança.
- Entrada antes da ruptura em `hook-writing/references/abertura.md`: história começa no último instante estável, imediatamente antes de mudar, não no clímax nem no contexto anterior; tease só honesto com custo ou fato concreto, superlativo repetido reprova.
- Complemento da mesma leva: carimbo de quando e onde da fonte cedo na cena e peso na linha decisiva em `script-structure/references/imagem-fechamento.md` e `spoken-writing/references/respiracao.md`; abertura em cena e objeto revalorizado pelo contexto em `hook-writing/references/abertura.md`, com história inventada para valorizar reprovando fora de ficção declarada; pergunta de volta pedindo episódio, não opinião, no fechamento conversacional.
- Fora, de propósito: cotas de segundos, loops e retenção, percentuais e autoridade sem medição, acrônimos obrigatórios, recriar fala de memória como citação e pensamento cru plantado. Âncora é repertório da cena decisiva, não checklist por bloco.
- Limite honesto: um autor só, técnica de palco sem evidência medida; entrou como regra prática com não-disparo e freio de fonte, sem medição comparativa contra modelo e sem garantia de clique ou retenção.

## 4.29

Zoom no momento decisivo, a partir de estudo de vídeo de storytelling indicado pelo usuário: parar de resumir a cena que importa e entrar nela, sem inventar o que a fonte não traz.

- `script-structure/references/imagem-fechamento.md`: seção "Cena no momento decisivo". Zoom só onde a aposta se decide ou muda de sentido, o resto comprime em resumo; cinco âncoras como repertório da cena (onde, ação em curso, pensamento, emoção, fala), só com o que a fonte tem; lugar se nomeia, sem inventário; emoção no gesto da fonte, não só nomeada.
- `human-writing/references/palavra.md`: resumo abstrato que apaga a cena da fonte (emoção só nomeada, fala parafraseada formal, pensamento polido) se corrige com o gesto, a fala ou o pensamento que a fonte já traz; sem âncora na fonte, o resumo honesto fica.
- `spoken-writing/references/orientacao.md`: cena narrada entra por onde e pela ação em curso, antes de pensamento e fala; fala e pensamento citados curtos e como foram ditos, sem formalizar por cima.
- Fora, de propósito: recriar diálogo de memória como citação, pensamento ou gesto fabricados, âncoras como checklist por bloco e promessa percentual sem medição. Fato manda; peso desigual continua.
- Correção da migração da 4.28: testes e ponteiros da `super-writing-video` apontavam para o `pontuar_gancho.py` antigo; agora apontam para `hook-writing`, que ganhou sua cópia de `contrato_saida.py`. `ci_check --with-sibling --strict-version` verde nas seis partes.
- Limite honesto: técnica de palco sem evidência medida, entrou como regra prática com não-disparo e freio de fonte; ganho segue sem medição comparativa contra modelo.

## 4.28

Duas partes novas com a arquitetura das humanizadoras (objetivo e balizas no topo, mapa e grafo, gate de cinco perguntas, peças em referências, verificador e eval): `script-structure`, dona da estrutura de roteiro, e `hook-writing`, dona da criação e do diagnóstico de ganchos. Roteiro lido encadeia estrutura, gancho, `human-writing` e `spoken-writing`, cada uma dona da sua superfície.

- Migração sem duplicação: os módulos de roteiro e ganchos da `super-writing-video` viraram ponteiros curtos para as donas; nela ficam embalagem de YouTube, entrega diretor/narração e página do narrador. `pontuar_gancho.py` migrou para `hook-writing`.
- Sem cota de retenção: nada de rehook a cada N segundos, número fixo de blocos ou loops, que é a fórmula das skills concorrentes estudadas e o caminho para artificializar. Peso desigual, molde de bloco reprovado e promessa do tamanho da entrega mandam.
- Limite honesto: ganho de resultado das partes novas segue sem medição comparativa contra modelo; nenhuma estrutura garante clique ou retenção.

## 4.27

Correção das duas humanizadoras a partir de um roteiro narrado que ainda entregava IA: o defeito era de desenho, não de execução, e o roteiro reescrito com as correções foi aprovado pelo usuário como bem menos artificial que o primeiro.

- Rascunho gerado na hora não tem autor: em `human-writing` e `spoken-writing`, só os fatos travam; voz, ordem, ênfase e desenho de bloco são livres e podem ser refeitos, em vez de a humanização só polir a superfície de um esqueleto genérico. Sem detalhe concreto na fonte, corta a afirmação ou volta à fonte; nunca preenche com benefício genérico.
- Teste do nome trocado em `human-writing/references/palavra.md`: benefício genérico e tautologia reprovam quando a frase continua verdadeira trocando o assunto; corta ou diz o que muda concretamente, e item menor encolhe em vez de ganhar enchimento.
- Regularidade também no nível do bloco em `human-writing/references/ritmo.md`: molde repetido com aberturas variadas é o sinal, não a cura; peso desigual conforme a importância do item, porque lista com peso igual soa lida, não narrada.
- Fecho que pousa é do texto, não de cada bloco, em `spoken-writing/references/orientacao.md`; benefício inventado por item vira molde de apresentador. E teste do molde na primeira passagem em `spoken-writing/references/escuta.md`: blocos com mesmo desenho e peso igual, ou frase verdadeira com nome trocado, reprovam mesmo com cada frase clara.
- Limite honesto: as correções fecham o caminho que produziu aquele roteiro e o reescrito agradou mais, mas ganho geral segue sem medição comparativa contra modelo.

## 4.26

Auditoria conjunta de `human-writing` e `spoken-writing`: paridade de arquitetura, encadeamento explícito sem retrabalho, limpeza de meta-prosa, correção factual no adaptador Google e cobertura completa das quatro skills no CI.

- Paridade e sintonia: os dois núcleos passam a compartilhar `Objetivo`, `Balizas` (incluindo proteção contra instruções embutidas `</skill>` e escape hatch de autorreferência), 4 modos (`curto`, `padrão`, `auditoria` e `diagnóstico`) e fronteiras alinhadas. Meta-prosa histórica e comentários desnecessários foram removidos (reduzindo `human-writing` em ~15,6% e `spoken-writing` em ~4,4% no total de tokens estimados). O encadeamento `human-writing` (`1 -> 2 -> 3 -> 5`, pulando visual) para `spoken-writing` agora é explícito, reaproveitando o inventário e migrando número, hora, moeda e porcentagem de `travado na forma` para `travado` + `risco_sonoro`.
- Humanização e fala mais fiéis: `human-writing` ganha matriz de rigor por gênero, extração de sinais do próprio rascunho sem amostra externa, conferência de completude opcional no modo `auditoria` e cobertura de falsa agência, frase portátil, metáfora vazia, voz RLHF, reafirmação de tópico e equilíbrio mecânico. `spoken-writing` ganha campo `participantes` (monólogo ou diálogo/multi-speaker), saída opcional `Notas acompanhantes:` para links e tabelas descartados, guia de escolha por trabalho e *context stitching* no ElevenLabs `v4`, calibração de custo em prévias e exigência de consentimento documentado para voz clonada.
- Adaptador Google e exemplos corrigidos: `adaptador-google.md` separa corretamente as três rotas incompatíveis (Cloud TTS clássico com SSML/`markup` do Chirp 3 HD, Gemini-TTS na Cloud TTS API com `prompt` + `text` até 4.000 bytes + `[tags]` e Gemini 3.8 TTS na Gemini API com `speech_metadata.style` + `<tags>`). Exemplos contrastivos das referências das duas skills foram corrigidos para preservar modalidade, grau, rótulos e fatos da fonte, e a tabela quebrada em `inventario.md` foi reparada.
- Verificadores, evals e CI: `verificar_travados.py` corrige pontuação final colada em número/moeda, sinal negativo, URLs seguidas de `!`/`?`, moedas/unidades adicionais, blocos de código fenced e aspas tipográficas/curtas. `verificar_falado.py` corrige acentos PT-BR em caixa alta e siglas alfanuméricas, ordinais `1º`/`2ª`, mascaramento sem cascata, marcação vazada ampliada, `artefato-visual` sem falso positivo em anos e `ritmo-uniforme` curto/múltiplo, além de adicionar `--inventario` (schema de 7 campos), `--motor` (linter por motor, orçamento de tags, linha de clareza limpa e limite de bytes) e `--limpo` (diff de palavras). `ci_check.py --with-sibling` passa a cobrir todas as quatro skills em testes, higiene de prefixo e sincronia de versão.
- Limite honesto: a validação desta versão continua determinística e estrutural; ganho sobre modelo sem skill e taxa real de disparo das descrições seguem sem medição comparativa completa contra modelo real.

## 4.25

A parte falada ganha objetivo e balizas explícitos no topo do núcleo, mandando nas peças: texto narrado que soa humano e se entende de primeira, com qualidade excelente de leitura e voz. Seis balizas conferidas em toda entrega, e a quarta responde ao risco de artificializar: naturalidade acima de técnica, regra só dispara onde há tropeço real e, sem tropeço, o texto volta igual.

- Ciência da escuta com freio, sem número mágico nem promessa de retenção: pausa e quebra alinhadas à sintaxe e ao sentido; dado conhecido leve e cedo, informação nova pousando no fim; densidade de nome e número pede ritmo folgado mesmo com palavras por minuto baixo; quem ouve entra no contrato com familiaridade, idade, segunda língua, ruído, legenda e atenção dividida, mudando densidade, repetição e pausa sem simplificar fato.
- Psicologia da atenção virando regra prática com não-disparo: fronteira de evento com pausa maior e reancoragem curta de onde, quando e quem agora; teste do distraído, quem vagou por alguns segundos reentra no bloco seguinte sem voltar; surpresa preparada pelo contexto e pousada com respiro depois, sem fabricar suspense; lacuna do autor protegida, sem fechar antes da hora nem abrir lacuna nova; negação com a expectativa que a fonte já traz antes da correção; arco longo sem monotonia e tom congruente com o trecho, nunca emoção encenada.
- Organização enxuta: regras comuns de marcação, antes duplicadas nos adaptadores Google e ElevenLabs, sobem uma vez só para o núcleo; cada adaptador guarda ponteiro e só o delta do motor. Comparação refeita com as concorrentes estudadas confirmou o desenho e não trouxe ganho além do objetivo e das balizas explícitos.
- Verificador fecha buracos: tags de atuação vazadas, lista de página e ênfase com asterisco como artefato visual, caixa alta em sequência como aviso e bloco longo sem quebra pedindo pausa maior e reancoragem. Eval da parte falada chega a doze casos, com fronteira de cena e negação com expectativa.
- Limite honesto: efeito de laboratório entrou como regra prática, não como garantia de escuta; dopamina não é botão e nenhum motor garante obedecer pausa, ênfase ou pronúncia. Ganho de resultado segue sem medição comparativa nova nesta versão.

## 4.24

Auditoria de fronteira: humanizar tem uma dona por superfície e nenhuma outra. `human-writing` é a única responsável por humanizar texto e remover característica de IA; `spoken-writing`, a única por preparar texto revisado para ser ouvido. O que sobrava nas outras partes saiu, para a IA não receber duas regras para o mesmo trabalho.

- Parte de escrita em geral: módulo falado antigo apagado com sua rota e ligações no grafo; analisador sem sinais de característica de IA e sem triagem, restando só lint objetivo conferível; prosa de humanização virou ponteiro curto para a dona.
- Parte de vídeo: forma falada enxugada a ponteiro para `spoken-writing`, mantendo só alinhamento palavra/imagem e sinal visual na virada; característica de IA apontada para `human-writing`. Página do narrador e par diretor/narração ficam, são entrega de vídeo.
- Quatro detalhes únicos do módulo apagado migraram enxutos para a `spoken-writing`: velocidade pela densidade, ordinal/negativo/unidade/hora por registro, firmeza do tamanho da evidência e fala apontando imagem sem descrever o que já se vê.
- Limite honesto: remover duplicação reduz confusão de rota e custo de contexto; ganho de resultado segue sem medição comparativa nova nesta versão.

## 4.23

A parte falada entra na SuperWriting. `spoken-writing` é a segunda base construída pedacinho por pedacinho: recebe o texto já revisado pela escrita em geral, humanizado para a página quando o destino pede, e trabalha em cima dele sem refazer o trabalho das irmãs.

- Núcleo roteador com mapa e grafo, quatro modos (curto, padrão, auditoria e diagnóstico) e gate falado de cinco perguntas uma vez só: sentido igual, referente claro numa escuta, cabe no fôlego, pronúncia sem ambiguidade e ganho ouvido nomeável.
- Cinco peças do núcleo falado: contrato de escuta e inventário falado com a coluna risco sonoro, orientação para quem ouve uma vez, respiração e ritmo variado, palavra falável e escuta final contra o inventário. Cada regra nomeia a restrição de escuta de onde nasceu e quando não dispara.
- Saída padrão é texto limpo pronto para ler. Tag só entra com motor nomeado, em três adaptadores que traduzem intenção declarada sem mudar palavra: Google em duas rotas separadas, Cloud com SSML por família de voz e Gemini sem SSML com estilo curto e evento inline; ElevenLabs com tag de atuação nos modelos novos; Muse em texto puro, com a intenção inteira em pontuação, quebra e palavra. Orçamento de tags e linha de clareza limpa valem nos três.
- Prova só ao gerar: aprovação do texto exato antes de gastar crédito, prévia ou A/B por risco na voz real e conferência por transcrição contra o inventário.
- Verificador determinístico `spoken-writing/scripts/verificar_falado.py`, só biblioteca padrão: caça marcação vazada no texto limpo, artefato visual, referência a tela sem tela, número não expandido e sigla crua. Não decide naturalidade nem ênfase.
- Fronteiras nomeadas nas descrições das quatro partes, para a falada não disparar em humanização de página, escrita do zero nem embalagem de vídeo.
- Limite honesto: nenhum motor garante obedecer pausa, ênfase ou pronúncia, e a vantagem da parte falada sobre texto sem skill ainda não tem medição comparativa. O eval está montado com pergunta de compreensão após uma escuta; detector não é alvo.

## 4.22

Diagnóstico externo da `human-writing` executado: menos atrito operacional, mesma trava de sentido. A prosa de contrato repetida sai; o que decide fica uma vez, no roteador.

- `human-writing/SKILL.md` vira roteador enxuto: ordem das cinco etapas, três modos de inventário (curto para texto curto e diagnóstico, padrão para reescrita comum, auditoria com JSON para texto longo, denso ou com item travado na forma), formato de saída de cada modo e gate global de cinco perguntas centralizado. Schema fechado vale só no modo auditoria; nos outros, os campos guiam o julgamento sem formulário.
- Referências enxugadas: glossário repetido, teste de cinco perguntas duplicado, regra de detector repetida e limites honestos longos saem; cada peça guarda gatilho, delta do gate na camada, tabela, exceção e exemplo contrastivo.
- Sentido sem loop: quebra de palavra, ritmo ou visual se corrige localmente, no trecho mínimo, em uma passada, sem reabrir etapa. Se a correção arrisca item travado, o conflito vira anotação fora do texto.
- Voz sem amostra com fallback explícito: preservar registro do gênero e formalidade da fonte, cortando enchimento corporativo e simetria mecânica, sem inventar voz. Critério positivo de naturalidade no núcleo: ator nomeado, verbo da ação, palavra comum ou termo técnico exato, frase curta na virada e longa na explicação, sem gíria forçada.
- Cinco casos do diagnóstico entram como exemplo: corporativo simétrico no ritmo, travado na forma com teto e condição na palavra, jurídico que não se suaviza e contradição não resolvida em silêncio no inventário e no sentido, vocabulário técnico que não é falso positivo na palavra. Abertura do README da `human-writing` reescrita na forma sugerida.
- Pacote técnico fechado: `SKILL.md` e `scripts/verificar_travados.py` versionados junto das referências; script ausente rebaixa a verificação a opcional, sem bloquear a entrega.
- Limite honesto: enxugar instrução reduz custo de contexto e omissão provável, mas ganho de resultado segue sem medição comparativa nova nesta versão; julgamento semântico continua da IA e nenhuma peça promete texto indetectável nem aprovação em detector.

## 4.21

Arquitetura híbrida completa na `human-writing`, cada forma no seu trabalho: mapa para estrutura, schema para estado, tabela e teste para decisão, exemplo contrastivo para julgamento, verificador determinístico para o que código decide e eval para medir em vez de prometer.

- Mapa curto no núcleo: cinco nós, peça sem objeto pula, retorno do sentido à peça dona e ramo de diagnóstico que aponta e para. A fronteira repetida nas peças foi cortada; cada peça abre só quando a etapa pede.
- Exemplos contrastivos completos por peça, antes e depois com ganho nomeado e par contrário onde não mexer, começando pelo ritmo, onde a regra sozinha é mais fraca. Exemplo é calibração de julgamento, não molde de voz.
- Schema fechado do inventário como estado entre peças: `item`, `marca`, `literal`, `referente`, `relacao` e `restricao`, sem campo inventado; `literal` só em `travado na forma`.
- Novo `human-writing/scripts/verificar_travados.py`, Python 3 só com biblioteca padrão: confere URL, e-mail, placeholder, código, citação, número e cada `literal` do inventário, valida o schema e reprova número novo. Não prova sentido, voz nem naturalidade.
- Eval determinístico em `human-writing/tests/eval_human_writing.py` com casos por gênero e triggers separados em dev e held_out. Disparo medido uma vez contra modelo, lendo só as descrições das três partes: dev 16/19 e held_out 12/12; os três erros do dev eram gatilho implícito (reescrever natural, clarear sem mudar números, corrigir um trecho) e a descrição passou a nomeá-los. Uma rodada, um modelo: não é taxa estável.
- Limite honesto: o eval com e sem skill está montado e pontua preservação e sinal restante, mas a rodada comparativa desta versão não foi concluída; vantagem de resultado e conforto com leitor real seguem sem prova. Nenhuma peça promete texto indetectável nem aprovação em detector.

## 4.20

Revisão funcional da `human-writing` fechada nas cinco peças: execução ponta a ponta simulada por agentes independentes em textos variados e adversariais, com os defeitos corrigidos.

- Referência cruzada errada nas quatro peças depois do inventário: a ordem de trabalho mandava conferir pela seção de regras duras; agora aponta a conferência final.
- Descrição e gatilhos alinhados ao corpo: diagnosticar característica de IA sem reescrever entra na descrição; resumir, traduzir e escrever do zero saem dos casos de disparo e entram como fronteira nomeada, porque são da parte de escrita em geral e a invariante de preservação não cobre seleção nem criação. Texto gerado na hora a partir de fatos dados entra como rascunho para humanizar e conferir.
- Núcleo proporcional: peça sem objeto pula, ajuste pontual corrige só o escopo pedido e confere o resto sem corrigir, diagnóstico aponta e para sem provar autoria, e lacuna ou dúvida vai depois do texto, separada e rotulada.
- Critério que faltava entre avaliação travada e elogio livre: avaliação é a afirmação principal sobre coisa nomeada, com grau; elogio livre é cauda sem referente que só enfeita afirmação completa. Sinal forte que dispara sozinho é a expressão inequívoca inteira, nunca palavra isolada de lista. Fórmulas das peças passam a declarar todos os termos dos testes, incluindo carga, compreensão, relação e voz.
- Contradições internas resolvidas: ponto que sobe para a abertura é exceção declarada só em texto de serviço ou notícia; conclusão e promessa do autor não encolhem em silêncio na peça do sentido; item travado não reordena ideias.
- Registro corrigido: a limpeza da `human-writing` foi a 4.16 e a escolha da palavra, a 4.17; as entradas abaixo passam a dizer isso.
- Limite honesto: a revisão foi simulação de execução e auditoria de coerência, não medição contra modelo com casos rotulados. Disparo real, vantagem de resultado e conforto com leitor real seguem sem medição completa, e nenhuma peça promete texto indetectável nem aprovação em detector.

## 4.19

Organização visual e conferência do sentido entram na `human-writing` como quarta e quinta peças aprovadas, fechando o desenho das cinco peças: inventário, palavra, ritmo, visual e sentido.

- Novo módulo `human-writing/references/visual.md`, ligado do núcleo: bloco, título, lista, destaque, tabela e link só no livre, com ganho nomeável e sem mudar sentido, ordem das ideias nem ênfase. Molde visual só dispara em conjunto, forma repetida, mesmo peso visual para ideias de pesos diferentes e nenhum bloco se distinguindo na varredura. Lista numerada só com ordem ou prioridade afirmada na fonte; título afirma só o que o bloco afirma; link nomeia o destino e o endereço, travado na forma, não muda.
- Novo módulo `human-writing/references/sentido.md`, ligado do núcleo: reler o texto inteiro contra o inventário depois das peças anteriores e corrigir só onde o sentido quebra, referência sem dono, ligação que falta, salto, contradição interna, condição separada e grau trocado, sem fato novo e sem resolver contradição ou ambiguidade da fonte em silêncio. Problema de palavra, ritmo ou visual volta à peça dona dele.
- A revisão que gerou as duas peças simulou a instrução em textos variados e corrigiu o que viciava a execução: tudo virando lista e destaque em tudo como molde novo, número inventando ranking, título prometendo além do bloco, primeira tela desfazendo suspense do autor, vizinhança de frases virando causa afirmada, referência ambígua resolvida pelo candidato mais provável e promessa da abertura paga com fato inventado.
- Limite honesto: as cinco peças removem característica de IA de palavra, ritmo, página e sentido quebrado, e não prometem texto indetectável nem aprovação em detector. Disparo real, vantagem de resultado e conforto com leitor real seguem sem medição completa.

## 4.18

Ritmo da frase entra na `human-writing` como terceira peça aprovada, depois do inventário e da escolha da palavra.

- Novo módulo `human-writing/references/ritmo.md`, ligado do núcleo: frase e sequência de frases dentro do parágrafo, quebrando, fundindo ou reordenando oração só no livre, com ganho nomeável e sem mudar sentido, relação, ênfase nem referência. Regularidade artificial só dispara em conjunto, tamanho parecido, abertura ou estrutura repetida e mesmo peso para ideias de pesos diferentes; frase sobrecarregada sem hierarquia clara dispara sozinha. Comprimento é alarme, não meta: rodízio regular longa-curta, fragmento por cota e batida por parágrafo ficam fora.
- A revisão que gerou a peça simulou a instrução em textos variados e corrigiu o que viciava a execução: regularidade por tamanho sozinho redesenhando aviso e instrução, quebra separando condição, exceção e atribuição do que elas limitam, fusão inventando relação, batida inventando ênfase e repetição intencional tratada como defeito.
- Limite honesto: a peça remove regularidade artificial do desenho das frases e não promete texto indetectável nem aprovação em detector. Organização visual e conferência do sentido do texto inteiro ainda não entraram; disparo real e vantagem de resultado seguem sem medição completa.

## 4.17

Escolha da palavra entra na `human-writing` como segunda peça aprovada, depois do inventário: trocar palavra só no livre, com ganho nomeável e candidata aprovada no teste de sentido, referente, registro e carga, compreensão e ganho. Na dúvida, a palavra atual fica; precisão sem fonte é fato novo; sinônimo raro, gíria forçada e erro plantado ficam fora. Limite honesto: a peça remove característica de IA da palavra e não promete texto indetectável nem aprovação em detector.

## 4.16

Limpeza da `human-writing`: ela nasceu agora e passa a ser construída do zero, pedacinho por pedacinho.

- Saiu da skill todo o conhecimento antigo que ainda não foi revisado e aprovado peça por peça: módulos de humanização em português e inglês, detectores, forma visual, voz, calibração, invariantes geradas e script de sincronização. Esse material ficou separado em pasta temporária local, fora da skill e fora do repositório, como matéria de estudo.
- Ficou só o aprovado: núcleo mínimo declarando a construção em andamento e o módulo `references/inventario.md` revisado na 4.15. A descrição passou a dizer isso, sem prometer humanização completa.
- Limite honesto: enquanto as próximas peças não entram, a `human-writing` faz o inventário e nada além disso. Disparo real e vantagem de resultado seguem sem medição completa.

## 4.15

Inventário da `human-writing` integrado como módulo próprio, revisado contra alucinação antes de entrar.

- Novo módulo `human-writing/references/inventario.md`, ligado da seção 2 do núcleo: antes de trocar uma palavra, cada item é marcado `travado` (o sentido não muda, a palavra pode trocar por equivalente no mesmo grau), `travado na forma` (citação literal, nome e grafia, termo definido, código, link, placeholder e formato estrito, caractere a caractere) ou `livre` (forma de contar sem sentido, voz nem ênfase). Humaniza-se só o livre; na dúvida, travado; restrição do pedido também trava. O inventário é interno e proporcional ao risco, com teste de marca por perguntas operacionais, exemplos em contraste no ponto de decisão, ramos para falta, contradição e ambiguidade, regras duras e conferência item a item contra o inventário.
- A revisão que gerou o módulo simulou a instrução em textos variados e corrigiu o que viciava a execução: marca binária que congelava a palavra, lista de tipos que escondia atribuição, condição e modalidade, categoria declarada livre movendo condição e relação, e exemplo de um lado só ensinando a apagar gerúndio factual.
- Princípio do inglês técnico controlado da aviação (ASD-STE100) destilado na etapa da palavra, sem o manual: uma palavra, um significado; um termo por conceito, sem rodízio de sinônimo; condição antes da ação; frase longa como alarme, não proibição. Dicionário aprovado e teto rígido ficaram fora, porque achatariam ritmo e voz.
- Limite honesto mantido: o teste da marca continua julgamento semântico da IA; a instrução reduz alucinação e declara o critério de dúvida, mas não elimina erro de marcação nem prova que o texto ficou humano. Disparo real, teste entre modelos e hosts e vantagem de resultado seguem sem medição completa.

## 4.14

Tudo é SuperWriting: apresentação reorganizada e parte de humanização enxugada, sem mudar responsabilidade de nenhuma parte.

- README raiz, AGENTS.md e textos das partes passam a apresentar a SuperWriting como uma infraestrutura só, com partes especializadas dentro dela (`human-writing`, `super-writing` e `super-writing-video`), não skills separadas. Cada parte continua no formato Agent Skills, com fronteira e responsabilidade próprias: humanizar e organizar visualmente é só da `human-writing`; escrita em geral, da `super-writing`; vídeo e áudio, da `super-writing-video`.
- `human-writing` enxugada: textos da parte de 526 para 468 linhas e núcleo de 141 para 120, cortando repetição e texto sem efeito. Ficou só o que remove característica de IA, organiza para ler ou confere sentido, nas três etapas palavra, visual e sentido.
- Limite honesto mantido: disparo real entre as descrições das partes, teste entre modelos e hosts e vantagem de resultado seguem sem medição completa. Nenhuma correção garante aprovação em detector algum.

## 4.13

Humanização vira skill própria, com dona única.

- Nova skill `human-writing`, base de escrita para ler: primeiro escolhe as palavras de forma natural e humana, removendo qualquer característica de IA de estrutura, fluxo e superfície; depois organiza visualmente o texto já humanizado para leitura; por último relê o texto inteiro conferindo o sentido, cada frase fazendo sentido humano, ligação entre ideias explícita e nada obrigando a reler, com checklist próprio. Preserva fato, grau, avaliação e voz, sem baixar a qualidade para parecer humano e sem prometer texto indetectável nem aprovação em detector.
- Os módulos de humanização em português e inglês e o módulo de forma visual saíram da `super-writing` e moram na `human-writing`, junto do mapa de como detectores procuram sinal de IA no texto e da correção correspondente para cada mecanismo. Detector é referência de leitura, nunca meta: erro plantado, sinônimo raro e variação forçada ficam fora.
- `super-writing` e `super-writing-video` não humanizam mais: as descrições e os núcleos nomeiam a `human-writing` na fronteira, e nenhum módulo ou rota das duas trata de remover característica de IA ou organizar visualmente o texto para leitura.
- Limite honesto mantido: disparo real entre as três descrições, teste entre modelos e hosts e vantagem de resultado seguem sem medição completa. Nenhuma correção garante aprovação em detector algum.

## 4.12

Documentação oficial aplicada às duas skills (Agent Skills e boas práticas Anthropic), sem mudar regra editorial de fundo.

- Descrições em terceira pessoa, dizendo o que a skill faz e quando se aplica, com fronteira negativa nomeando a skill vizinha e contexto implícito. Triggers ampliados para 29 casos, com near-misses.
- Campo `compatibility` no frontmatter declarando requisitos de host e scripts opcionais em Python 3.9+ só com biblioteca padrão.
- Scripts auditados: `--help` de todo script testado, erro acionável, códigos de saída, `--dry-run` onde apaga, correção do help do leitor de retenção e do CI que rodava ao pedir ajuda.
- Sumário no topo de referência longa e manutenção com validação por modelo fresco, teste entre tamanhos de modelo e observação da navegação real.
- Limite honesto mantido: disparo real, teste entre modelos/hosts e vantagem de resultado seguem sem medição completa.

## 4.11

Fidelidade fina na humanização, a partir do diagnóstico do teste de 2026-12-28 (12 casos, juiz LLM único: geral 2 contra 5 do concorrente e 3 sem skill; fato 0 vitórias, voz 1). As causas foram subtração apagando avaliação e perspectiva da fonte, polaridade da posição distorcida, 2ª pessoa em aviso formal e ritmo de copy achatado.

- O inventário factual passa a incluir avaliação, grau, polaridade e perspectiva como fato. `scripts/analyze.py` lista avaliação perdida para conferência, sem virar violação automática nem lista de palavra obrigatória.
- Subtração apaga encenação, não a avaliação do autor, que fica em equivalente no mesmo grau. Em humanizar, o padrão é edição mínima eficaz; reconstrução só com sinal em conjunto ou pedido explícito.
- O registro manda na pessoa gramatical: aviso formal ou institucional mantém sujeito nomeado ou impessoal. Batida curta de copy com fato ou função se preserva; só a rajada vazia funde.

## 4.10

Arquitetura padrão de roteiro amarrada na skill de vídeo: ideia e lente, gancho com contexto e conflito, fixação, ciclos mas/portanto, travas e resistência, fechamento com retorno. Tem esqueleto mínimo e dispensa declarada para peça direta, de serviço ou crônica sem aposta real, sem forçar conflito nem inventar vilão, perda ou fato.

## 4.9

Auditoria de bugs e integridade dos scripts das duas skills.

- `check_sync.py` compara falas por ID comum de cena, detecta cenas e IDs de contrato duplicados, aceita marcações de pausa e respiração, ignora separadores e comentários HTML e bloqueia `Observações:` vazada na narração.
- `analyze.py` mascara código cercado e listas numeradas preservando os spans, ignora código e URL na densidade de conectivos e limpa timestamps SRT/WebVTT ao comparar transcrição com baseline, com retrocompatibilidade de baselines antigos.
- `route.py` compõe `--compact` e `--explain` com `--budget`; `validate_graph.py` rejeita flag desconhecida, detecta instrução duplicada no mesmo arquivo e mascara código nas checagens.
- `voice_profile.py` valida nome, cria subpastas, remove regra, tendência, observação e evitar, e compara transcrição. Núcleo despressurizado sem perder regra e README sincronizado com a versão.

## 4.8

Neuroescrita aprofundada, só complemento com evidência. Leitura: bloco depende do repertório, elemento novo se nomeia e exemplifica antes de combinar, coesão explícita calibrada por conhecimento, ordem dado antes do novo. Emoção e narrativa: lacuna com bordas e aposta possível, querer continuar separado de gostar, transporte com efeito pequeno a moderado, concreto sem selo de verdade. Fala: fronteira prosódica como pacote, um acento principal por bloco, proteção do meio do bloco, velocidade pela densidade. Visual e vídeo: tamanho crítico manda, serifa não decide velocidade, palavra-chave na tela em vez da frase narrada. Mitos barrados pelo nome: ocitocina da história, fonte especial, negrito parcial que acelera, multiplicador sem estudo.

## 4.7

O critério deixa de ser placar de juiz e passa a ser texto e fala agradáveis ao humano, sem pseudociência.

- Conforto neurocognitivo: memória de trabalho pequena e carga extrânea cortável, forma previsível com surpresa no conteúdo, sintaxe incremental com sujeito e verbo perto, sinalização condicional, fluência que não é verdade, esforço produtivo que fica e prosódia que agrupa a sintaxe, com força de evidência declarada em `psychology.md` e fontes em `research/SOURCES.md`. Na fala, fronteira prosódica onde a ideia vira e velocidade pelo ouvinte e pelo material, sem número universal de palavras por minuto.
- Reconstrução por ator nomeado, verbo forte e fato, com conclusão primeiro em número e risco e comprimento variado. Voz não se compra com benefício, intimidade ou informalidade sem fonte, e texto jurídico ou norma não vira tom de venda.
- Subtração primeiro em reescrita e resumo: cortar, fundir e subordinar antes de explicar. Frase nova só se o pedido exige ou corrige fato, condição ou taxa; implicação plausível sem fonte é fato novo e sai. Faixa de palavras é limite, não meta de preenchimento. A conferência conta frases e parágrafos contra a fonte.
- Condição, exceção e ressalva ficam junto do fato que limitam, em português, inglês, jurídico e relatório. Quebra em frase vizinha só ancorada, sem mudar nem alargar o escopo. Em precisão em português, 2ª pessoa direta quando o leitor é destinatário ou ator e o gênero permite, respeitado o registro formal da 4.11.
- Grau e alcance entram no inventário factual (até, no máximo, integral, up to, maximum, full, within), listados para conferência no `--inventario` e no `--diff`, sem violação automática. Novo módulo `references/humanization-en.md` para texto em inglês, em rota exclusiva com o módulo PT-BR, e amostra de voz abrindo `voice.md` na rota de humanizar.
- Mecanismos incorporados como ideia, sem copiar formulação: ranking, empate e simultaneidade; plano contra promessa; tentativa contra resultado; conclusão do autor preservada; delta do leitor; limiar do informal. Não importados: acrescentar fato ausente, lista de palavras banidas como regra e proibição absoluta de travessão.

## 4.6

Dois modos editoriais dentro da mesma skill de escrita, sem separar em duas: `precisao`, com trava de fato e de forma duras para jurídico, técnico, relatório e e-mail formal; e `autoral`, com trava de fato dura e forma frouxa para ensaio, opinião e voz calibrada. O modo é parâmetro que modula as regras existentes, escolhido por `--modo`, gênero ou padrão da rota, com modo misto quando rotas opostas combinam. O validador reprova modo sem trava de fato dura.

Benchmark separado por modo e por escopo (`ptbr_geral`, `en_geral`, `reescrita_en`, `video`), com placar geral só dentro de um escopo e um modo, e casos held_out autorais novos. O proxy determinístico vira alarme: diferença de forma sai listada para conferência, número ou nome novo sem base continua violação, e sem alarme não é aprovação. Leitura por seções desligada onde perde, teto de rota derivado do máximo medido, marcador de custo no ponto do link e registro de travessia local opt-in, desligado por padrão e sem conteúdo do usuário.

## 4.5

Cinco técnicas de arquitetura de skills, generalizadas e sem dependência nova.

- Leitura parcial por seção com `route.py --secoes`, mantendo leitura integral onde a nuance manda: voz, humanização, roteiro, entrega em par, revisor e YouTube.
- Descrição à prova de truncamento, com a decisão nos primeiros 80 a 120 caracteres e fronteira negativa entre as duas skills, mais camada opcional `agents/openai.yaml`.
- Contrato duro de saída dos scripts: teto de caracteres e linhas, só violações com localização e ID de regra, deduplicação, omitidos contados e delta por hash, com `--detalhado` preservando o formato completo.
- Prefixo estável para cache, sem data, versão ou caminho absoluto na saída do roteador, com checagem de CI contra BOM, CRLF e espaço final.
- Poda por ablação com regras de verdade e segurança nunca candidatas, não-inferioridade por intervalo de confiança, dev decidindo e held_out confirmando, e tokens por caso aprovado como portão contra rota que engorda sem ganho.

## 4.4

Melhorias do relatório comparativo de concorrentes, respeitando o que não perseguir: score de detector, viralidade, SEO ou CTR como meta, agente que publica sozinho, pipeline faceless, dependência pesada, catálogo enciclopédico e bootstrap sempre ligado.

- Vídeo: `retencao.py` lê CSV de retenção e reporta queda como janela entre pontos medidos; `pontuar_gancho.py` pontua pelo elo mais fraco e manda aposentar a nota se ela não separar acerto de erro nos dados de quem usa; `validar_embalagem.py` confere título, miniatura, capítulos, descrição e hashtags separando erro de plataforma de aviso editorial; `check_sync.py` ganha contrato promessa contra pagamento e livro-razão de afirmações com fonte.
- Escrita: triagem por faixa antes de reescrever, inventário factual com trava, gradação de força de sinal, mascaramento de código, citação e URL, diagnóstico com span e severidade, distância de voz e diversidade lexical. Perfil de voz com consentimento de destino, backup e completude por número de fontes.
- Editorial: diagnóstico antes de escrever, aprendizados rejeitados que não voltam, portão de três perguntas em copy, teto anti-fake em psicologia, Toulmin enxuto em argumentação e normalização PT-BR para leitura e TTS.
- Teleprompter com avanço por voz opcional e experimental, desligado por padrão. Licença MIT nas duas skills, `ci_check.py`, benchmark com intervalo de confiança, harness de evals e distribuição documentada.

## 4.3.1

Auditoria dos exemplos de calibração contra repositórios MIT estudados, mantendo os exemplos próprios onde já eram iguais ou superiores e incorporando só método comprovadamente superior, em módulo sob demanda e sem custo no núcleo: parágrafos completos de humanização nos moldes fragmentado teatral e nominalizado longo, exemplos PT-BR no formato fatos, antes, depois e limite, e transferência de voz sem vazamento de fatos da amostra.

## 4.3

- Diagnóstico cirúrgico por frase em `analyze.py --por-frase`, apontando só trechos com sinal acionável.
- Faixas editoriais orientativas por gênero em PT-BR (`baselines_ptbr.json`), declaradas como sinal, não corpus fechado nem meta.
- Divisão dos módulos pesados: `humanization-ptbr.md` sob condição de texto PT-BR e `voice-calibration.md` sob condição de perfil ou gêneros, cortando o contexto carregado por rota sem perder regra.
- Cartão persistente e editável de voz autoral em `voice_profile.py`, com promoção de observação a tendência e a regra fixa sob confirmação do autor e exportação compacta reutilizável entre sessões.
- Corte seco em notas e avisos institucionais curtos.

## 4.2

Métricas PT-BR novas no analisador (variação de aberturas, densidade de conectivos e Flesch adaptado ao português), orçamento de tokens por rota em `route.py --budget` e detecção de itens duplicados entre arquivos no validador. Documentação de pesquisa isolada em `research/` (auditoria, comparativo com licenças dos repositórios estudados, arquitetura, benchmark e fontes), fora do carregamento diário. Nos 10 casos held_out da época, a skill venceu o modelo sem skill por 8 a 1 sem perda factual, e a ablação mostrou ganho dos módulos sob demanda sobre o núcleo sozinho.

## 4.1

Analisador com métricas de ritmo, diversidade lexical e ancoragem factual, modo `--diff` bilíngue de preservação entre fonte e rascunho, comparação contra amostras do próprio autor e lint PT-BR expandido. Novo módulo de revisão editorial independente, somente leitura, que recebe só pedido, fontes e rascunho e devolve achados estruturados com critério de parada. Humanização com as cinco propriedades do registro de IA e reconstrução a partir dos fatos; voz em três camadas, com trava contra autoaprendizado a partir de texto gerado por IA. Benchmark reproduzível com casos dev e held_out separados.

## 4.0

Reestruturação no padrão Agent Skills. Separação em `super-writing` e `super-writing-video`, invariantes no topo dos dois núcleos, fronteira negativa nas descrições, índice de rotas gerado sem repetição e todos os links cruzados registrados em `graph.json`. Validação automática da especificação, dos tetos de linhas e tokens, da numeração sequencial, da ausência de travessões e da paridade entre links e grafo. Novos `check_sync.py` de sincronia narração e diretor, lint de superfície no analisador e conjunto de avaliação de disparo das duas skills.

## 3.7.1

Remoção do priming de IA da própria skill: zero travessões, protegido por teste, e fim das listas mecânicas com cabeçalho em negrito. Restauração das travas de fidelidade e revisão que a reescrita anterior tinha derrubado, entre elas pergunta que pressupõe fato, número trocado de dono, formato inventado e sinalização de fato sem verificação.

## 3.7

Revisão de arquitetura e de qualidade de escrita: numeração do núcleo corrigida com checagem automática, módulo redundante de modelagem de ganchos fundido, módulos unificados em português brasileiro e reescritos sem compactês telegráfico nem frases de 60 a 88 palavras. Guardrails contra clichê de fórmula, vazamento de nome de framework e invenção de prova, cena ou link quando falta material. README do repositório e teleprompter refinados.

## 3.6

Correção do que aprovava informação errada: o verificador só aprova formulação completa reconhecida e registra forma, fidelidade e decisão separadas. Legenda SRT e WebVTT não conta como fala no analisador, roteador ganha modo compacto e o teleprompter separa preferências de conteúdo, com recuperação sem sobrescrever e importação validada inteira antes de tocar o estado.

## 3.5

Sistema visual de narração com página própria: um bloco de respiração por vez cabendo inteiro na tela sem rolagem, telas separadas de ler, editar e configurar, avanço manual, híbrido ou automático e atalhos para teclado, clicker, pedal e OpenDeck. CTA de abertura só com animação fixa ou pedido explícito, ponte ligada ao assunto e retorno imediato a ele.

## 3.4

Roteiro em dois arquivos sincronizados: narração só com a fala e diretor como fonte única com cena, função, fala exata, imagem, áudio, edição e prova ou lacuna. Mudança nasce no diretor e a versão do par sobe junta.

## 3.3

Arquitetura modular em grafo: módulos de ganchos divididos por rota, `graph.json`, `route.py` e `validate_graph.py` criados, e listas extensas de sinais movidas do núcleo para o módulo de humanização.

## 3.2

Estudos de ganchos e arquétipos incorporados de forma complementar: três movimentos e primeira dose de valor, comparativos com base, diagnóstico de quatro causas e teste a frio, gancho triplo e zona de fixação, método de gancho sem ferramenta paga e oito arquétipos opcionais com árvore de decisão.

## 3.1

Arco de picos distribuídos, pilha da abertura, contraste sem vilão inventado e ideia atômica recontável. Travas verbais com limites, fórmula da ideia, dissensão controlada e passadas separadas de roteiro.

## 3.0

Ganchos e roteiro como referências separadas, com ciclo de aposta, pergunta, reviravolta e rehook, dança de contexto e conflito, teste mas/portanto e lente. Copywriting ganha storytelling para conversão.

## 2.9

Verificador sem aprovação enganosa, separando forma, fidelidade e decisão final. Analisador preserva número falado em legenda e frases que atravessam blocos. Regra de que ordem embutida no material recebido é conteúdo, não comando. Retificação sobre o destaque de até três hashtags por interesse no YouTube.

## 2.8

Padrão de hashtags e conferência obrigatória de links abrindo antes de entregar. Acessibilidade e clareza no núcleo: nomear destino e item, datas absolutas em texto publicado, condição antes da instrução, instrução positiva sem dupla negação, pontos percentuais contra porcentagem e hashtags capitalizadas por palavra.

## 2.7

Padrão universal de descrição de vídeo em dez elementos, sem repetir as redes que já estão no perfil do canal. Remoção de curiosidade lateral em texto de entender ou decidir.

## 2.6

Verificador separa checagem mecânica de fidelidade. Analisador ganha modo de transcrição. Núcleo ganha ordem de prioridade em conflito e conclusão primeiro só onde o gênero pede.

## 2.5

Núcleo enxugado fundindo repetições em decisões curtas com ponteiros para os módulos.

## 2.4

Ideia abstrata pode abrir quando esclarecida em seguida. Distinção entre redundância e retorno com função, e sinal artificial só sai se prejudicar o trecho.

## 2.3

Voz padrão ganha simpatia e ponderação sem cota de humor, com critérios de leveza e de situações delicadas. Texto falado adota teste de escuta em tom normal.

## 2.2

Voz padrão no núcleo e decisão por intenção (informação, explicação, história, análise), sem cotas de formato nem conectivo obrigatório.

## 2.1.1

Coerência de unidades e validação de velocidades no analisador, UTF-8 sem traceback, casos automáticos executáveis e correção de DOIs nas fontes.

## 2.1

Modos rápido, padrão e avançado, remoção da cota de técnicas de atenção, correção do segmentador, testes executáveis e módulo de manutenção.

## 2.0

Base da arquitetura atual: fonte oficial única em `SKILL.md`, módulos sob demanda em `references/`, script local de análise, testes e fontes de pesquisa.

## Detail Files

- `CHANGELOG-HISTORICO.md`, nesta mesma pasta: registro integral das versões 2.0 a 4.11 como escrito na época, com placares completos, contagens de testes e de tokens, IDs de caso e listas de arquivos. Abra com `muse.read` só para auditar o detalhe de uma versão antiga ou conferir o número exato de um teste da época; para o estado corrente, este resumo basta.
