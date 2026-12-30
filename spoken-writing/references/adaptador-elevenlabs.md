# Adaptador ElevenLabs: direção de atuação, não SSML

Só entra com motor nomeado, sobre o texto limpo fechado (regras comuns de orçamento, clareza, reação, respelling e linter em `SKILL.md`, seção *Intenção e adaptador*). Não inventa intenção nem muda palavra sem voltar ao núcleo e à aprovação.

Suporte muda por modelo e voz: nomeie modelo e voz antes de marcar e reconfira a documentação oficial quando o suporte importar. Voz clonada ou replicada exige voz própria ou consentimento documentado.

## Escolha por trabalho

- **Eleven v4 / v3** (`elevenlabs-v4`, `elevenlabs-v3`): padrão para leitura expressiva com audio tags. No `v4`, *context stitching* ajuda a emendar áudio longo sem quebra perceptível de ritmo ou timbre.
- **Multilingual v2** (`elevenlabs-v2`): mais estável e previsível para long-form neutro e produção final sem atuação.
- **Flash v2.5** (`elevenlabs-v2`): menor latência e custo reduzido para prévias de ritmo e pronúncia (sempre revalide o trecho crítico no modelo final, porque trocar de modelo muda timbre e interpretação).

## Modelos novos: Eleven v4 e v3

Sem SSML e sem `<break>`. Audio tags entre colchetes — `[whispers]`, `[sighs]`, `[short pause]`, `[long pause]` — entram onde a entrega muda, coladas ao trecho que modificam. Pausa também por pontuação (reticências, travessão, ponto). Ênfase por caixa alta só na palavra que a fonte marca, exclusiva desta versão.

A voz manda: tag fora do repertório da voz pode falhar ou exagerar. Estabilidade baixa responde mais à tag e arrisca exagero; estabilidade alta fica consistente e pode ignorar direção. Calibre por voz e modelo; velocidade extrema cobra naturalidade.

Pronúncia no `v4` aceita IPA entre barras (`/…/`), só no item ambíguo e testado na voz. Nome e sigla recorrentes vão em dicionário de pronúncia do projeto, fora da skill geral. Fatie texto longo em fronteira de frase respeitando o limite do modelo escolhido.

## Modelos antigos: Multilingual v2, Flash v2 e v2.5

Use `<break time="1.5s" />` para pedir uma pausa de até três segundos nas versões com suporte. Verifique a duração real no áudio. Muitas pausas marcadas podem desestabilizar a leitura. Tag de fonema SSML existe só no Flash v2 e apenas em inglês: não resolve português.

## Número, sigla e normalização

A recomendação oficial é escrever por extenso, como deve soar — o que já sai pronto do núcleo. Delegar fato travado à normalização automática reprova, especialmente em modelos rápidos.

## Exemplos no ponto de decisão

| intenção | v4 / v3 | modelos antigos (`v2`) |
|---|---|---|
| pausa longa antes da conclusão | `O prazo fechou. [long pause] Ninguém pediu revisão.` | `O prazo fechou. <break time="1.0s" /> Ninguém pediu revisão.` |
| trecho sussurrado | `[whispers] Não abra a porta agora.` (se a voz suportar) | sem tag: volta para pontuação e palavra, declarado |
| ênfase em "nunca" | `Ele NUNCA confirmou a venda.` | `Ele NUNCA confirmou a venda.` |
| nome difícil recorrente | `/ˈɡuːɡəl/` testado (`v4`) ou dicionário de pronúncia | dicionário de pronúncia confirmado |

Par contrário: `<break>` colado no `v4` ou `v3` é lido ou ignorado sem a pausa prometida; tag de atuação em toda frase vira encenação exagerada; respellar marca conhecida piora a leitura. Sem intenção declarada, a versão do motor é o texto limpo igual.

## Conferência

- [ ] modelo e voz nomeados; consentimento confirmado em voz clonada; sintaxe exclusiva do modelo
- [ ] orçamento respeitado; linha de clareza limpa; nenhuma tag fora do repertório da voz sem teste
- [ ] número e sigla por extenso vindos do núcleo, sem delegar à normalização
- [ ] palavras iguais às do texto limpo (salvo caixa de ênfase nesta versão)
- [ ] limite do modelo respeitado, fatiando em fronteira de frase
- [ ] linter rodado: `verificar_falado.py --motor <modelo> --limpo limpo.txt marcado.txt`
