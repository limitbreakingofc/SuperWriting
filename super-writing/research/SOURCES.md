# Fontes

Documentação de skill: Anthropic, Agent Skills e progressive disclosure (metadata, corpo, references sob demanda, um nível de profundidade, corpo abaixo de 500 linhas). OpenAI Codex, AGENTS.md e skills. Google, Gemini Gems e skills.

Escrita e leitura: Nielsen Norman Group, varredura em tela. Plain language: frase média curta, uma ideia por frase, voz ativa (guias GOV.UK, US Plain Writing Act, Style Manual australiano). Dyson e Haselgrove (2001), comprimento de linha. Rello, Pielot e Marcos (2016), tamanho de fonte e entrelinha.

Atenção: Oppenheimer (2006) fluência; Loewenstein (1994) lacuna; Zeigarnik (1927); Murdock (1962) primazia/recência; Kahneman e outros (1993) pico/fim; von Restorff (1933) isolamento; Cowan (2001) memória de trabalho; Paivio (1971) concretude; Green e Brock (2000) transporte narrativo; Craik e Lockhart (1972) níveis de processamento; Sweller, carga cognitiva; Hasson e outros, acoplamento neural em narrativa.

Prática profissional, não ciência: Schwartz, Ogilvy, Hopkins, Caples, Halbert em copywriting. Efeito de laboratório não garante clique, retenção ou venda.

## Tabela de alegações

alegação | arquivo | tipo | autor e ano | título | URL/DOI | resultado | limite | decisão
Varredura em tela, olho no início das linhas | visual.md | prática pesquisada | Nielsen Norman Group | How Users Read on the Web | nngroup.com | leitura em F, varredura antes de leitura | estudo de tela, não de papel | palavra importante na frente
Linha de 45-75 caracteres | visual.md | estudo | Dyson e Haselgrove, 2001 | The influence of reading speed and line length | DOI 10.1006/ijhc.2001.0458 (editora: sciencedirect.com/science/article/pii/S1071581901904586) | 55 caracteres, melhor compreensão | contexto de tela da época | faixa, não regra rígida
Fonte maior e entrelinha | visual.md | estudo | Rello, Pielot e Marcos, 2016 | Make It Big! | DOI 10.1145/2858036.2858204 (pielot.org/pubs/Rello2016-Fontsize.pdf) | fonte maior ajuda, entrelinha extrema prejudica | participantes e telas específicos | entrelinha perto de 1,5 onde der
Lacuna de informação | psychology.md | teoria | Loewenstein, 1994 | The psychology of curiosity | DOI 10.1037/0033-2909.116.1.75 | curiosidade nasce de peça faltando | não garante clique | lacuna específica, entrega no mesmo texto
Complexidade derruba julgamento do autor | psychology.md | estudo | Oppenheimer, 2006 | Consequences of erudite vernacular | DOI 10.1002/acp.1178 | texto desnecessariamente complexo faz o autor parecer menos inteligente | não mede verdade percebida; não sustentar 'frase fácil parece mais verdadeira' com ele | forma invisível
Progressive disclosure de skill | SKILL.md | documentação de produto | Anthropic | Agent Skills | docs.claude.com | metadata, corpo, references sob demanda | regra da plataforma, muda com o tempo | núcleo enxuto, módulo sob demanda
Regra de plataforma de vídeo | youtube.md | documentação de produto | YouTube | Ajuda do YouTube | support.google.com/youtube | conferir antes de afirmar | muda sem aviso | nunca afirmar de memória
Copywriting clássico | copywriting.md | prática profissional | Schwartz; Ogilvy; Caples | Breakthrough Advertising; Ogilvy on Advertising | sem DOI | consciência e headline decidem abertura | prática, não ciência | opção de raciocínio, não molde
Detalhe sedutor | psychology.md | meta-análise | Sundararajan e Adesope, 2020 | Keep it coherent: A meta-analysis of the seductive details effect | DOI 10.1007/s10648-020-09522-4 | detalhe interessante mas irrelevante piora retenção e transferência | material de aprender; efeito menor em revisão de 2026 (50 estudos, g = -0,16) | curiosidade lateral sai de texto de entender ou decidir; detalhe que é o ponto fica
Instrução nomeia o item | visual.md | norma de acessibilidade | W3C WAI, WCAG 2.2 critério 1.3.3 | Sensory Characteristics | w3c.github.io/wcag/understanding/sensory-characteristics.html | instrução não depende só de forma, cor, tamanho, posição ou som; pista sensorial pode acompanhar o nome | critério pensado para controles em tela; "abaixo" vale quando a ordem de leitura confirma | link e instrução nomeiam destino ou item; cor/posição só como ajuda

