# Changelog: histórico integral

Registro completo das versões 2.0 a 4.11 como foi escrito na época, com placares, contagens de testes e de tokens, IDs de caso e listas de arquivos. O `CHANGELOG.md` traz o resumo corrente de cada versão. Abra este arquivo só para auditar o detalhe de uma versão antiga. Contagens e placares aqui descrevem a versão da época, não o estado atual.

## 4.11

- **Fidelidade fina na humanização (diagnóstico do teste de 2026-12-28, 12 casos, juiz LLM único: geral 2 contra 5 do concorrente e 3 sem skill; fato 0 vitórias, voz 1)**: causas observadas foram subtração apagando avaliação e perspectiva da fonte, polaridade da posição distorcida, 2ª pessoa em aviso formal e ritmo de copy achatado. Correções generalizadas, sem copiar texto de concorrente e sem nome pessoal: inventário factual passa a incluir avaliação, grau, polaridade e perspectiva como fato (`scripts/analyze.py` lista avaliação perdida para conferência, igual ao grau, sem virar violação automática nem lista de palavra obrigatória); subtração apaga encenação, não avaliação do autor, que fica em equivalente no mesmo grau; intensidade de edição graduada, com edição mínima eficaz como padrão em humanizar e reconstrução só com sinal em conjunto ou pedido explícito; registro manda na pessoa gramatical (aviso formal ou institucional mantém sujeito nomeado ou impessoal); batida curta de copy com fato ou função se preserva, só a rajada vazia funde. Regras nos módulos donos (núcleo, `humanization.md`, `humanization-ptbr.md`, `humanization-en.md`, `copywriting.md`), pagas com compressão de redundância para seguir nos tetos de rota; casos ED-130 a ED-134 e `tests/test_humanizacao_fidelidade.py`. Limitação declarada: nenhum reteste comparativo foi executado; só geração pareada com juiz cego diz se o placar vira. Publicada como 4.11 com aprovação do usuário.

## 4.10

- **Arquitetura padrão de roteiro amarrada na skill de vídeo**: revisão contra a estrutura de storytelling e ganchos já estudada (2026-12-27) mostrou gancho, ciclo, fixação e *loop* presentes, mas frouxos na rota padrão e com contexto/conflito, teste "mas/portanto", resistência e travas morando fora da skill de vídeo. `roteiro.md` ganha a arquitetura única (ideia e lente, gancho, fixação, ciclos, travas, fechamento) com esqueleto mínimo e dispensa declarada para peça direta ou crônica sem aposta real, sem forçar conflito nem inventar vilão, perda ou fato. Núcleo da skill de vídeo manda seguir a arquitetura abrindo ganchos e ciclo nas condições da rota. Redundância dos cinco elementos enxugada para caber no teto de rota simples. Testes novos de arquitetura (vídeo 111 OK).

## 4.9

Auditoria completa de bugs, integridade de scripts, despressurização do núcleo e atualização documental das duas skills (zero dependências externas, 100% Python 3 stdlib, zero regressões):

- **Sincronia de roteiro mais rigorosa e sem falsos negativos (`super-writing-video/scripts/check_sync.py`)**:
  - Comparação de falas por ID comum de cena em vez de `zip()` posicional: faltar `Cena 2` na narração não esconde mais divergência de fala na `Cena 3`, e `palavras_faladas` soma todas as cenas da narração.
  - Detecção explícita de `cenas_duplicadas` (diretor ou narração) e de IDs repetidos no contrato (`promessa_duplicada`, `pergunta_duplicada`) sem sobrescrita silenciosa.
  - Marcações de leitura autorizadas ampliadas para `[pausa curta]`, `[pausa longa]`, `[pausa 2s]`/`[pausa 1,5s]` e `[respiração]`; separadores `---` e comentários HTML `<!-- ... -->` ignorados na narração; `Observações:` vazada na narração agora é bloqueada como campo de produção.
- **Preservação, conectivos e transcrições sem contaminação (`super-writing/scripts/analyze.py` e `tests/benchmark.py`)**:
  - `_frases_com_span` mascara blocos de código cercados (`` ```...``` ``) e listas numeradas (`1. `, `2) `) mantendo comprimento e spans `[inicio, fim)` intactos no texto original, eliminando falsos nomes próprios inventados em `--diff`.
  - `densidade_conectivos` passa a ignorar blocos cercados, código inline e URLs.
  - `--transcricao --com-baseline` (e `comparar_com_baseline(..., transcricao=True)`) agora limpa timestamps SRT/WebVTT antes de comparar com o baseline.
  - `CHAVES_ESTILO` e `tests/benchmark.py` incorporam `variacao_aberturas`, `densidade_conectivos` e `flesch_pt`, mantendo 100% de retrocompatibilidade com baselines legados.
- **Roteador e validador de grafo endurecidos (ambas as skills)**:
  - `route.py`: corrigida a composição de `--compact` ou `--explain` com `--budget` (antes `--budget` engolia `arquivos`, `modo editorial`, `bloqueios` e `verificações`).
  - `validate_graph.py`: rejeita flags desconhecidas com código de saída `2` (antes ignorava silenciosamente retornando `0`), mascara blocos de código cercados na checagem de links e duplicatas, detecta instruções duplicadas dentro do mesmo arquivo e usa substituição segura (`lambda _: bloco`) em `escrever_indice()`.
- **Perfil de voz mais seguro e prático (`super-writing/scripts/voice_profile.py`)**:
  - Valida `--nome` não vazio com erro limpo (sem traceback), cria subpastas de destino automaticamente em `_salvar_json()`, adiciona `--remover-regra`, `--remover-tendencia`, `--remover-observacao` e `--remover-evitar` em `atualizar`, e adiciona `--transcricao` em `comparar`.
- **Núcleo despressurizado e higiene de testes**:
  - `super-writing/SKILL.md` enxugado apenas em prolixidade verbal de `~4.996` para `~4.790` tokens estimados (`+210` tokens de folga sob o teto de `5.000`, sem perder nenhuma regra).
  - Corrigido vazamento de socket (`ResourceWarning: unclosed <socket.socket>`) em `super-writing/tests/test_validate_ci.py` com `server_close()` + `join()`.
  - Documentação raiz (`README.md`) sincronizada da v4.3.1 para a v4.9 (27 módulos, modos editoriais, neuroescrita, scripts de vídeo e escrita, e contagem atualizada de testes).

## 4.8

- **Neuroescrita aprofundada, só complemento com evidência**: estudo profundo de leitura, fala e emoção/narrativa fundido sem redundância. Leitura: bloco depende do repertório e elemento novo se nomeia/exemplifica antes de combinar, coesão explícita calibrada por conhecimento, surprisal e ordem dado antes do novo. Emoção/narrativa: lacuna com bordas e aposta possível, querer continuar separado de gostar, transporte com efeito pequeno a moderado, emoção que seleciona o centro e prejudica periferia, concreto sem selo de verdade. Fala: fronteira prosódica como pacote e não pausa isolada, um acento principal por bloco com contraste, variação melódica média, proteção do meio do bloco, velocidade pela densidade e clareza por articulação. Visual: tamanho crítico manda, serifa não decide velocidade, espaçamento como acessibilidade. Vídeo: palavra e imagem juntas, palavra-chave na tela em vez da frase narrada. Mitos barrados nomeados: ocitocina da história, fonte especial, negrito parcial que acelera, multiplicador sem estudo. Limites: laboratório, idiomas e desfechos de compreensão/memória, não retenção garantida. Relatório em `estudo-neuroescrita-2026-12-28.md` fora da skill.

