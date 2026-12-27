# Identidade verbal e voz

Consultar quando houver amostra do autor, pedido explícito para preservar ou calibrar voz, construção de perfil autoral reutilizável, ou ajuste fino de leveza e carisma. Dispensar em texto de serviço direto sem amostra nem ajuste de tom.

## Três camadas da identidade autoral

Voz autoral não é só lista de palavras. Separe o que pertence ao pensamento do que muda conforme o canal:

1. **Perspectiva intelectual (o que pensa)**: teses centrais, lente recorrente de análise, distinções conceituais que o autor faz e limites que assume. Muda devagar.
2. **Estilo observável (como escreve)**: ritmo, tamanho e variação de frase, pontuação, aberturas, fechamentos, vocabulário, humor, ironia, formalidade e intensidade emocional.
3. **Meio e formato (onde publica)**: e-mail, artigo, roteiro, proposta, documentação ou post. Regra prática: **adapte a embalagem ao meio, preserve a tese e a voz de base**.

## Calibração por amostra

A amostra serve exclusivamente para estilo e enquadramento, nunca como fonte de fatos novos. Extraia padrões de amostras autorizadas, separando variação de contexto do que se repete. Um cacoete isolado não vira obrigação.

- **Mesma pessoa, registros diferentes**: recado informal, roteiro e proposta comercial não soam iguais, mas mantêm traços reconhecíveis sem repetir bordões, com formalidade ajustada ao contexto.
- **Prioridade alinhada ao núcleo**: fatos e sentido primeiro; depois pedido, registro necessário e voz do autor. Empreste movimentos sem virar imitação caricata e confira a saída contra o perfil antes de entregar.
- **Amostra curta (< 150 palavras)**: sinal fraco. Use só o que é inequívoco (registro e abertura), declare a limitação e evite extrapolar um perfil completo.
- **Amostra em outro idioma**: transfira estrutura argumentativa, ritmo de parágrafo, grau de formalidade e postura editorial, nunca decalques lexicais ou sintaxe estrangeira.
- **Sem amostra suficiente**: preserve a voz recebida ou use o registro pedido (neutro quando o gênero exigir, ou a voz padrão do núcleo em texto de interesse geral: pessoa inteligente sem familiaridade presumida, tom próximo, atento e direto), sem inventar experiência pessoal nem personalidade. Quando criar do zero para público geral, clareza com voz própria vence o "claro e neutro" sem vida.
- **Origem da aprendizagem e teste de autoria**: nunca aprenda nem atualize a voz do autor automaticamente a partir de textos gerados pela própria IA. Em ensaios, colunas ou rascunhos pessoais ditados pelo autor, não plante metáforas marcantes ou frases finais de efeito fora das notas sem perguntar: a frase mais memorável de um texto assinado precisa pertencer a quem assina.

## Entrevista rápida de calibração (opcional)

Só conduza calibração ativa quando o usuário pedir para montar um perfil do zero ou quando faltarem amostras reais. Mantenha leve (6 a 10 perguntas em no máximo 2 blocos):

1. **Reação concreta**: apresente 2 ou 3 afirmações ou aberturas comuns da área do autor e pergunte o que soa falso, o que irrita e como ele diria de verdade.
2. **Decisões de posição**: qual confusão frequente do público ele mais corrige e que tipo de conselho genérico ele evita dar.
3. **Teste de substituição**: mostre duas versões curtas do mesmo fato (ex.: uma mais seca e outra mais conversada) e peça para escolher e dizer o que mudaria.

## Modelo de perfil editável e evolutivo

Guarde perfis reais fora do repositório (modelo vazio ou fictício no pacote) e só mantenha perfil persistente com autorização explícita, indicando onde ler, alterar e desativar. Mantenha o perfil compacto, versionável e independente de modelo, classificando cada traço por nível de confirmação:

`perspectiva | público | registro | vocabulário | humor | ritmo | aberturas e fechamentos | exemplos curtos | regras fixas (confirmadas) | tendências (2+ amostras reais) | observações (hipóteses) | escolhas a evitar`

- Uma `observação` só sobe para `tendência` ou `regra fixa` após se repetir em novas amostras humanas do autor ou mediante confirmação explícita dele.
- Com Python disponível, `scripts/analyze.py --baseline AMOSTRAS... -o perfil.json` e `--against RASCUNHO AMOSTRAS...` oferecem referência descritiva de ritmo, diversidade (`mattr_50`) e ancoragem contra os próprios textos do autor (diagnóstico, nunca meta rígida).
- Ao testar a mesma voz em recado, descrição e proposta, confira que o registro varia sem deixar fatos da amostra migrarem para o assunto novo.

## Preservação por gênero (evitar achatamento)

| Gênero | O que preservar sempre | O que costuma estragar se mexer demais |
| :--- | :--- | :--- |
| E-mail / chat | Direto ao ponto, tom relacional e abreviações naturais | Formalizar demais ou impor estrutura de artigo |
| Relatório executivo | Conclusão primeiro, números exatos e recomendações | Diluir a síntese com narrativa longa |
| Documentação técnica / API | Precisão de parâmetros, termos exatos e ordem previsível | Trocar termo técnico por sinônimo "mais leve" |
| Revisão de código / PR | Foco no defeito, escopo objetivo e código intacto | Suavizar a ponto de esconder o erro real |
| Texto didático | Progressão do familiar ao técnico e exemplos concretos | Cortar etapas intermediárias achando redundante |
| Acadêmico / científico | Metodologia, limites, citações e cautela epistêmica | Transformar hipótese cautelosa em afirmação absoluta |
| Post / campanha | Ângulo claro, promessa fiel e ritmo de tela | Empilhar chavão motivacional ou *broetry* mecânica |
| Proposta comercial | Problema do cliente, escopo, preço e condição real | Inflar adjetivos no lugar de prova concreta |
| Ficção / literário | Subtexto, detalhe sensorial, pausa e ritmo da cena | Explicar emoções ou cortar atmosfera por concisão |
| Microcopy de UI / docstring | Consistência terminológica, brevidade e ação clara | Variar rótulos ou inventar humor em erro crítico |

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
