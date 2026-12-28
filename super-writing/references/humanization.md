# Humanização

Consultar quando o texto soar artificial, genérico ou ao revisar a voz. Dispensar em texto humano que já funciona ou em correção pontual. Para catálogo nativo de português brasileiro e listas completas de conferência, abra [humanization-ptbr.md](humanization-ptbr.md) (se texto_ptbr; senão +~1964 tokens est. fora da rota).

## Cinco propriedades estruturais duráveis do registro de IA

Listas de palavras da moda mudam a cada geração de modelo; trate-as como sintoma secundário. O que persiste entre modelos é estrutura:

1. **Sem âncora**: afirmações soltas sem nome, número, data, citação, exemplo observável ou caso verificável, sobretudo na primeira e na última frase de cada parágrafo.
2. **Comprimido por nominalização**: verbos de ação viram substantivos abstratos apoiados em auxiliares vazios (*realizar a otimização*, *promover a implementação*).
3. **Ritmo plano**: sequência de frases com tamanho quase uniforme, sem alternância natural entre corte curto e desenvolvimento mais longo.
4. **Encenado**: comentário avaliativo colado no fim da frase (gerúndio decorativo), contraste negado sem adversário real, pergunta retórica respondida na linha seguinte e moral de encerramento que repete o parágrafo.
5. **Vocabulário de época**: chavões de prestígio que aparecem em bloco e somem quando um fato concreto ocupa o lugar deles.

## Três camadas de revisão

- **Estrutura**: moral declarada no fim, fechamento redondo demais, fio único sem desvio natural e emoção descrita só por reação corporal.
- **Fluxo**: molde pergunta-resposta encenado, meio que afunda sem avançar e transição que só anuncia o parágrafo seguinte.
- **Superfície**: vocabulário típico de IA em conjunto, regra de três forçada, contraste falso, excesso de travessão ou dois-pontos de revelação, lista simétrica demais, bajulação e concordância automática.

## Antídotos, reconstrução e troca de padrão

O antídoto não é trocar por sinônimo nem plantar erro gramatical de propósito. Volte aos fatos, nomeie coisas reais, aceite pontas soltas honestas, varie aberturas e fechamentos e termine no fato.

- **Reescreva a partir dos fatos**: palavra artificial costuma esconder informação faltando. Antes de trocar o vocábulo, procure o fato, o nome, o número ou a relação causal que o texto omitiu. Se faltarem detalhes para ancorar uma passagem central, faça um único lote curto de perguntas objetivas ao autor (ou entregue o que tem sustentação e declare a lacuna). Nunca invente números, casos ou afirmações no presente sobre o time ou produto do leitor.
- **Preserve sinais humanos**: detalhe específico, sentimento misturado, gíria, humor, incerteza, aparte, autocorreção, regionalismo e ritmo individual. Preserve repetições que esclarecem ou emocionam; sinônimo elegante que muda o assunto é defeito. Falso positivo que achata a voz é pior do que sinal sobrevivendo; na dúvida, deixe.
- **Evite troca de padrão (pattern swap)**: ao corrigir um sinal, confira se não criou outro igual. Trocar travessão por dois-pontos ou ponto-e-vírgula repetido, quebrar frase longa em rajada de fragmentos dramáticos ou trocar regra de três por contraste falso só muda a marca artificial de lugar. Deixe folga.
- **Sem meta de detector**: detector de IA não é métrica. A métrica real é o leitor entender, sentir que o texto é para ele e saber o que fazer depois. Espelhe sempre o idioma do pedido e preserve termos técnicos estrangeiros correntes no contexto (*deploy*, *commit*, *CTR*) sem traduções artificiais.

## Exemplos de contraste (Antes / Depois / Manter)

- **Gerúndio avaliativo e vocabulário vazio**:
  - *Antes*: "A clínica ampliou o horário até as 21h, destacando seu compromisso robusto com o ecossistema de saúde local."
  - *Depois*: "A clínica passou a fechar às 21h. Agora atende quem sai do trabalho depois das 18h."
  - *Manter*: "A equipe atualizou o servidor às 21h, reduzindo o tempo de resposta de 480 ms para 190 ms." (gerúndio traz fato mensurável, não elogio genérico).
- **Paralelismo negativo artificial**:
  - *Antes*: "Essa mudança não é apenas sobre velocidade, é sobre confiança."
  - *Depois*: "A fila caiu de 14 dias para 3, e os pedidos deixaram de voltar por erro de cadastro."
  - *Manter*: "Não cortamos o suporte por telefone; mudamos o atendimento de sábado para plantão de emergência." (nega expectativa real do leitor).