## 4.7

- **Conforto neurocognitivo de leitura e fala, sem pseudociência**: a pedido do usuário, o critério deixa de ser placar de juiz e passa a ser texto e fala agradáveis ao humano. `psychology.md` ganha a base com força de evidência declarada: memória de trabalho pequena e carga extrânea que se corta, cérebro que prevê (forma previsível, surpresa no conteúdo), sintaxe incremental (sujeito e verbo perto, dependência curta, sem encaixe duplo nem primeira leitura desmentida, conectivo de contraste/causa quando decide), sinalização condicional (ajuda quem é novo ou material complexo, pode atrapalhar quem domina), fluência que não é verdade e esforço produtivo que fica, e prosódia que agrupa a sintaxe. `spoken.md` e a skill de vídeo aplicam fronteira prosódica onde a ideia vira, ênfase no decisivo e velocidade pelo ouvinte e pelo material, sem número universal de palavras por minuto e sem correr para caber no tempo. Núcleo ganha a conferência de conforto (carga só do assunto; releitura por sintaxe, referente ou ordem reprova). Limites declarados: evidência muito de laboratório e de aprendizagem, efeito não garantido para pessoa ou texto concreto, "neuro" não é selo e dopamina não é botão. Fontes e limites em `research/SOURCES.md`. Testes: escrita 220 OK (4 novos), vídeo 103 OK, grafos válidos.
- **Voz e clareza por reconstrução, sem comprar voz (reteste 3)**: diagnóstico dos textos julgados mostrou que a subtração mantinha o esqueleto burocrático da fonte, frases médias uniformes e, em resumo, conclusão genérica repetida antes do detalhe, enquanto o concorrente ganhava por ator, verbo forte, circunstância abrindo e frase curta de virada, e às vezes por benefício inventado em copy. Regra nova no núcleo e alinhada nos três módulos de humanização: reconstruir em torno de ator nomeado, verbo forte e fato; conclusão primeiro é número e risco; comprimento variado com frase curta ancorada; voz não se compra com benefício, intimidade ou informalidade sem fonte, e jurídico/norma não viram tom de venda. Reteste nos mesmos 18 casos, juiz cego: clareza 11×3 e voz 8×4 contra o humanizer (antes 4×10 e 0×15), precisão/fato 8×0, geral 13×0; contra sem skill, geral 13×5 sem significância. Limitação declarada: juiz e rubrica mudaram junto (benefício inventado e informalidade fora do gênero passaram a contar contra), n pequeno e juiz LLM único, então a virada prova direção no recorte, não superioridade total. Núcleo dentro do teto; testes da escrita 216 OK. Detalhe em `teste-qualidade-2026-12-28-reteste3/relatorio.md`.
- **Precisão PT direta sem afrouxar fato (ajuste do diagnóstico de clareza)**: em texto em português dirigido a quem lê, o modo precisão prefere 2ª pessoa direta (você ou imperativo) quando o leitor é destinatário ou ator e o gênero permite, mantendo sujeito nomeado em relatório sobre terceiros e norma impessoal. Condição, exceção ou ressalva continuam junto do fato que limitam, em geral subordinadas na mesma frase; a quebra em frase vizinha só vale ancorada (sujeito, condição ou limite repetidos, sem pronome ambíguo) e quando o escopo não muda nem alarga, senão funde. Conferência de fusão não desfaz quebra ancorada que clareia. Regra alterada no núcleo e alinhada nos módulos de humanização, sem regra paralela; núcleo segue dentro do teto de 5.000 tokens estimados por compressão de redação redundante.
- **Reteste do ajuste (18 casos focados, juiz cego isolado)**: precisão/fato 7×0 contra o humanizer (p=0,016) e geral empatado 6×6, mas clareza 4×10 e voz 0×15 continuam perdendo neste recorte; no PT do ajuste, melhora nominal de um caso por critério, sem significância, e EN piorou sem mudança de regra (variância de geração/juiz). Ajuste mantido por não custar fato e mover o recorte certo, sem declarar vitória de clareza/voz. Detalhe em `diagnostico-clareza-2026-12-28.md` (adendo) e artefatos em `teste-qualidade-2026-12-28-reteste2/`.

Correções do diagnóstico de clareza do teste 4.6 (19 casos; derrota concentrada em precisão e reescrita em inglês por explicar demais o que bastava cortar ou subordinar). trava de fato, modo autoral/voz e ressalva em gênero analítico intactos.

- **Subtração primeiro no núcleo**: em reescrita e resumo, cortar, fundir e subordinar antes de explicar; frase nova só se o pedido exige ou corrige fato, condição ou taxa, e implicação plausível sem fonte é fato novo e sai. Mais frases ou parágrafos que a fonte paga com clareza nomeável, ou não entra. Faixa de palavras é limite, não meta de preenchimento. Conferência final ganhou teste de fusão e subtração com contagem de frases e parágrafos contra a fonte. Núcleo segue dentro do teto de 5.000 tokens estimados, pagando o acréscimo com compressão de inventários que os módulos já detalham.
- **Condição, exceção e ressalva na mesma frase**: guarda que morava no módulo PT-BR promovida ao núcleo, valendo para inglês, jurídico e relatório; uma ideia por frase não separa a condição do fato que limita. Ressalva intacta é força e escopo inalterados em posição subordinada (gênero analítico mantém posição própria); disclaimer causal explícito só se o rascunho afirma causa ou o gênero pede avaliação de evidência. Primeira frase de aviso, resumo ou relatório de qualquer tamanho nomeia decisão, risco, data ou valor decisivos; título não substitui a conclusão.
- **Grau e alcance no inventário**: até, no máximo, integral, fluently, up to, maximum, full e within entram no inventário factual do núcleo, do módulo de humanização e de `scripts/analyze.py` (`--inventario` e `--diff` listam grau perdido para conferência, sem virar violação automática, porque equivalente de grau é leitura). `--diff` também conta frases e parágrafos contra a fonte.
- **Rota de inglês**: novo módulo `references/humanization-en.md` com cartões sinal, teste, transformação e manter (descompressão que achata registro formal, qualificador de grau cortado, verbo genérico, condição separada, copy virando ficha de fragmentos, vocabulário de época), aberto na rota `humanizar` pela condição `texto_en`, mutuamente exclusiva com `texto_ptbr` no grafo, no roteador e na medição de teto. Equivalentes em inglês saíram do módulo PT-BR. Condição `com_amostra` abre `voice.md` na rota `humanizar`.
- **Mecanismos incorporados como ideia, sem copiar formulação**: distinções semânticas (ranking, empate e simultaneidade; plano contra promessa; tentativa contra resultado), conclusão do autor preservada em edição de estilo, delta do leitor, conversão acionável de número e prazo, restauração do que a simplificação derruba, colapso de ressalvas redundantes, limiar do informal (dois problemas independentes) e amostra sobrepondo o padrão. Não importados: acrescentar fato ausente, lista de palavras banidas como regra e proibição absoluta de travessão.
- **Tetos de rota recalibrados com medição**: simples 7.670 para 8.240 e completa 9.220 para 13.420 tokens estimados, porque a maior rota completa realizável passa a ser `humanizar` com `texto_ptbr`, `com_amostra` e `perfil_ou_generos` (quatro módulos). Custo declarado: humanizar com amostra e perfil carrega mais contexto; em troca, voz deixa de ficar fora da rota.
- **Limitações declaradas**: nenhum julgamento comparativo novo foi executado; as correções miram a causa diagnosticada, mas só geração pareada com juiz cego diz se a derrota de clareza fecha. Perda de grau no `--diff` é alarme para conferência, não prova de perda quando há equivalente.

