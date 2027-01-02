# Fala no Google

Confirme produto, modelo e voz antes de marcar a fala limpa. Há três rotas incompatíveis. Confira na documentação da versão disponível quais recursos a voz escolhida aceita.

## Rota 1 — Cloud Text-to-Speech clássico

Use `google-cloud` ou `google-cloud-chirp`. O limite por requisição síncrona é de **5.000 bytes**. Conte o texto com a marcação em UTF-8 e divida em fim de frase.

| Família | Cuidados com SSML |
|---|---|
| Standard, WaveNet e Neural2 | Use o conjunto SSML aceito pelo serviço. Valide o XML antes de enviar. A Neural2 pode rejeitar marcação malformada. |
| Studio | Evite `<emphasis>`, `<mark>`, `<lang>` e o atributo `pitch`. |
| Chirp 3 HD | Em síntese síncrona, limite-se a `<break>`, `<say-as>`, `<sub>`, `<phoneme>`, `<prosody>`, `<p>` e `<s>` dentro de `<speak>`. Não use `<emphasis>`. |

Reserve `<break>` para pausas e `<prosody>` para ritmo ou altura compatíveis com a voz. Para pronúncias ambíguas, teste o atributo `alias` em `<sub>` ou IPA em `<phoneme>`. Recorra a `<say-as>` só em caso de necessidade. No Chirp 3 HD, as marcas `[pause short]`, `[pause]` e `[pause long]` pertencem ao campo `markup`. Mantenha esse campo separado de SSML, IPA e X-SAMPA.

## Rota 2 — Gemini-TTS na Cloud TTS API

Selecione `google-gemini-cloud`. Os modelos previstos são `gemini-2.5-flash-tts`, `gemini-2.5-pro-tts` e `gemini-3.1-flash-tts-preview`. Confira o suporte a várias vozes. A variante `2.5-flash-lite` usa uma voz.

- `prompt` recebe uma instrução curta e estável de estilo. Limite de 4.000 bytes.
- `text` recebe a fala e os eventos entre colchetes. O contrato inclui `[short pause]`, `[laughs]`, `[sigh]` e `[extremely fast]`. Limite de 4.000 bytes.
- Some os dois campos e respeite o teto de 8.000 bytes. Não envie SSML em `input.ssml`.

## Rota 3 — Gemini API

Selecione `google-gemini-api` para `gemini-3.8-flash-tts` ou `gemini-3.8-flash-lite-tts` na versão `v1beta`. Sem SSML. Teste primeiro a voz limpa.

- `speech_metadata.style` recebe a direção breve de estilo.
- A fala pode receber eventos entre sinais angulares. O contrato inclui `<short pause>`, `<long pause>`, `<sigh>`, `<gasp>` e `<cough>`.
- Para diálogo, configure `speech_config.speakers` e identifique cada turno em `speech_metadata.speaker`. Use maiúsculas com moderação apenas na palavra que o autor enfatizou.

## Conferência

Compare a versão marcada com `scripts/verificar_falado.py`, `--motor` e `--limpo`. Confira também o tamanho dos campos externos, os limites da voz e a ordem dos turnos. A marcação não pode separar uma condição da ação, alterar as palavras ou encobrir um dado. Ouça os trechos críticos na voz escolhida.
