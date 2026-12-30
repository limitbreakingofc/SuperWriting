# Adaptador Google: três rotas que não se misturam

Só entra com motor nomeado, sobre o texto limpo fechado (regras comuns de orçamento, clareza, reação, respelling e linter em `SKILL.md`, seção *Intenção e adaptador*). Não inventa intenção nem muda palavra sem voltar ao núcleo e à aprovação.

O Google expõe **três contratos de voz incompatíveis** (dois dentro do próprio Gemini-TTS). Misturar sintaxe entre eles gera erro ou áudio mudo/lido ao pé da letra. Nomeie rota, modelo e voz antes de marcar, e reconfira a documentação oficial quando o suporte importar.

## Rota 1 — Cloud TTS clássico (`google-cloud` / `google-cloud-chirp`)

Vozes Standard, WaveNet, Neural2, Studio e Chirp 3 HD. O suporte SSML varia por família:

| família | SSML | consequência |
|---|---|---|
| Standard, WaveNet, Neural2 | completo | Neural2 devolve erro em SSML malformado; as outras removem tag inválida em silêncio |
| Studio | parcial | sem `<emphasis>`, `<mark>`, `<lang>` e `pitch`; tag não suportada devolve erro |
| Chirp 3 HD | parcial, só síncrono | aceita `<break>`, `<say-as>`, `<sub>`, `<phoneme>`, `<prosody>`, `<p>`, `<s>`; o resto ignora em silêncio, inclusive `<emphasis>` |

Tradução: pausa vira `<break>` entre frases; `<say-as>` é exceção (números já saíram por extenso no núcleo); sigla/nome ambíguo usa `<sub alias>` ou `<phoneme>` em IPA; altura/ritmo usa `<prosody>`; `<emphasis>` só em família completa.

No Chirp 3 HD há alternativa fora do SSML: `[pause short]`, `[pause]` e `[pause long]` apenas no campo `markup`, **nunca** misturados com SSML na mesma requisição; pronúncia customizada em IPA/X-SAMPA também é incompatível com SSML no mesmo envio. Limite síncrono: **5.000 bytes** (fatie em fronteira de frase).

## Rota 2 — Gemini-TTS na Cloud TTS API (`google-gemini-cloud`)

Modelos `gemini-2.5-flash-tts`, `gemini-2.5-pro-tts` e `gemini-3.1-flash-tts-preview` (verifique avisos de descontinuação vigentes antes de fixar modelo em produção). **Sem SSML**: preencher `input.ssml` retorna `INVALID_ARGUMENT`.

- **Estilo sustentado** no campo **`prompt`** (teto de **4.000 bytes**): direção curta reaproveitada igual entre trechos; instrução longa causa deriva de voz.
- **Transcrição literal** no campo **`text`** (teto de **4.000 bytes**; `prompt + text` ≤ **8.000 bytes**): instrução de atuação dentro de `text` vaza para o áudio.
- **Eventos pontuais inline** entre **colchetes**: `[short pause]`, `[laughs]`, `[sigh]`, `[extremely fast]`.
- Suporta single e multi-speaker (em `2.5-flash`, `2.5-pro` e `3.1-flash`; `2.5-flash-lite` é só single).

## Rota 3 — Gemini 3.8 TTS na Gemini API / AI Studio / Vertex (`google-gemini-api`)

Modelos `gemini-3.8-flash-tts` e `gemini-3.8-flash-lite-tts` (via `v1beta` na Gemini API / Agent Platform). **Sem SSML**.

- **Estilo do turno** em **`speech_metadata.style`**: frase curta reaproveitada igual entre turnos; traço fixo de voz resolve-se escolhendo a voz.
- **Eventos pontuais inline** entre **colchetes angulares**: `<short pause>`, `<long pause>`, `<sigh>`, `<gasp>`, `<cough>`.
- **Multi-speaker**: declare cada falante em `speech_config.speakers` e passe cada turno como item separado com `speech_metadata.speaker` e `style` opcional.
- **Ênfase**: caixa alta só na palavra que a fonte marca, acompanhada de pontuação (exclusiva desta versão).

Em ambas as rotas Gemini, hesitação só entra se for do autor ou do registro, nunca plantada. Teste primeiro sem estilo: a maioria dos trechos não precisa.

## Exemplos no ponto de decisão

| intenção | Cloud Chirp (Rota 1) | Gemini Cloud (Rota 2) | Gemini 3.8 API (Rota 3) |
|---|---|---|---|
| pausa longa antes da conclusão | `O prazo fechou. <break time="700ms"/> Ninguém pediu revisão.` (ou `[pause long]` em `markup`) | `O prazo fechou. [short pause] Ninguém pediu revisão.` | `O prazo fechou. <long pause> Ninguém pediu revisão.` |
| ênfase em "nunca" | `Ele <prosody rate="92%">nunca</prosody> confirmou a venda.` | `Ele NUNCA confirmou a venda.` | `Ele NUNCA confirmou a venda.` |
| nome difícil ambíguo | `<phoneme alphabet="ipa" ph="...">nome</phoneme>` testado | grafia falável como hipótese testada | grafia falável como hipótese testada |
| estilo grave / multi-speaker | voz adequada + `<prosody>` | `prompt` curto + alias por falante | `speech_metadata.style` + `speaker` por turno |

Par contrário: usar `<short pause>` na Rota 2 ou `[short pause]` na Rota 3 mistura contratos incompatíveis; SSML completo no Chirp é ignorado em silêncio; `<emphasis>` sem suporte vira marcação morta. Sem intenção declarada, a versão do motor é o texto limpo igual.

## Conferência

- [ ] rota (1, 2 ou 3), modelo e voz nomeados antes de marcar; sintaxe exclusiva da rota
- [ ] nenhum SSML nas rotas Gemini; nenhuma mistura de SSML com `[pause ...]` no Chirp
- [ ] orçamento respeitado; linha de clareza limpa; palavras iguais às do texto limpo (salvo caixa de ênfase)
- [ ] estilo/prompt curto e reaproveitado; nenhum traço fixo pedido no estilo
- [ ] limite de bytes respeitado (5.000 no Cloud clássico; 4.000 no `text` e 4.000 no `prompt` da Rota 2), fatiando em fronteira de frase
- [ ] linter rodado: `verificar_falado.py --motor <rota> --limpo limpo.txt marcado.txt`