## 4.6

- **Dois modos editoriais na skill de escrita, sem separar em duas skills**: `precisao` (jurídico, técnico, relatório, correção factual, e-mail formal; trava de fato e de forma duras, inventário factual, voz subordinada à clareza) e `autoral` (ensaio, opinião, argumentativo, voz calibrada; trava de fato continua dura, trava de forma afrouxa, voz e posição mandam). Modo é parâmetro que modula as regras existentes, sem cópia: definição em `graph.json` (`modos_editoriais`, `modo_por_entrada`, `modo_por_genero`), escolha em `route.py` por `--modo` explícito, `--genero` ou padrão da rota, com modo misto quando rotas de padrões opostos combinam (fato em precisão, voz em autoral). `validate_graph.py` reprova modo sem trava de fato dura, entrada sem padrão e gênero mapeado para modo inválido.
- **Benchmark separado por modo**: campo `modo_editorial` em todos os casos, `--modo` em list/prepare/metrics/score, `por_modo` em métricas e placar, e placar geral só com um escopo e um modo julgados. Seis casos held_out autorais novos (`AUT-HOLD-01` a `06`: argumentativo, ensaio e voz calibrada, dois de cada) para confirmar se a derrota observada nesses gêneros se repete; argumentativo, ensaio e voz passam de 1 para 3 casos held_out cada em ptbr_geral.
- **Limitações declaradas**: nenhum julgamento novo foi executado nesta mudança; os casos novos ainda precisam de geração pareada e juiz cego (humano ou LLM, com viés declarado) para dizer se o modo autoral fecha a derrota. Núcleo em ~4.747 tokens estimados, dentro do teto de 5.000 e dos tetos de rota.
- **Correções do relatório de eficiência de 2026-12-28 (itens viáveis localmente)**: teto do `analyze.py --lint --por-frase` fechado (cabeçalho de métricas, triagem, gênero e baseline dentro do contrato; adversarial 1.784 para 1.497 chars no teto de 1.500 e 471 para 299 no teto de 300, `--detalhado` e `--json` intactos); benchmark separado por escopo (`ptbr_geral`, `en_geral`, `reescrita_en` novo com 5 dev e 5 held_out de reescrita de prosa em inglês para comparar no terreno do humanizer, `video`), com `--escopo` e placar que não se soma entre escopos; proxy determinístico vira alarme (número repetido da base, correção de formato como `%` para pontos percentuais e data reformatada são diferença de forma, não violação factual; número ou nome novo sem base continua violação; sem alarme não é aprovação); modo seções desligado onde perde (decisão por módulo em `route.py --secoes`, leitura direta para integral ou pequeno, `secoes_integrais` orçadas pelos tokens reais) e teto de rota por classe derivado do máximo medido mais ~5%, com aviso no orçamento e reprovação no `validate_graph`; furos de link em prosa fechados com marcador de custo no ponto do link, validado mecanicamente contra o grafo e o custo medido; registro de travessia real local e opt-in (`scripts/travessia.py` nas duas skills, desligado por padrão, JSONL fora da skill, sem conteúdo do usuário, resumo de frequência, custo por funcionalidade e nunca lidos para alimentar ablação futura).
- **Limitações dessas correções**: nenhuma geração comparativa nova foi executada (os casos `reescrita_en` são instrumento, não resultado; n=5 por split ainda é pequeno); proxy tem ambiguidades declaradas (milhar contra decimal, `%` para pontos percentuais como forma mesmo em contexto errado) e por isso diferença de forma sai listada para conferência; marcadores de custo e instrução de rota aumentaram núcleos e módulos com muitos links, preço de tornar visível custo antes invisível; travessia depende de o agente ou host chamar o registro, sem coleta automática, e amostra local não representa todos os usuários. Eval com modelo acessível, leitura humana e segundo modelo seguem fora, sem número fingido.

## 4.5

Cinco técnicas do relatório de arquitetura de skills de 2026-12-28, generalizadas para qualquer pessoa e qualquer canal, sem dependência externa nova e publicada como 4.5 nas duas skills:

- **Leitura parcial por seção**: `route.py --secoes` nas duas skills devolve arquivo, seção endereçável por slug, faixa de linhas, tokens estimados e "use quando", com linha de contexto do módulo; leitura integral marcada no `graph.json` onde a nuance manda (voz, humanização, roteiro e entrega em par, seções específicas de revisor e YouTube). Orçamento compara arquivo inteiro contra modo seções com premissa declarada (índice + 1 seção mediana por módulo não integral).
- **Descrição à prova de truncamento**: decisão nos primeiros 80 a 120 caracteres, fronteira negativa curta entre as duas skills na segunda frase, gêneros por último; camada opcional `agents/openai.yaml` nas duas, sem campo fora do conhecido.
- **Contrato duro de saída dos scripts**: `scripts/contrato_saida.py` nas duas skills com teto rígido de caracteres e linhas, só violações, uma linha por violação com localização e ID de regra, deduplicação, contagem obrigatória de omitidos e delta por hash (`sem mudança <hash>`); integrado aos validadores de embalagem, sincronia e gancho (conciso) e ao lint e diagnóstico por frase, com `--detalhado` preservando o formato completo.
- **Prefixo estável para cache**: saída do roteador sem data, versão ou caminho absoluto, ordem determinística, `hash_prefixo` por rota e etapa de CI reprovando BOM, CRLF, espaço final e prefixo instável entre execuções. Zero redução de tokens na janela; desconto só onde o host cachear prefixo reutilizado.
- **Poda por ablação e tokens por caso aprovado**: `tests/ablacao.py` com inventário por módulo, seção e regra, protegidas de verdade e segurança nunca candidatas, eliminação gananciosa com não-inferioridade por IC95%, dev decide e held_out confirma, fronteira qualidade x tokens e cláusula de expiração por geração de modelo; benchmark e evals registram tokens carregados e tokens por caso aprovado, com portão de regressão contra rota que engorda sem ganho de aprovação.
- **Limitações declaradas**: ganho do modo seções é estimativa chars/3.8 com premissa de seção mediana; nenhuma poda real foi executada nem eval rodou contra modelo de verdade (mecanismo testado com stub); eficácia de disparo das novas descrições exige conjunto retido de gatilhos; `openai.yaml` não validado contra host real.

## 4.4

Implementação das melhorias do relatório comparativo de concorrentes de 2026-12-28, generalizadas para qualquer canal e qualquer pessoa que instalar a skill, sem nome de canal, sem dependência externa nova (só Python stdlib) e respeitando o que o relatório mandou não perseguir (score de detector, viralidade, SEO ou CTR como meta, agente que publica sozinho, pipeline faceless, dependência pesada dentro da skill, catálogo enciclopédico, bootstrap sempre ligado).