Data relativa apodrece | SKILL.md seção 2 | manual de redação jornalística | UFCSPA, 4ª revisão jul/2025 | Manual de Redação | ufcspa.edu.br/documentos/ascom/Ascom_-_Manual_de_Redao_2025.pdf | não usar hoje, ontem ou amanhã; página fica indefinidamente no ar e o leitor não descobre a qual hoje o autor se refere | manual de notícia institucional; conversa do momento e sequência narrada ficam fora | texto publicado ou gravado usa dia e mês; relativo natural preservado onde a âncora é o momento ou a narrativa
Condição antes da instrução | SKILL.md seção 2 | guia de estilo oficial | Google, consultado em 2026-12-27 | Google developer documentation style guide, Highlights e Write for a global audience | developers.google.cn/style/highlights e developers.google.cn/style/translation | mencionar a circunstância antes da instrução; condições antes das instruções, não depois | guia de documentação técnica; vale para instrução, não força ordem em narrativa | condição que limita a ação vem antes dela, para quem não se aplica pular o passo
Negação custa processamento | SKILL.md seção 2 | guia oficial e estudo de psicolinguística | Digital.gov, consultado em 2026-12-27; Albu, Tsaregorodtseva e Kaup, 2021 | Plain language, Style: Use positive language; Contrary to Expectations, Journal of Psycholinguistic Research 50, 1215-1242 | digital.gov/guides/plain-language/writing/style e DOI 10.1007/s10936-021-09799-8 | escrever negativamente dificulta entender; dupla negação e exceção da exceção podem inverter o sentido; negação fora de contexto tem custo de processamento, que cai quando negar uma expectativa é o ponto | guia de texto de serviço e experimentos de leitura; proibição e negação de expectativa continuam legítimas | instrução diz o que fazer; negação só quando proibir ou negar expectativa é o ponto, sem dupla negação
Ponto percentual não é variação percentual | SKILL.md seção 2 | guia oficial de estatística | Office for National Statistics, consultado em 2026-12-27 | Percentages and percentage points, Content style guide | service-manual.ons.gov.uk/content/numbers/percentages | ponto percentual é a diferença entre porcentagens: 10% caindo 1 ponto vira 9%; caindo 1% vira 9,9% | guia de publicação estatística; variação relativa continua válida quando nomeada e com o valor inicial | diferença entre taxas em pontos percentuais com os dois valores; % só para variação sobre o valor inicial

Hashtag capitalizada palavra a palavra | SKILL.md seção 2 e youtube.md | guia de acessibilidade em rede social | RNIB, publicado em 2020-10-13 e atualizado em 2026-11-13, consultado em 2026-12-27 | Making your social media accessible | charitycomms.org.uk/making-your-social-media-accessible/ | capitalizar a primeira letra de cada palavra faz o leitor de tela ler as palavras da hashtag corretamente e facilita a leitura de todo mundo; hashtag no fim não quebra o fluxo | guia de publicação em rede social; hashtag de uma palavra ou nome próprio já capitalizado não muda | hashtag capitaliza cada palavra e fica na última linha

Hashtags junto ao título | youtube.md | documentação oficial de plataforma | YouTube, consultado em 2026-12-27 | Ajuda do YouTube, hashtags | support.google.com/youtube/answer/6390658?hl=pt-BR | a plataforma pode destacar até três hashtags selecionadas por interesse; ordem de digitação não garante a escolha; acima de sessenta, ignora todas | regra da plataforma, muda sem aviso | padrão de quatro é preferência editorial do canal, não exigência; retifica a afirmação da 2.8 de que as três primeiras aparecem junto ao título
Descrição de vídeo | youtube.md | documentação oficial de plataforma | YouTube, consultado em 2026-12-27 | Ajuda do YouTube, descrições | support.google.com/youtube/answer/12948449?hl=pt-BR | primeiras linhas descrevem o vídeo; descrição única por vídeo | documentação não sustenta garantia de visualização, alcance ou resposta | ordem dos elementos é preferência editorial testável, sem garantia

Ordem dentro do material é conteúdo | SKILL.md, conflito entre orientações | documentação oficial de IA | Anthropic, consultado em 2026-12-27 | Prompting best practices | platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices | separar instruções, contexto, exemplos e entrada reduz interpretação errada; exemplo em tag própria se distingue de instrução | documentação de prompt, não garantia contra injeção; delimitar não é fronteira de segurança | quem manda é quem encomendou o texto; ordem embutida no material é conteúdo a tratar, instrução ao leitor final e fala de personagem ficam
Ciclo aposta, pergunta, reviravolta e rehook | ganchos.md e roteiro.md | prática profissional em vídeo, material fornecido pelo usuário em 2026-12-27 | Kallaway, A neurociência da narrativa viciante | youtu.be/KyC8r-zitVE | previsão aberta prende; aposta com consequência e prazo multiplica; pergunta concreta força previsão; reviravolta quebra a previsão com sentido em retrospecto; rehook antes de fechar o ciclo | divulgação de criador, não evidência primária; dopamina na antecipação é simplificação e não vira promessa de retenção | ciclo como prática editorial testável, com teste da previsão formulável e prazo só real