- **Termo técnico em lista de alerta**:
  - *Antes*: "Nosso método abrangente oferece uma jornada robusta para potencializar resultados."
  - *Depois*: "O método revisa contrato, imposto e fluxo de caixa em cinco dias úteis."
  - *Manter*: "O estimador permanece robusto na presença de valores extremos na amostra." (termo estatístico exato).

## Exemplos de parágrafo inteiro (estilo moderno sem palavras banidas)

Modelos recentes costumam evitar palavras velhas ("robusto", "jornada"), mas mantêm dois moldes estruturais fáceis de deixar passar:

- **Estilo fragmentado e teatral (contraste negado + fragmentos de efeito)**:
  - *Antes*: "O cache não está lento; ele só faz o que mandamos. Essa distinção sustenta tudo. Cada requisição gera hash do payload inteiro de 2 KB, consumindo 40% do p99. Aqui está o ponto direto: nunca precisamos do hash completo. A chave é o ID do usuário e a rota. Nada além disso. A solução não é um hash mais rápido. É uma chave menor. Os números falam por si: o p99 cai de 310 ms para 190 ms. Mudança pequena. Grande alavanca."
  - *Depois*: "Calcular o hash do payload inteiro (2 KB) na chave de cache consome 40% da latência p99. Como o cache só precisa do ID do usuário e da rota para identificar a entrada, montar a chave com esses dois campos reduz o p99 de 310 ms para 190 ms."
  - *O que mudou*: saíram os dois contrastes negados sem adversário real, o anúncio ("Aqui está o ponto direto:"), os fragmentos repetitivos ("Nada além disso.", "Mudança pequena. Grande alavanca.") e os 100% dos números originais permaneceram sem inventar nada.
- **Estilo nominalizado longo (frases encadeadas com "e" e substantivos abstratos)**:
  - *Antes*: "A implementação da nova camada de cache resultou em uma redução significativa dos tempos de resposta e em uma melhoria da confiabilidade geral do sistema, e a utilização de uma estratégia write-through pela equipe garantiu a consistência dos dados entre serviços e reduziu a ocorrência de leituras obsoletas, demonstrando a importância do planejamento arquitetural."
  - *Depois*: "A nova camada de cache reduziu o tempo de resposta e deixou o sistema mais confiável. A equipe adotou gravação write-through, que mantém os dados consistentes entre serviços e reduz leituras obsoletas."
  - *O que mudou*: a frase longa se dividiu onde o sujeito muda, substantivos viraram verbos (*implementação -> reduziu*, *utilização -> adotou*), a cauda genérica em gerúndio saiu e "significativa" foi cortada sem inventar um percentual ausente na fonte.

## Triagem antes de reescrever, força de sinal e trava factual

Antes de mexer, triar (`scripts/analyze.py --triagem --lint --por-frase`, com Python): **limpo** não se reescreve, no máximo a correção que o autor pediu; **revisar pontual** corrige só o trecho sinalizado; **reconstruir** volta aos fatos e refaz a estrutura. A faixa é triagem interna a partir de sinais de superfície e estrutura, **não é score de detector nem meta**: nunca reescreva para baixar faixa, e faixa limpa não prova autoria nem qualidade.

- **Força de sinal**: sinal forte (artefato de chatbot, contraste falso, gerúndio avaliativo, evitação de cópula, vocabulário de IA em conjunto) dispara sozinho; sinal fraco (travessão em excesso, fechamento clichê, frase sem âncora, nominalização, conectivos acumulados) só dispara com vizinho forte no mesmo parágrafo. Sinal isolado costuma ser escolha legítima ou formalidade, e falso positivo achata a voz. Erro objetivo conferível (hashtag, ponto percentual, data relativa em texto publicado) não é sinal de estilo e sempre aparece.
- **Mascaramento e Fix first**: lint e triagem ignoram código, citação, URL e bloco marcado `<!-- ignorar -->...<!-- /ignorar -->`, porque sinal em código ou fala alheia não é vício de quem escreveu. Alertas saem em ordem Fix first, menor custo de correção e maior impacto primeiro; corrija nessa ordem e pare quando o resto for preferência.
- **Inventário factual nomeado**: antes de reescrever, extraia o inventário da fonte (`--inventario`: nomes próprios, números, datas, negações) e confira a candidata com `--diff FONTE CANDIDATA`. Candidata que perde ou inventa entidade, troca número ou data, acrescenta ou remove negação, ou perde citação, código ou URL é **descartada** (o `--diff` sai com código 2), não pontuada nem maquiada. A trava é conservadora: formatação trocada aparece como troca e pede conferência humana; sentido e sinônimo continuam sendo leitura, não script.