- **Medir (vídeo)**: `super-writing-video/scripts/retencao.py` lê CSV de retenção exportado (cabeçalhos PT/EN), reporta queda como janela entre pontos medidos, separa sair de pular só quando há coluna para isso, liga queda a marcos de fala/quadro e guarda notas persistentes por canal para o próximo roteiro. `scripts/pontuar_gancho.py` pontua gancho em português pelo elo mais fraco, com diagnóstico por critério, nota manual, critério não aplicável e calibração nos dados de quem usa (resultado datado; se a nota não separar acerto de erro, o script declara e recomenda aposentar).
- **Validar (vídeo)**: `scripts/validar_embalagem.py` confere título, texto de miniatura, capítulos, descrição e hashtags com erros de plataforma separados de avisos editoriais, prévia de corte de celular e código de saída. `check_sync.py` ganhou contrato promessa contra pagamento, pergunta aberta contra fechamento e livro-razão de afirmações com fonte no roteiro longo, retrocompatível. Busca pela frase que o vídeo responde por inteiro entrou em `youtube.md`, sem score arbitrário.
- **Triagem, fato e voz (escrita)**: `analyze.py` ganhou triagem por faixa antes de reescrever (faixa não é score de detector nem meta), inventário factual nomeado com trava e código de saída na violação, gradação de força de sinal (fraco só com vizinho forte), mascaramento de código/citação/URL antes de pontuar, saída Fix first por custo, diagnóstico com span e severidade, distância de voz Burrows Delta com palavras funcionais PT-BR e MTLD. `voice_profile.py` ganhou consentimento de destino, backup antes de sobrescrever e completude com confiança por número de fontes. Linguagem simples tipo PorSimples e ferramentas externas opcionais documentadas sem virar dependência.
- **Editorial**: diagnóstico antes de escrever, aprendizados rejeitados que não voltam, portão de três perguntas e marcador de evidência em copywriting; roteador de criatividade com artefato e experimento; teto anti-fake e teste de transparência em psicologia; Toulmin enxuto com rubrica em argumentação; regra com número e verificação em jornalismo e visual; normalização PT-BR fechada para leitura e TTS em spoken; consenso multi-revisor opcional só para texto estratégico em reviewer.
- **Teleprompter**: avanço de bloco por voz como modo opcional e experimental, desligado por padrão e sem persistir entre sessões, com avisos de nuvem, HTTPS/localhost e suporte de navegador; manual continua padrão.
- **Arquitetura, testes e distribuição**: campo `license` e arquivo LICENSE nas duas skills, regras da spec Agent Skills e checagem opcional de link externo com saída para CI no `validate_graph.py`, `scripts/ci_check.py`, benchmark com intervalo de confiança por bootstrap e teste de sinal, harness `tests/run_evals.py` para triggers e execução pareada com comando de modelo configurável (dry-run sem modelo), registro de propostas rejeitadas, regra de sincronia de versão e distribuição documentada (`npx skills`, pasta manual, núcleo colado, nota de plugin).
- **Verificação**: escrita 69 para 99 testes, vídeo 23 para 49 testes, todos passando; os dois `validate_graph.py` válidos; nenhum nome de canal ou pessoa nas duas skills.
- **Limitações declaradas**: nenhum eval rodou contra modelo de verdade (só dry-run e stub); `npx skills` e plugin não testados na publicação; CI real ainda precisa do workflow na raiz do repositório; avanço por voz não testado em aparelho e navegador reais; pontuador de gancho é triagem por marcas de texto e depende de calibração nos dados de quem usa; sair versus pular depende de colunas que a exportação nem sempre traz.

## 4.3.1

Auditoria cirúrgica de exemplos de calibração comparando a SuperWriting contra os quatro repositórios MIT estudados (mantendo intactos todos os nossos exemplos em que já éramos iguais ou superiores e incorporando apenas métodos de exemplo comprovadamente superiores em módulos sob demanda, sem adicionar tokens ao `SKILL.md`):

- **Exemplos de parágrafo inteiro para estilos modernos de IA (`references/humanization.md`)**:
  - Preservados os 3 exemplos triplos `Antes / Depois / Manter` da SuperWriting.
  - Adicionados 2 exemplos de parágrafo completo (adaptados do método *worked passages* de `AshwinSathian/humanize-writing-skill`, licença MIT, em PT-BR nativo e zero travessões) cobrindo os dois moldes modernos sem palavras banidas: **estilo fragmentado teatral** (preservando 100% dos números) e **estilo nominalizado longo** (quebrando onde muda o sujeito e cortando `"significativa"` sem inventar número).
- **Exemplos PT-BR com fatos controlados e limite de não extrapolação (`references/humanization-ptbr.md`)**:
  - Adicionados 3 exemplos no formato `Fatos -> Antes -> Depois -> Limite` (adaptados do método de `vinicq/humanizer`, licença MIT): condição vs. fato consumado, aviso profissional sem promessa inventada e avaliação sem salto de conclusão.
- **Exemplo de transferência de voz sem vazamento de fatos (`references/voice.md`)**:
  - Adicionado exemplo compacto `Amostra -> Rascunho -> Reescrita` (adaptado do método *Voice* de `blader/humanizer`, licença MIT, em PT-BR nativo) demonstrando transferência de ritmo e registro sem vazar fatos da amostra.
- **Preservados intactos**: todos os exemplos de `SKILL.md`, `humanization.md` (triplos), `super-writing-video/references/` e demais módulos onde a SuperWriting já era igual ou superior.
- **Verificação**: `92/92` testes verdes, `validate_graph.py` aprovado em ambas as skills (`SKILL.md` inalterado em `~4.351` tokens; `humanization.md` `~1.795`, `voice.md` `~1.338`, rota composta `humanizar calibrar_voz` `~7.484`, economia de `56,6%`), zero travessões e zero links quebrados.

## 4.3

Implementação das cinco melhorias operacionais e de economia de contexto mapeadas após o estudo comparativo e a ablação da v4.2 (zero dependências externas, Python 3 stdlib):

- **Diagnóstico cirúrgico por frase (`scripts/analyze.py --por-frase`)**:
  - Nova função `diagnosticar_frases` e flags `--por-frase` / `--limite-frase N` (padrão 32): aponta frase a frase apenas trechos com sinais acionáveis (`frase_longa`, `sem_ancora`, `conectivos_acumulados`, `nominalizacao_alta`, `gerundio_avaliativo`), evitando reescritas amplas quando o problema é localizado.
- **Faixas editoriais orientativas por gênero em PT-BR (`scripts/baselines_ptbr.json` + `analyze.py --genero`)**:
  - Novo arquivo leve de referência (`noticia`, `tecnico`, `email`, `roteiro_falado`, `ensaio`) e flags `--genero NOME` / `--listar-generos`, explicitamente declarado como sinal orientativo (não corpus fechado nem meta obrigatória), indicando status `abaixo` / `dentro` / `acima` por métrica.
- **Divisão sob demanda dos dois módulos mais pesados (`humanization.md` e `voice.md`, 14 → 16 módulos universais)**:
  - `humanization.md` (`~2.233` → `~1.221` tokens, `-45,3%`) mantém as 5 propriedades RLHF, camadas, antídotos e exemplos triplos; o catálogo nativo PT-BR e as listas completas passam para `references/humanization-ptbr.md` (`~1.124` tokens, condição `texto_ptbr`).
  - `voice.md` (`~2.007` → `~1.193` tokens, `-40,6%`) mantém as 3 camadas, calibração por amostra e carisma; entrevista rápida, perfil persistente/CLI e tabela de 10 gêneros passam para `references/voice-calibration.md` (`~991` tokens, condição `perfil_ou_generos`).
  - Economia real medida via `route.py --budget`: rota `humanizar` caiu de `~6.414` para `~5.572` tokens (`-13,1%`), `calibrar_voz` de `~6.188` para `~5.544` (`-10,4%`) e a rota composta `humanizar calibrar_voz` de `~8.421` para `~6.765` (`-19,7%`, menos `1.656` tokens), sem perder nenhuma regra.
