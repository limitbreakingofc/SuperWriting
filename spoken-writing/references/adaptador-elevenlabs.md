# Adaptador ElevenLabs: direção de atuação, não SSML

Só entra com motor nomeado, sobre o texto limpo já fechado. Traduz intenção declarada — pausa, ênfase, pronúncia, forma do número, estilo do trecho — ou declara que não há tradução e a intenção volta para pontuação e palavra. Não inventa intenção nem muda palavra sem voltar ao núcleo e à aprovação.

Nos modelos novos não há SSML: o controle é direção de atuação dentro do próprio texto. Suporte muda por modelo e voz: nomeie modelo e voz antes de marcar, e reconfira a documentação oficial quando o suporte importar. Sintaxe daqui nunca vaza para o texto limpo nem para outro motor.

## Regras comuns de marcação

- **Orçamento:** tag só onde o texto sozinho não carrega. Uma ou duas por ponto, nunca três; colada nas palavras que colore. Energia de base não é tag — tag é pico. Contraste espaçado vence intensidade constante; trecho baixo pede retorno de energia na linha seguinte.
- **Linha de clareza limpa:** número, data, preço, nome decisivo e palavra-chave sem tag dentro; marcação, se houver, antes da frase, nunca dentro do item.
- **Reação rara:** risada, suspiro e sussurro só onde uma pessoa faria, espaçados, nunca sobre número, oferta ou tema sensível. Sem tag de encenação ou música.
- **Respelling cirúrgico:** exceção no item ambíguo, hipótese até o ouvido confirmar na voz real. Marca e sigla normais primeiro — respelling fonético costuma piorar em voz pt-BR de modelo multilíngue.
- **Linter:** marcação incompatível com o modelo, excesso, repetição e tag em linha de clareza são erro e bloqueiam; aviso exige justificativa dita.

## Modelos novos: Eleven v4 e v3

Sem SSML e sem `<break>`. Audio tags entre colchetes — `[whispers]`, `[sighs]`, `[short pause]`, `[long pause]` — entram onde a entrega muda, antes ou depois do trecho que modificam. Pausa também por pontuação: reticências dão pausa e peso, travessão dá quebra curta, pontuação comum dá o ritmo. Ênfase por caixa alta na palavra que a fonte marca; caixa alta mora só nesta versão.

A voz manda: tag fora do repertório da voz pode até ser seguida, sem garantia de qualidade — só peça entrega que a voz escolhida já sabe fazer. Estabilidade baixa responde mais à tag e arrisca exagero; alta fica consistente e pode ignorar a direção. Ajuste de voz é calibração por voz e modelo, faixa de partida, nunca regra do núcleo; velocidade extrema cobra qualidade e não resolve texto longo.

Pronúncia no v4 por IPA entre barras dentro do texto, só na palavra que precisa e testado na voz, porque o resultado varia por voz e frase. Nome e sigla recorrentes por dicionário de pronúncia do projeto, com regra confirmada de ouvido — léxico fora da skill geral.

Limites por requisição mudam por modelo — v4 bem maior que v3 e que os multilíngues antigos. Confira o limite do modelo nomeado e fatie em fronteira de frase, sem cortar ideia no meio.

## Modelos antigos: Multilingual v2, Flash v2 e v2.5

Existe um pedaço de SSML: `<break time="1.5s" />` para pausa exata de até três segundos, com aviso oficial de usar pouco — break demais desestabiliza, acelera a fala e gera ruído. Tag de fonema só no Flash v2 e só em inglês: não resolve pronúncia em português, e fingir que resolve é marcação morta.

## Número, sigla e normalização

Ponto fraco declarado do motor: a recomendação oficial é escrever por extenso, do jeito que deve soar. É o desenho da casa — número decisivo já sai do núcleo na forma falada, e a normalização automática do motor é rede de segurança, não a decisão. Delegar fato travado à normalização reprova: ela erra conforme o modelo, e modelo rápido erra mais.

## Exemplos no ponto de decisão

| intenção | v4/v3 | modelos antigos |
|---|---|---|
| pausa longa antes da conclusão | `[long pause]` ou reticências com peso | `<break>` comedido, um só |
| trecho sussurrado | `[whispers]` colado no trecho, se a voz sabe | sem tag: volta para pontuação e palavra, declarado |
| ênfase em "nunca" | `NUNCA` com pontuação | idem |
| nome difícil recorrente | IPA entre barras testado ou dicionário | dicionário de pronúncia confirmado |

Par contrário: `<break>` colado no v4 é lido ou ignorado sem a pausa prometida; tag de atuação em toda frase vira encenação e a voz exagera ou ignora tudo. Respellar marca conhecida piora a leitura. Sem intenção declarada, a versão do motor é o texto limpo igual — entrega correta.

## Conferência

- [ ] modelo e voz nomeados; sintaxe só do modelo escolhido
- [ ] orçamento respeitado; linha de clareza sem tag dentro
- [ ] nenhuma tag fora do repertório da voz sem teste
- [ ] número e sigla por extenso do núcleo, sem delegar à normalização
- [ ] palavras iguais às do texto limpo, salvo caixa de ênfase nesta versão
- [ ] limite do modelo respeitado, fatia em fronteira de frase
