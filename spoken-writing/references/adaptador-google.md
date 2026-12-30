# Adaptador Google: duas rotas que não se misturam

Só entra com motor nomeado, sobre o texto limpo já fechado. Traduz intenção declarada — pausa, ênfase, pronúncia, forma do número, estilo do turno — ou declara que não há tradução e a intenção volta para pontuação e palavra. Não inventa intenção nem muda palavra sem voltar ao núcleo e à aprovação.

O Google tem dois sistemas de voz com controles opostos. Misturar a sintaxe de um no outro é o erro principal a caçar. Suporte muda por modelo e voz: nomeie rota, modelo e voz antes de marcar, e reconfira a documentação oficial quando o suporte importar. Sintaxe daqui nunca vaza para o texto limpo nem para outro motor.

## Regras comuns de marcação

- **Orçamento:** tag só onde o texto sozinho não carrega. Uma ou duas por ponto, nunca três; colada nas palavras que colore. Energia de base não é tag — tag é pico. Contraste espaçado vence intensidade constante; trecho baixo pede retorno de energia na linha seguinte.
- **Linha de clareza limpa:** número, data, preço, nome decisivo e palavra-chave sem tag dentro; marcação, se houver, antes da frase, nunca dentro do item.
- **Reação rara:** risada, suspiro e sussurro só onde uma pessoa faria, espaçados, nunca sobre número, oferta ou tema sensível. Sem tag de encenação ou música.
- **Respelling cirúrgico:** exceção no item ambíguo, hipótese até o ouvido confirmar na voz real. Marca e sigla normais primeiro.
- **Linter:** marcação incompatível com a rota, excesso, repetição e tag em linha de clareza são erro e bloqueiam; aviso exige justificativa dita.

## Rota Cloud Text-to-Speech: SSML por família

Vozes pt-BR em Standard, WaveNet, Neural2 e Chirp 3 HD; a lista viva se confere na API, porque nome e disponibilidade mudam. Suporte de SSML varia por família:

| família | SSML | consequência |
|---|---|---|
| Standard, WaveNet, Neural2 | completo | todos os elementos documentados; Neural2 devolve erro em SSML malformado, as outras removem tag inválida em silêncio |
| Studio | parcial | sem `<emphasis>` e sem `pitch`; elemento não suportado devolve erro |
| Chirp 3 HD | parcial, só síncrono | aceita `<break>`, `<say-as>`, `<sub>`, `<phoneme>`, `<prosody>`, `<p>`, `<s>`; o resto ignora em silêncio, inclusive `<emphasis>` |
| Gemini-TTS nesta API | nenhum | SSML devolve erro; é a outra rota |

Tradução da intenção: pausa vira `<break>` com tempo ou força, entre frases, não no meio da oração; número, data, hora e moeda viram `<say-as>` quando a forma escrita precisa ficar — no texto limpo eles já saíram por extenso, então `<say-as>` é exceção, não padrão; sigla e nome difícil viram `<sub alias>` trocando a leitura sem trocar o texto; pronúncia vira `<phoneme>` em IPA, só no item ambíguo; ritmo e altura do trecho viram `<prosody>`; ênfase vira `<emphasis>` só em família completa — no Chirp, ênfase volta para posição, pausa e `<prosody>`.

Chirp 3 HD tem controle próprio fora do SSML: tags `[pause short]`, `[pause]` e `[pause long]` só no campo `markup`, nunca no campo de texto, com duração imprecisa e podendo ser ignorada em posição antinatural; pronúncia customizada em IPA ou X-SAMPA, disponível em pt-BR, incompatível com SSML na mesma requisição. Limite síncrono de 5.000 bytes: texto longo se fatia em fronteira de frase, sem cortar ideia no meio.

## Rota Gemini TTS: sem SSML, estilo e evento

Sem SSML. O campo de texto é transcrição literal do que será falado — instrução de atuação dentro dele vaza para o áudio. O controle se divide por escopo:

- **Estilo do turno** em `speech_metadata.style`: frase curta de direção sustentada — emoção, ritmo geral, prosódia — reaproveitada igual entre turnos para manter consistência. Testar primeiro sem estilo: a maioria dos pedidos não precisa. Instrução longa de persona causa deriva de voz; traço fixo da voz — idade, sotaque permanente — se resolve escolhendo a voz, não pedindo no estilo.
- **Evento pontual** inline na transcrição: `<short pause>`, `<long pause>`, respiro e reação onde acontecem. Pausa também por pontuação: vírgula, travessão e reticências.
- **Ênfase** por palavra em caixa alta junto de pontuação, só na palavra que a fonte marca. Caixa alta mora só nesta versão; no texto limpo é ruído.
- **Número e sigla** por extenso, como saíram do núcleo. **Pronúncia** por grafia falável só como hipótese testada.

Hesitação natural na transcrição é recomendação do fornecedor; nesta skill, hesitação só do autor ou do registro, nunca plantada. Idioma é detectado sozinho; presença e qualidade do português se conferem na lista do modelo antes de prometer.

## Exemplos no ponto de decisão

| intenção | Cloud Chirp | Gemini |
|---|---|---|
| pausa longa antes da conclusão | `<break>` entre frases ou `[pause long]` no `markup` | `<long pause>` inline |
| ênfase em "nunca" | posição e pausa; `<prosody>` se precisar | `NUNCA` com pontuação |
| nome difícil ambíguo | `<phoneme>` ou pronúncia customizada, testado | grafia falável como hipótese, testada |
| estilo grave do turno | escolha de voz e `<prosody>` | `style` curto e igual entre turnos |

Par contrário: SSML completo colado em voz Chirp é ignorado em silêncio e a entrega sai sem a pausa prometida; `<emphasis>` onde não há suporte é marcação morta. Tag em toda frase, caixa alta em toda palavra forte e estilo longo de persona pioram os dois sistemas. Sem intenção declarada, a versão do motor é o texto limpo igual — e isso é entrega correta.

## Conferência

- [ ] rota, modelo e voz nomeados antes de marcar; sintaxe só da rota escolhida
- [ ] orçamento respeitado; linha de clareza sem tag dentro
- [ ] nenhuma marcação que a família ignora em silêncio
- [ ] estilo curto e reaproveitado; nenhum traço fixo pedido no estilo
- [ ] palavras iguais às do texto limpo, salvo caixa de ênfase nesta versão
- [ ] limite de tamanho respeitado, fatia em fronteira de frase