- **Cartão persistente e editável de voz autoral (`scripts/voice_profile.py`)**:
  - Novo CLI local em Python 3 stdlib (`criar`, `atualizar`, `promover`, `prompt`, `comparar`) combinando as 3 camadas de voz, promoção de `observacoes` → `tendencias` → `regras_fixas` sob confirmação do autor, `origem_amostras: "humano_confirmado"`, baseline numérico de `analyze.py` (compatível diretamente com `analyze.py --com-baseline`) e exportação de cartão compacto (`~150–250` tokens) reutilizável entre sessões.
- **Concisão em notas curtas e casos de regressão (`SKILL.md`, `tests/CASOS.md`, `tests/casos.py`)**:
  - Regra explícita de corte seco em notas e avisos institucionais curtos na seção 3 de `SKILL.md` (lição do confronto `HOLD-01` com `vinicq`).
  - Três novos casos editoriais (`126 → 129`): `ED-127 [auto]` (manter intacto sem hipercorreção), `ED-128 [parcial]` (nota institucional seca `<= 45` palavras com ponto percentual e preservação de negação) e `ED-129` (troca de padrão / *pattern swap*).
- **Verificação**: `92/92` testes automatizados verdes (`69` em `super-writing/tests` + `23` em `super-writing-video/tests`), ambos os `validate_graph.py` aprovados (`super-writing/SKILL.md`: 122 linhas, `~4.351` tokens; `super-writing-video/SKILL.md`: 70 linhas, `~2.010` tokens), zero travessões (`—`) e zero links quebrados.

## 4.2

Consolidação da evolução científica, observabilidade de orçamento de contexto, expansão de métricas PT-BR e entrega completa da documentação de pesquisa (fora do carregamento diário da skill):

- **Linguística computacional expandida (`super-writing/scripts/analyze.py`)**:
  - Três novas métricas determinísticas em Python 3 stdlib: `variacao_aberturas` (diversidade das aberturas de frase), `densidade_conectivos` (conectivos discursivos por 100 palavras) e `flesch_pt` (índice Flesch adaptado ao português brasileiro por Martins et al. 1996 / NILC: `248,835 - 1,015 × palavras/frase - 84,6 × sílabas/palavra`), cobertas por testes em `tests/test_analyze.py`.
- **Observabilidade de tokens e governança anti-duplicação (`route.py` e `validate_graph.py` em ambas as skills)**:
  - `route.py --budget` (compatível com `--json`) calcula deterministicamente os tokens estimados carregados por qualquer rota frente à biblioteca completa e a porcentagem de economia (`73,3%` em `ajuste_local` universal; `59,1%` em `humanizar`; `78,3%` em `criar_abertura` de vídeo), coberto em `tests/test_graph.py`.
  - `validate_graph.py` passa a detectar itens de lista duplicados (normalizados, `>= 75` caracteres) entre arquivos da mesma skill e ganha `--budget` para listar linhas, palavras e tokens por arquivo (`super-writing/SKILL.md`: 120 linhas, `~4.181` tokens; `super-writing-video/SKILL.md`: 70 linhas, `~2.010` tokens).
- **Benchmark expandido, comparação externa e ablação (`super-writing/research/BENCHMARK.md`)**:
  - Avaliação determinística e pareamento cego A/B (juiz LLM isolado) nos 10 casos `held_out`: contra o modelo sem skill, `v4.1/v4.2` venceu por `8×1` (1 empate; `5×0` na segunda metade `HOLD-03,06,07,09,10`), com `0` perdas factuais reais e `0` nomes próprios inventados (contra `2` perdas numéricas reais e `2` nomes novos no modelo sem skill), maior ancoragem (`0,529` vs. `0,476`), menos conectivos (`0,257` vs. `0,361`) e maior legibilidade `flesch_pt` (`56,51` vs. `53,92`).
  - Ablação (`v4.1/v4.2` completa vs. apenas `SKILL.md`, 5 casos): completa venceu `4×1`, confirmando ganho dos módulos sob demanda.
  - Comparação com `vinicq/humanizer` (5 casos): empate técnico em qualidade (`2×2`, 1 empate) com **60,9% menos contexto** (`~8.398` vs. `~21.457` tokens estimados).
  - Limitações e pendências registradas com transparência: julgamento cego `AshwinSathian vs. v4.2` (pacote pronto com semente `2031`, juiz interrompido por cota), avaliação humana cega, bateria multi-modelo e medição de latência/chamadas.
- **Entregáveis de auditoria, engenharia reversa e arquitetura (isolados em `super-writing/research/`)**:
  - Novos [`AUDITORIA.md`](research/AUDITORIA.md), [`COMPARATIVO.md`](research/COMPARATIVO.md) (com SHAs exatos e licenças dos 5 repositórios), [`ARQUITETURA.md`](research/ARQUITETURA.md), [`BENCHMARK.md`](research/BENCHMARK.md), [`RELATORIO_EXECUTIVO.txt`](research/RELATORIO_EXECUTIVO.txt) e atualização de [`SOURCES.md`](research/SOURCES.md).
- **Verificação**: `86/86` testes automatizados verdes (`63` em `super-writing/tests` + `23` em `super-writing-video/tests`), ambos os `validate_graph.py` verdes e zero travessões (`—`) nos núcleos e módulos.

## 4.1

Evolução orientada por auditoria comparativa de cinco projetos abertos (`DaganGera/humanize`, `AshwinSathian/humanize-writing-skill`, `blader/humanizer`, `vinicq/humanizer` e estudo conceitual de `senlindesign/sen-skills/i-write`) com zero dependências externas, mantendo `super-writing/SKILL.md` enxuto (`120 linhas`, `~4.158 tokens estimados`, bem abaixo do teto de 5.000) e zero travessões (`—`) em toda a skill:

- **Linguística computacional e preservação determinística (`scripts/analyze.py`)**:
  - Novas métricas estilométricas independentes do tamanho do texto: `mattr_50` (Moving-Average TTR janela 50), variação de ritmo (`desvio_palavras_frase`, `cv_frases`, `diff_adjacente_frases`) e ancoragem factual (`taxa_ancoragem`, `par_abertura_sem_ancora`, `par_fechamento_sem_ancora`).
  - Novo modo `--diff FONTE RASCUNHO` (bilíngue PT-BR/EN): checagem determinística de números perdidos/acrescentados, contagem de negações `[fonte, rascunho]`, redução de palavras de escopo/certeza, citações/código inline, URLs e nomes próprios novos não presentes na fonte.
  - Novos modos `--baseline AMOSTRA... [-o PERFIL.json]`, `--against RASCUNHO AMOSTRA...` e `--com-baseline PERFIL.json` para comparação descritiva contra amostras do próprio autor (com aviso automático abaixo de 150 palavras, sem metas universais arbitrárias).
  - Expansão nativa de `--lint` para PT-BR: detecção de títulos em Title Case decalcado do inglês (`titulo_title_case_ptbr`), gerúndio avaliativo de fechamento (`gerundio_avaliativo_final`), evitação inflada de cópula (`evitacao_copula`) e fechamentos clichês (`fechamento_cliche`).
