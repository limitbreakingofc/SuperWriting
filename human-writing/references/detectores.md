# Detectores de IA: sinal procurado e correção legítima

Consultar quando o pedido mencionar detector, "cara de IA" ou medo de acusação. Objetivo: entender o que cada mecanismo procura no texto para remover a característica de IA de verdade. Nunca otimizar para score, nunca prometer "indetectável" nem aprovação em detector, nunca degradar o texto: erro plantado, sinônimo raro por raridade, gíria forçada, fragmento por cota e truque tipográfico são proibidos — pioram o texto e nem funcionam de forma confiável.

Princípio: detector não observa autoria. Ele infere de previsibilidade, regularidade e semelhança com distribuições conhecidas. Por isso erra nos dois sentidos: acusa humano formal, simples ou de não-nativo, e deixa passar IA editada. A correção é sempre a mesma família: especificidade, intenção, voz e ritmo autorais, com fato preservado.

## Mapa: mecanismo → sinal no texto → correção

| Mecanismo | Sinal que procura no texto | Correção na escrita |
|---|---|---|
| Perplexidade | Palavra que o modelo esperava: colocação óbvia, transição formulaica ("além disso", "é importante ressaltar"), substantivo genérico | Conteúdo específico: nome, número, exemplo, detalhe observável, verbo exato. Nunca sinônimo raro sem precisão |
| Burstiness | Ritmo uniforme: frases médias em sequência, parágrafos do mesmo tamanho, aberturas repetidas | Ritmo funcional: frase curta na virada, longa na explicação, quebra quando a ideia muda. Sem picotar por cota |
| Log-rank / GLTR | Sempre a palavra mais provável (top-10 do modelo); ausência de escolha lexical própria | Termo preciso em vez de hiperônimo, expressão do autor, substantivo concreto. Sem roleta de sinônimos |
| DetectGPT (curvatura) | Texto em máximo local do modelo: qualquer reescrita pequena piora a log-probabilidade; polimento genérico sem atrito | Posição do autor, ressalva real, detalhe de quem pesquisou/viveu, estrutura argumentativa própria |
| Fast-DetectGPT | Token a token, a escolha estatisticamente favorita dado o contexto | Reescrever trecho-padrão a partir da intenção: ênfase, concessão, ironia, precisão do autor |
| Binoculars | Previsibilidade relativa ao tema (perplexidade ÷ cross-perplexidade); trocar assunto não muda | Só conteúdo e voz genuinamente autorais mudam o sinal; vocabulário superficial não adianta |
| Classificador treinado (Pangram, GPTZero, Turnitin, Copyleaks, Originality, Sapling, ZeroGPT) | Diferença distributiva aprendida entre corpus humano e de LLM, por janela/trecho; genericidade, simetria, transição inflada, conclusão-resumo | Revisão do documento inteiro: especificidade legítima, coerência argumentativa, cortar abstração sem referente e paralelismo decorativo. Troca local de sinônimo cria inconsistência |
| Watermark (Kirchenbauer, SynthID-Text, textGrain) | Correlação estatística inserida na geração com chave secreta; não é estilo e não aparece na leitura | Nenhuma correção de escrita apaga nem deve prometer apagar. Sinal prova geração por aquele sistema, não mede contribuição humana; ausência não prova autoria humana. Proveniência honesta e declaração quando o contexto exige |
| Estilometria | Palavras funcionais, pontuação, sintaxe e ritmo comparados a autor de referência | Consistência com a voz real do autor (amostra autorizada); não imitar terceiro nem forjar fingerprint |

## O que cada família ensina

**Estatísticos (perplexidade, burstiness, log-rank, curvatura, Binoculars)** medem previsibilidade para um modelo substituto. Texto humano formal, técnico, simples ou de não-nativo pode ser previsível; IA editada pode deixar de ser. Teste útil: cada parágrafo tem dado, nome, exemplo ou detalhe que um modelo genérico não produziria sozinho? Se não, o problema é conteúdo, não estilo.

**Classificadores treinados** aprendem representação, não lista de palavras proibidas. Pangram é o mais forte documentado (hard negative mining com synthetic mirrors: espelha documento humano em IA de mesmo tema/tamanho/estilo e retreina nos falsos positivos). Turnitin pontua por frase em janelas e reporta percentual de frases acima do limiar, com piso prático de 20% e asterisco abaixo disso. Número de marketing sem limiar, comprimento, gênero, idioma e versão não é medida comparável; baixar falso positivo sobe falso negativo.

**Watermark** é outra pergunta: "há sinal deste provedor?", não "parece IA?". Depende de entropia: onde a continuação é obrigatória (código, fórmula, nome, citação), há pouca liberdade para marcar. Edição leve preserva parte do sinal; reescrita forte e tradução diluem. Skill de escrita não remove watermark nem promete isso.

**Estilometria** responde "com qual autor de referência se parece?", exige corpus confiável do mesmo gênero/idioma e texto longo; texto curto é ruidoso. Uso legítimo aqui: manter a voz do próprio autor, com consentimento.

## Falso positivo: onde a skill protege

- **Não-nativo (ESL)**: Liang et al. (2023) mediram 61,22% de falso positivo médio em 7 detectores sobre redações TOEFL humanas; vocabulário restrito e sintaxe segura leem como baixa perplexidade. Não forçar idiomatismo nativo nem simplificar até o previsível: clareza e precisão na voz da pessoa.
- **Formal/técnico/jurídico**: previsibilidade é virtude do gênero. Manter registro, terminologia e estrutura; remover só inflação retórica dentro do registro. Informalizar destrói adequação.
- **Texto curto, misto, traduzido, muito editado**: fora da distribuição de treino; nenhum detector sustenta sozinho acusação nem promessa.
- **Escala**: mesmo 1% de falso positivo são 100 pessoas em 10.000 textos humanos. Score é triagem para conversa, nunca prova; evidência de processo (rascunho, histórico, fontes) vale mais.

## Regras duras desta skill

1. Detector-aware, nunca detector-optimized: conhecer o limite da ferramenta sem escrever para enganá-la.
2. Invariantes antes de estilo: número, data, nome, citação, termo técnico, negação, quantificador, grau de certeza e atribuição conferidos ao final. Humanização que altera isso falhou, mesmo que "passe".
3. Especificidade em vez de ruído; nunca inventar detalhe, experiência ou erro para parecer humano.
4. Variação nasce do pensamento, não de cota de burstiness ou perplexidade.
5. Autoria mista é o caso normal: melhorar o texto do autor sem fingir processo; em contexto avaliativo, transparência conforme a regra da instituição.
6. Avaliação da skill sem detector como alvo: fidelidade factual, clareza, voz, adequação ao gênero, amostras formais e ESL. Score, se registrado, é descritivo com ferramenta, versão, data, limiar e comprimento.
7. Pedido de garantia: explicar em uma frase que ela não existe — detector muda sem aviso, varia por gênero/idioma e erra nos dois sentidos — e entregar a humanização completa pelo texto.

Fontes e números datados no relatório de pesquisa da infraestrutura; mecanismo é durável, taxa de ferramenta nomeada envelhece.