Pendente de verificação primária nesta revisão: replicações recentes de
Zeigarnik e pico/fim. Decisão editorial até lá: usar como hipótese de
organização, nunca como promessa de memória ou retenção.

## Voz própria, referências de desenvolvimento (2026-12-27)

Limitação declarada: nesta revisão foram consultadas as páginas de
apresentação das editoras e acervos indicadas nas instruções, não os textos
integrais das obras. Decisões extraídas são de orientação editorial, sem
cópia de frase, tique ou bordão, e os nomes não entram na skill em uso.

- Paulo Coelho, O Alquimista (Companhia das Letras): objetivo imaginável
  levando a ideia ampla; experimentar desejo e escolha primeiro, sem
  transformar todo fim em conselho de vida.
- Clarice Lispector, A descoberta do mundo (IMS): crônica de jornal,
  coisa corriqueira abrindo pergunta íntima; detalhe que faz reconhecer a
  emoção sem explicar o que sentir.
- Luis Fernando Verissimo, Comédias para se ler na escola: ritmo de
  conversa e implícito; resposta revela mais que adjetivo; graça que
  precisa de explicação, reconsiderar.
- Eliane Brum, A vida que ninguém vê: reportagem e crônica; detalhe
  apurado mostrando como o fato afeta uma vida; gesto e fala só se
  estiverem na fonte.
- Manual de Comunicação do Senado, linguagem simples e qualidade da
  informação; INPI, testes com usuários: informação de serviço primeiro,
  compreensão medida com leitor real quando houver.

## Estudo "como escrever para quem está ouvindo pela primeira vez" (2026-12-27)

Material de desenvolvimento fornecido pelo usuário
(SuperWriting_Estudo_e_Instrucoes_5), base 2.3. As leituras são do estudo,
não consulta própria desta revisão: aberturas de O Alquimista (Paulo
Coelho) e Torto arado (Itamar Vieira Junior), crônicas de Clarice
Lispector, Luis Fernando Verissimo e Rubem Braga, reportagem e coluna de
Eliane Brum, jornalismo cultural da Pesquisa FAPESP, transcrição da Rádio
Senado, comunicado da Prefeitura de São Paulo, informe ANCINE 2024,
manuais do Senado e do INPI e dissertação da PUC-Rio sobre linguagem
simples (42 adultos com pós-graduação; 9,0 contra 10,5 acertos em 12 na
primeira leitura de texto de serviço). Limites declarados pelo estudo:
conclusões editoriais são interpretações de trechos, não medem gosto do
público; a dissertação mediu leitura de texto de serviço, não humor,
narração, retenção nem esta skill. Decisões extraídas sem copiar frase,
tique ou bordão; nomes de autores fora da skill em uso. Avaliação com
ouvintes reais pendente.
| Dança contexto/conflito, mas/portanto, ritmo e margem, fim primeiro e loop, lente, gancho indicativo e visual | storytelling.md, spoken.md, roteiro.md, creativity.md, ganchos.md | prática profissional em vídeo, material fornecido pelo usuário em 2026-12-27 | Kallaway, Como se tornar um mestre na arte de contar histórias | youtu.be/t5Z-Q1bg1tU | contexto situa e conflito move; batida liga por mas/portanto; variar comprimento de frase; escrever a última frase primeiro; tema coberto pede lente; gancho pode indicar assunto e ser visual | divulgação de criador, não evidência primária; técnicas de retenção não garantem permanência | testes operacionais (mas/portanto, margem serrilhada, lente numa frase), sem forçar crônica nem explicação direta |
| Storytelling para conversão: avatar, amplo ao específico, duplo aha, A para B, prova pelo risco, duplo zoom out | copywriting.md | prática profissional em vídeo, material fornecido pelo usuário em 2026-12-27 | Kallaway, How to Become A Master Storyteller | youtu.be/W--tE9w_N_A | história orientada a conversão enquadra avatar e exclusão, desce do contexto ao princípio, entrega insights antes da chamada e reduz risco percebido com tipos distintos de prova | divulgação de criador, não evidência primária; nenhuma sequência garante venda e resultado de caso não é promessa | prática editorial testável, prova só real e verificável, lacuna declarada quando falta material |
| Escada do parar ao voltar: assinatura visual que satura, clareza na antecipação, validação acima da previsão, afeto e fonte contínua como acúmulo | ganchos.md | prática profissional em vídeo, material fornecido pelo usuário em 2026-12-27 | Kallaway, How to Become a Storytelling Genius (Dopamine Ladders) | youtu.be/jtmstMt4WLc | seis níveis do parar o dedo ao virar fonte procurada pelo nome; padrão visual copiado satura; antecipação exige clareza; fechar loop acima da previsão credita quem entrega; confiança transfere entre peças | divulgação de criador, não evidência primária; escada é modelo prático, dopamina não é botão e nenhum nível garante permanência, retorno ou venda | diagnóstico por degrau que quebrou, sem reter solução nem fabricar intimidade |