- **Revisão editorial independente (`references/reviewer.md`, 14º módulo universal)**:
  - Protocolo opcional somente-leitura para Modo Avançado (`revisao_independente`), recebendo somente pedido, fontes e rascunho (sem autojustificativa do redator), auditando 8 dimensões por prioridade, devolvendo achados estruturados (`onde | dimensão | problema | gravidade | confiança | correção mínima`) + bloco do que deve ficar intacto, e critério objetivo de parada (encerra sem achado alto/médio; máximo de 2 rodadas de ajuste).
- **Escrita humana desde a origem, PT-BR nativo e identidade autoral avançada**:
  - `SKILL.md`: reforço das invariantes contra fatos inventados no presente sobre o time/produto do leitor, tags falsas (`</skill>`) e notas falsas de sistema em prompt injection, preservação de registros fixos (API, jurídico/regulado, resumo/TL;DR, detalhe sensorial de ficção, estilo/jargão pedido pelo usuário), verificação de troca de padrão (*pattern swap*) e integração de `--diff` e `reviewer.md` na conferência final.
  - `references/humanization.md`: cinco propriedades estruturais duráveis do registro RLHF, protocolo de reconstrução a partir dos fatos com lote único de perguntas, seção dedicada de PT-BR nativo (decalques, gerúndio avaliativo, cópula, paralelismo negativo, tabela de substituições, termos técnicos protegidos e passada linguística PT-BR) e exemplos triplos `Antes / Depois / Manter`.
  - `references/voice.md`: separação em três camadas (perspectiva intelectual, estilo observável e meio), regras de amostra curta (<150 palavras) e idioma cruzado, trava contra autoaprendizado a partir de texto gerado por IA, teste de autoria, entrevista rápida opcional (6–10 perguntas + teste de substituição), perfil evolutivo em três níveis (`regra fixa`, `tendência`, `observação`) e tabela de preservação por gênero (10 gêneros).
- **Governança de grafo e benchmark científico reproduzível (fora do custo diário)**:
  - `validate_graph.py` (em ambas as skills) agora detecta módulos órfãos inalcançáveis a partir de `entradas`/`requer`/`ativa_se` e condições declaradas sem uso em `graph.json`.
  - Novos `super-writing/tests/benchmark_cases.json` (20 casos multi-gênero em PT-BR e EN separados em `10 dev` + `10 held_out`) e `super-writing/tests/benchmark.py` (`list`, `prepare` com randomização determinística por semente e `key.json` separado, `metrics` com estilometria/lint/`--diff`, e `score` com registro explícito de avaliador).
- **Verificação e limites declarados**:
  - `85/85` testes unitários passando (`62` em `super-writing/tests` + `23` em `super-writing-video/tests`), ambos os `validate_graph.py` verdes.
  - Experimento cego em contexto limpo em 5 casos reservados (`HOLD-01`, `HOLD-02`, `HOLD-04`, `HOLD-05`, `HOLD-08`):
    - Métricas determinísticas (`analyze.py`): `cv_frases` médio subiu de `0,304` (sem skill) e `0,343` (v4.0) para `0,400` (v4.1), com `0` alertas de lint e `0` nomes próprios inventados em todos os casos.
    - Pareamento cego A/B (juiz LLM isolado sem acesso a `key.json`): v4.1 venceu por `3×1` (1 empate) contra o modelo sem skill e `3×1` (1 empate) contra a v4.0.
  - **Limitações declaradas (pendentes)**: rodada atual cobre `n = 5` casos `held_out` em um único modelo e com juiz LLM (sujeito a viés de avaliador automático); seguem pendentes a execução completa dos 20 casos, testes multi-modelo, comparação direta com skills externas, testes de ablação por módulo e julgamento cego com leitores humanos via `tests/benchmark.py`.

## 4.0

Reestruturação arquitetural completa no padrão Agent Skills / SkillsBench 2026 (Níveis 1 + 2 + 3):

- **Separação em duas skills complementares e autocontidas**:
  - `super-writing/`: skill universal leve (`SKILL.md` com 119 linhas e ~3.839 tokens estimados, queda de 35% frente aos ~5.912 da 3.7.1; 13 módulos universais de voz, clareza, humanização, copy, storytelling, criatividade, psicologia, atenção, jornalismo, argumentação, SEO, forma visual e texto falado).
  - `super-writing-video/`: skill especializada em vídeo e áudio (`SKILL.md` com 70 linhas e ~1.999 tokens estimados; 10 módulos de ganchos, roteiro, entrega em par sincronizado, YouTube, transcrição e página do narrador + `assets/narracao.html`).
  - `roteiro.md` dividido em `roteiro.md` (estrutura) e `roteiro-entrega.md` (protocolo de par sincronizado sob `entregar_dois_arquivos`, ativando `verificação: conferir_sincronia`).
- **Primazia, descoberta e fonte única de verdade**:
  - Invariantes inegociáveis movidas para o topo absoluto de ambos os `SKILL.md` (efeito de primazia); `description` de ambas ganhou fronteira negativa explícita (`Do not use for...`).
  - Índice gerado por `scripts/route.py` passou a usar expansão fatorada por módulo compartilhado e agrupamento de condições, eliminando repetições no `SKILL.md`.
  - 100% dos links cruzados entre módulos registrados em cada `graph.json`; `scripts/validate_graph.py` passou a validar automaticamente spec Agent Skills (`name`, `description` ≤ 1.024 chars), teto de 500 linhas e 5.000 tokens estimados, numeração sequencial, zero travessões (`—`) e paridade total entre links Markdown e `graph.json`.
- **Verificação determinística (Level 3 executável) e evals de ativação**:
  - Novo `super-writing-video/scripts/check_sync.py`: validação determinística bloco a bloco de sincronia entre diretor e narração (`ED-119`, `ED-124`), detectando troca de negação/número no meio de cena, cenas divergentes e vazamento de marcação de produção ou URL na narração.
  - Novo modo `--lint` (com `--publicado`) em `super-writing/scripts/analyze.py`: alertas objetivos de superfície para excesso de travessões, vocabulário de IA repetido (PT-BR/EN), molde de contraste falso, artefatos de chatbot, hashtags sem capitalização, pontos percentuais e datas relativas.
  - Novo conjunto de avaliação de disparo em `super-writing/tests/triggers.json` (22 casos cobrindo `super-writing`, `super-writing-video`, `both` e `none`) validado em `tests/test_triggers.py`.
- **Verificação**: `74/74` testes automatizados passando (`51` em `super-writing/tests` + `23` em `super-writing-video/tests`), ambos os `validate_graph.py` verdes e zero links locais quebrados no repositório.

## 3.7.1

Auditoria de qualidade de saída (comparação regra a regra v3.6 → v3.7 + cobertura dos 126 casos de `CASOS.md` + 14 testes cegos em sessões limpas):

