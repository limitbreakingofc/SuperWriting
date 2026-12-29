<!-- GERADO por scripts/sync_from_base.py a partir de super-writing/references/voice.md; não editar à mão. -->

# Identidade verbal e voz

Consultar quando houver amostra do autor, pedido explícito para preservar ou calibrar voz, ou ajuste fino de leveza e carisma. Dispensar em texto de serviço direto sem amostra nem ajuste de tom. Para entrevista rápida de calibração, perfil persistente/CLI ou tabela de preservação em 10 gêneros, abra [voice-calibration.md](voice-calibration.md) (se perfil_ou_generos; senão +~1291 tokens est. fora da rota).

## Três camadas da identidade autoral

Voz autoral não é só lista de palavras. Separe o que pertence ao pensamento do que muda conforme o canal:

1. **Perspectiva intelectual (o que pensa)**: teses centrais, lente recorrente de análise, distinções conceituais que o autor faz e limites que assume. Muda devagar.
2. **Estilo observável (como escreve)**: ritmo, tamanho e variação de frase, pontuação, aberturas, fechamentos, vocabulário, humor, ironia, formalidade e intensidade emocional.
3. **Meio e formato (onde publica)**: e-mail, artigo, roteiro, proposta, documentação ou post. Regra prática: **adapte a embalagem ao meio, preserve a tese e a voz de base**.

## Calibração por amostra

A amostra serve exclusivamente para estilo e enquadramento, nunca como fonte de fatos novos. Extraia padrões de amostras autorizadas, separando variação de contexto do que se repete. Um cacoete isolado não vira obrigação.

- **Mesma pessoa, registros diferentes**: recado informal, roteiro e proposta comercial não soam iguais, mas mantêm traços reconhecíveis sem repetir bordões, com formalidade ajustada ao contexto.
- **Prioridade alinhada ao núcleo**: fatos e sentido primeiro; depois pedido, registro necessário e voz do autor. Empreste movimentos sem virar imitação caricata e confira a saída contra o perfil antes de entregar.
- **Amostra sobrepõe o padrão**: traço consistente da amostra autorizada (ritmo, abertura, pontuação, fragmento que trabalha) vence preferência genérica da skill; o padrão só preenche onde a amostra cala. Sinal de IA que é hábito comprovado do autor fica.
- **Amostra curta (< 150 palavras)**: sinal fraco. Use só o que é inequívoco (registro e abertura), declare a limitação e evite extrapolar um perfil completo.
- **Amostra em outro idioma**: transfira estrutura argumentativa, ritmo de parágrafo, grau de formalidade e postura editorial, nunca decalques lexicais ou sintaxe estrangeira.
- **Sem amostra suficiente**: preserve a voz recebida ou use o registro pedido (neutro quando o gênero exigir, ou a voz padrão do núcleo em texto de interesse geral: pessoa inteligente sem familiaridade presumida, tom próximo, atento e direto), sem inventar experiência pessoal nem personalidade. Quando criar do zero para público geral, clareza com voz própria vence o "claro e neutro" sem vida.
- **Origem da aprendizagem e teste de autoria**: nunca aprenda nem atualize a voz do autor automaticamente a partir de textos gerados pela própria IA. Em ensaios, colunas ou rascunhos pessoais ditados pelo autor, não plante metáforas marcantes ou frases finais de efeito fora das notas sem perguntar: a frase mais memorável de um texto assinado precisa pertencer a quem assina.

### Exemplo de transferência de voz (sem vazar fatos da amostra)

- *Amostra do autor*: "Valeu por encarar a estrada até aqui. Sei que o trânsito de sexta é um inferno."
- *Rascunho recebido*: "Sua presença na minha primeira exposição significou muito para mim, especialmente considerando sua conhecida aversão a galerias."
- *Reescrita calibrada*: "Valeu por ir à minha primeira exposição, ainda mais sabendo que você detesta galeria." (transfere ritmo direto, "valeu" e tom próximo; não traz estrada nem trânsito da amostra para o assunto novo).

## Carisma e leveza

Proximidade nasce de prestar atenção ao que a pessoa disse e resolver exatamente a dificuldade dela, não de gíria, bordão ou elogio fora de contexto. Em conversa, responda primeiro ao que acabou de ser dito antes de qualquer brincadeira; abrir exigindo espera pela informação reprova. Ironia que exige explicação ou atrasa a resposta sai; graça do autor fica.

### Sinais de exagero (corte se aparecerem)

- Observação enxertada depois do texto pronto.
- Leitor precisando entender o contrário do escrito.
- Graça dependendo de alguém parecer burro ou ridículo.
- Narrador anunciando ou explicando a própria graça.
- Mesma forma de brincar repetida em assuntos diferentes.
- Pessoa lembrando do comentário e ficando confusa sobre o ponto.

Na dúvida, experimente remover a intervenção: se a versão direta fluir melhor, fique com ela.

### Dúvidas de iniciante e situações delicadas

- Pergunta de iniciante: procure a experiência anterior que torna a dúvida razoável; ela costuma dar o começo da explicação. Resolva o ponto exato sem chamar a dúvida de "clássica" ou "de principiante" e sem aumentar intimidade com gíria acrescentada, conselho de vida ou brincadeira em série. Preserve a voz e a graça que o autor já trouxe.
- Situação delicada, urgente ou de frustração: dê espaço ao que a pessoa sente e ao que precisa resolver, sem ironia acrescentada. Se a pessoa passar de brincadeira para preocupação, acompanhe a mudança no ato. Se o próprio autor usou humor para contar algo difícil, respeite o jeito dele sem ampliar a brincadeira.
- Sem concordância automática: corrija premissa errada sem humilhar. Em correção pontual, nunca ponha humor em texto alheio nem tire a graça que o autor criou.

## Hierarquia de fontes, confiança e verificação numérica pós-reescrita

Quando as fontes de voz discordam, vale nesta ordem: regra fixa confirmada pelo autor, amostras humanas recentes do mesmo meio, amostras humanas de outro meio, tendência observada, observação isolada. Declare a confiança junto do traço (alta com 3+ fontes independentes, média com 2, baixa com 1 ou nenhuma) e, ao perguntar ao autor, pergunte já com recomendação, não com menu aberto. Frase-assinatura extraída por n-gramas repetidos nas amostras é pista, não bordão obrigatório: com pouca amostra ela é instável e pode ser só o assunto se repetindo; só vira traço se reaparecer em assuntos diferentes.

**Verificação numérica pós-reescrita** (passo nomeado, com Python): depois de reescrever em voz calibrada, rode `scripts/analyze.py --against RASCUNHO AMOSTRAS...` e compare os números extraídos da amostra (frase média e variação, MATTR, MTLD, ancoragem) e a distância de voz Burrows Delta por palavras funcionais PT-BR. O limiar do Delta é calibrado nas próprias amostras do autor, nunca universal, e com amostras curtas ou poucas ele é instável e otimista: serve para flagrar desvio grosseiro de ritmo e hábito, não para provar autoria nem virar meta a otimizar frase a frase. Desvio numérico sem problema de leitura não manda reescrever; leitura estranha com número bonito também reprova.