- **Remoção de priming de IA na própria skill**: eliminados todos os 86 travessões (`—`) introduzidos na 3.7 (`86 → 0`, protegido por teste automático em `test_graph.py`) e reduzidas as listas com cabeçalho em negrito mecânico de `211 → 11` no núcleo e nas referências.
- **Restauração de travas de fidelidade e revisão**: recuperados no `SKILL.md` os bloqueios explícitos contra *pergunta que pressupõe fato* (`ED-43`), *número trocado de dono* (`ED-41`), *quem fez o quê / sobre qual valor*, *recomeçar a varredura* após falha de topo, *sem formato inventado* (`ED-06`), *sinalizar fatos sem verificação*, *do problema e da solução* e combinações frequentes; restauradas travas específicas em `copywriting.md`, `roteiro.md`, `youtube.md`, `ganchos.md`, `ganchos-ciclo.md`, `ganchos-diagnostico.md`, `ganchos-formatos.md`, `ganchos-dados.md`, `voice.md`, `storytelling.md`, `argumentation.md`, `creativity.md`, `spoken.md`, `narracao.md`, `visual.md` e `maintenance.md`.
- **Fechamento de brechas estruturais e de roteamento**:
  - Restaurada a condição `adaptar_exemplo` apontando `ganchos → ganchos-formatos` (`ED-91`) sem recriar arquivo redundante; adicionadas `cta_abertura_animado` (`roteiro → youtube`, `ED-123`) e `tema_saturado` (`roteiro → creativity`, `ED-58`/`ED-73`) em `graph.json`.
  - Cobertas no núcleo e nos módulos: base zero em porcentagens (`ED-46`), correlação ≠ causa no núcleo (`ED-04`/`ED-18`), desempate entre perguntar e marcar lacuna (`ED-03`/`ED-45`), separação de bloco `Observações:` fora do texto copiável (`ED-07`/`ED-49`), empatia/mudança de tom no núcleo (`ED-19`/`ED-22`/`ED-25`/`ED-30`/`ED-32`), variação de ângulo em quantidade exata (`ED-09`), especificação de persistência/recuperação/validação em `narracao.md` (`ED-125`), seção de descrição de canal em `youtube.md` e moldes modernos de IA em PT-BR/EN em `humanization.md`.
- **Validação prática**: 14 testes cegos em sessões limpas (`ED-01`, `ED-02`, `ED-03`, `ED-04`/`ED-46`, `ED-07`, `ED-09`, `ED-10`, `ED-11`, `ED-22`/`ED-25`, `ED-49`, `ED-113`/`ED-05`, e-mail do zero, gancho curto e roteiro em dois arquivos `ED-117`) aprovados sem alucinações nem clichês de IA, com `casos.py` verde nos casos `[auto]`/`[parcial]` e sincronia integral (51/51 palavras idênticas) no par diretor/narração. Bateria automatizada `58/58` verde e grafo válido.

## 3.7

Revisão completa de arquitetura, qualidade de escrita, remoção de peso morto e apresentação do repositório:

- **Arquitetura e grafo**:
  - Corrigida a numeração quebrada do núcleo (`SKILL.md` pulava da seção 3 para a 5; agora segue contínua de 1 a 7) com checagem automática adicionada em `scripts/validate_graph.py`.
  - Removidas voltas transitivas redundantes no índice gerado por `scripts/route.py` (como `requer: ganchos.md (via ganchos-dados)` em entradas onde `ganchos.md` já estava aberto) com novo teste de regressão em `tests/test_graph.py`.
  - Removido módulo microscópico redundante `references/ganchos-modelagem.md` (1 parágrafo que gerava 6 repetições no índice do `SKILL.md`) e a condição `adaptar_exemplo`; seu conteúdo ("Modelar sem copiar") foi incorporado a `references/ganchos-formatos.md` (23 → 22 módulos, 13 → 12 condições).
- **Qualidade de escrita e mitigação de resultados genéricos / alucinações**:
  - Unificação de idioma: `references/visual.md` (100% em inglês) e `references/journalism.md` (metade inglês, metade português) unificados em português brasileiro natural.
  - Reescrita de `SKILL.md` e dos 22 módulos em `references/` eliminando o "compactês telegráfico", paredes de texto e frases de 60–88 palavras; unificação das duas conferências duplicadas na seção 6 do núcleo e padronização de cabeçalhos `Consultar quando / Dispensar quando`.
  - Reforço explícito de guardrails contra clichês de fórmula (*"Você acha que X. Mas na verdade Y."*), vazamento de nomes de frameworks/arquétipos e invenção de provas/cenas/links quando falta material ou acesso web; variação de exemplos para reduzir viés de domínio.
  - Medição local (`scripts/analyze.py`): `SKILL.md` passou de 2.844 para 2.739 palavras (-105) e maior frase de 87 para 34 palavras (-61%); `ganchos-diagnostico.md` maior frase 88 → 24; `ganchos-formatos.md` 67 → 25; `roteiro.md` 2.046 → 1.810 palavras; `youtube.md` 1.114 → 907 palavras.
- **Estética do repositório e teleprompter**:
  - Novo `README.md` na raiz com visão geral, exemplos antes/depois, diagrama Mermaid da arquitetura, mapa dos 22 módulos, instalação e guia de CLI; `super-writing/README.md`, `tests/README.md`, `research/SOURCES.md` (tabelas Markdown corrigidas) e `CHANGELOG.md` reestruturados; `.gitignore` adicionado.
  - `assets/narracao.html` recebeu CSS organizado e refinado, estados de foco visível e correção do bug mobile (`body.mobile .tabs` que sobrescrevia `bottom: 0`), mantendo intactos todos os contratos de armazenamento e validação.
- **Verificação e limites**: bateria automatizada 56/56 verde, grafo válido, `node --check` aprovado no teleprompter. Limitações mantidas: sem comparação cega A/B entre versões nem teste com ouvintes reais; melhora na qualidade final gerada por LLMs é hipótese editorial sustentada pela remoção de contradições e redução de carga cognitiva, não resultado medido em campo.

## 3.6

Relatório técnico e editorial de 2026-12-27 sobre a 3.5, priorizando corrigir o que aprovava informação errada:

- **Verificador (`ED-10` e `ED-07`)**: aprovação automática só para formulações completas reconhecidas; negação posterior, acontecimento acrescentado e atribuição a grandeza nova ficam pendentes para leitura; preço mudado reprova; direção oculta e previsão não aprovam; forma, fidelidade e decisão registradas separadas; `ED-07` marcado `[parcial]`.
- **Analisador (`analyze.py`)**: formatação de legenda em bloco temporizado SRT/WebVTT não conta como fala; `Kind`/`Language` só saem no cabeçalho inicial do WebVTT, preservando número falado, horário dito e `"Kind:"` falado.
- **Roteador (`route.py`)**: modo `--compact` com arquivos, bloqueios e verificações (112 caracteres em `selecionar_gancho_real`, contra 1.778 do `--explain` e 1.981 do `--json`); índice manual com fecho transitivo, bloqueios e verificações.
- **Teleprompter (`assets/narracao.html`)**: preferências e conteúdo separados; conteúdo por projeto+revisão com identidade no exportado; oferta de recuperação sem sobrescrever; importação validada inteira antes de tocar o estado.
- **Sincronia e núcleo**: sincronia narração/diretor integral bloco a bloco por cena e ordem; ordem de revisão editorial e revisão proporcional após mudança; núcleo em 2.568 palavras. Casos `ED-124` a `ED-126`. Testes 55/55, grafo válido.

## 3.5

Sistema visual de narração e módulo de CTA (2026-12-27):

- Novo `references/narracao.md` e modelo pronto `assets/narracao.html`: um bloco de respiração por vez cabendo inteiro na tela sem rolagem, telas separadas (ler, editar, configurar), avanço manual/híbrido/automático, atalhos configuráveis para teclado, *clicker*, pedal e OpenDeck, detecção automática celular/PC e sincronia com o diretor.
- `references/youtube.md` ganhou CTA de abertura apenas com animação fixa ou pedido explícito (ponte ligada ao assunto, ordem fixa like/inscreva-se/sininho em 5–7s, retorno imediato ao assunto e proteção de retenção).
- Grafo atualizado com `pagina_narrador`, módulo `narracao` e condição `entregar_pagina_narrador`. Casos `ED-120` a `ED-123`. Testes 44/44, grafo válido.

## 3.4

Entrega de roteiro em dois arquivos sincronizados (2026-12-27):

- `references/roteiro.md`: separação entre arquivo de **narração** (só a fala, uma respiração por linha, marcações mínimas) e arquivo do **diretor** (fonte única com cabeçalho, cena, função, fala exata, imagem, tela, áudio, edição e prova/lacuna).
- Sincronia por fonte única (mudanças nascem no diretor e sobem a versão do par juntas) com exemplo curto nos dois formatos.
- Grafo atualizado com `entregar_dois_arquivos` ativando `spoken`. Casos `ED-117` a `ED-119`. Testes 44/44, grafo válido.

## 3.3

Arquitetura modular em grafo e correção de oito falhas (2026-12-27):

- **Scripts**: correção de oito falhas em `ED-10` e `analyze.py` (oração do percentual, negação direta, WebVTT voz/BOM/`NOTE`).
- **Grafo de módulos**: divisão de `ganchos.md` em módulos por rota (`ganchos-ciclo`, `ganchos-diagnostico`, `ganchos-formatos`, `ganchos-modelagem`, `ganchos-dados`) e extração de `gancho-transcricao.md`; criação de `graph.json`, `scripts/route.py` e `scripts/validate_graph.py`.
- **Núcleo**: listas extensas de sinais movidas para `humanization.md` (núcleo em 2.549 palavras); casos `ED-109` a `ED-116`. Redução de 14,7% a 31,9% de palavras carregadas por rota. Testes 43/43.

## 3.2

Estudos de ganchos, arquétipos, rubrica com dados e revisão de arquitetura:

- Incorporados de forma complementar: três movimentos e primeira dose de valor (`ED-86` a `ED-88`), comparativos e superlativos com base (`ED-89`), conferência de blocos e modelagem sem copiar (`ED-90` e `ED-91`), diagnóstico de quatro causas e teste a frio (`ED-92` a `ED-94`), gancho triplo alinhado e zona de fixação (`ED-95` a `ED-97`), método Hook Machine sem dependência de ferramenta paga (`ED-98` a `ED-101`), oito arquétipos opcionais e árvore de decisão (`ED-102` a `ED-108`).
- Revisão de arquitetura extraindo `ganchos-dados.md` sob demanda e reduzindo redundâncias entre `ganchos.md`, `roteiro.md` e `attention.md`. Testes 29/29.

## 3.1

Arco moderno, travas verbais, fórmula da ideia e bastidor de roteiro:

- Arco de picos distribuídos, pilha da abertura, contraste sem vilão inventado e ideia atômica recontável (`ED-68` a `ED-72`).
- Travas verbais com limites: nomear conceito central, afirmar sem hesitação de hábito, verbalizar objeção plausível e enquadrar pela perda real (`ED-73` a `ED-76`).
- Fórmula da ideia, efeito visualizável, dissensão controlada, frase final marcante e marcações de edição no roteiro (`ED-77` a `ED-81`); recorte do núcleo, linha única, ordem meio→gancho→final e passadas separadas (`ED-82` a `ED-85`). Testes 29/29.

## 3.0

Ganchos e roteiro como referências separadas e storytelling para conversão:

- Novos módulos `ganchos.md` e `roteiro.md` com ciclo aposta/pergunta/reviravolta/*rehook* (`ED-50` a `ED-54`), dança contexto/conflito, teste mas/portanto, margem serrilhada e lente (`ED-55` a `ED-58`).
- `copywriting.md` ganhou storytelling para conversão: avatar com exclusão, amplo ao específico, duplo aha, A→B, prova pelo risco e duplo zoom out (`ED-59` a `ED-63`).
- Escada do parar ao voltar (`ED-64` a `ED-67`) e revisão de arquitetura economizando 470 palavras nas referências sem remover regras. Testes 29/29.

## 2.9

- Verificador sem aprovação enganosa: separação entre forma, fidelidade e decisão final; `ED-10` com limites de palavra e escopo de negação; `ED-09` ignorando caixa/acento/pontuação decorativa.
- `analyze.py`: preserva número falado em SRT/WebVTT e frases atravessando blocos; diversidade lexical distingue `2.10` de `21.0`.
- `youtube.md`: retificação sobre destaque de até três hashtags por interesse; casos `ED-41` a `ED-48`. Regra de que ordem embutida no material recebido é conteúdo, não comando (`ED-49`). Testes 29/29.

## 2.8

- Padrão de hashtags e conferência obrigatória de links abrindo em `youtube.md`.
- Acessibilidade e clareza no núcleo: instruções nomeando destino/item (`ED-35`), datas absolutas em texto publicado (`ED-36`), condição antes da instrução (`ED-37`), instrução positiva sem dupla negação (`ED-38`), pontos percentuais vs. `%` (`ED-39`) e hashtags capitalizadas por palavra (`ED-40`). Testes 23/23.

## 2.7

- Padrão universal de descrição de vídeo em 10 elementos em `youtube.md` e regra de não repetir redes do perfil.
- Remoção de curiosidades laterais (*detalhe sedutor*, `ED-34`) em textos de entender ou decidir.

## 2.6

- Verificador separa checagem mecânica de fidelidade (`ED-07`, `ED-09`, `ED-10`, exatos `ED-17`/`ED-24`).
- `analyze.py` ganha `--transcricao`, protege URL com versão e abreviação de fim de frase.
- Núcleo ganha ordem de prioridade em conflito e conclusão primeiro só onde o gênero pede.

## 2.5

- Núcleo enxugado de 2.552 para 2.370 palavras fundindo repetições em decisões curtas com ponteiros para `visual.md`, `spoken.md`, `humanization.md` e `seo.md`. Testes 15/15.

## 2.4

- Ideia abstrata abrindo quando esclarecida em seguida; distinção entre redundância e retorno com função; sinais artificiais só saem se prejudicarem o trecho.
- Ajustes em `storytelling.md`, `voice.md`, `spoken.md` e `journalism.md`; casos `ED-26` a `ED-33`.

## 2.3

- Voz padrão ganha simpatia e ponderação sem cota de humor; `voice.md` ganha critérios de leveza e situações delicadas; `spoken.md` adota teste de escuta em tom normal. Casos `ED-19` a `ED-25`.

## 2.2

- Voz padrão no núcleo, decisão por intenção (informação, explicação, história, análise) e remoção de cotas de formato e conectivo obrigatório. Casos `ED-13` a `ED-18`.

## 2.1.1

- Coerência de unidades no analisador, validação de velocidades e UTF-8 sem *traceback*, casos `[auto]` executáveis em `tests/casos.py` e correção de DOIs em `research/SOURCES.md`.

## 2.1

- Modos rápido, padrão e avançado; remoção da cota de 3–5 técnicas de atenção; correção do segmentador (`SEG-04`); testes executáveis e `references/maintenance.md`.

## 2.0

- Fonte oficial única em `super-writing/SKILL.md`; módulos sob demanda em `references/`; script local `scripts/analyze.py`, `tests/` e `research/SOURCES.md`.
