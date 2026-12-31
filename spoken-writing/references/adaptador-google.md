# Adaptador Google: três rotas incompatíveis

Só entra com motor nomeado sobre o texto limpo fechado (orçamento, linha de clareza, reação, respelling e linter em `SKILL.md`). Não inventa intenção nem muda palavra sem voltar ao núcleo e à aprovação.

O Google expõe **três rotas incompatíveis**; misturar sintaxe causa erro ou áudio lido literalmente. Nomeie rota, modelo e voz antes de marcar e confira a documentação oficial quando o suporte importar.

## Rota 1 — Cloud TTS clássico (`google-cloud` / `google-cloud-chirp`)

| família | SSML | consequência |
|---|---|---|
| Standard, WaveNet, Neural2 | completo | Neural2 dá erro em SSML malformado; outras removem tag inválida em silêncio |
| Studio | parcial | sem `<emphasis>`, `<mark>`, `<lang>` e `pitch`; tag não suportada dá erro |
| Chirp 3 HD | parcial, síncrono | aceita `<break>`, `<say-as>`, `<sub>`, `<phoneme>`, `<prosody>`, `<p>`, `<s>`; ignora `<emphasis>` e o resto em silêncio |

Tradução: pausa -> `<break>` entre frases; `<say-as>` só por exceção (números já saem por extenso); sigla/nome ambíguo -> `<sub alias>` ou `<phoneme>` IPA; altura/ritmo -> `<prosody>`; `<emphasis>` só em família completa.

Chirp 3 HD aceita alternativa fora do SSML no campo `markup`: `[pause short]`, `[pause]`, `[pause long]` — nunca misture com SSML nem com IPA/X-SAMPA na mesma requisição. Limite síncrono: **5.000 bytes** (fatie em fronteira de frase).

## Rota 2 — Gemini-TTS na Cloud TTS API (`google-gemini-cloud`)

Modelos `gemini-2.5-flash-tts`, `gemini-2.5-pro-tts` e `gemini-3.1-flash-tts-preview`. **Sem SSML** (`input.ssml` retorna `INVALID_ARGUMENT`).
- **Estilo sustentado** em **`prompt`** (≤ **4.000 bytes**): direção curta e reaproveitada igual entre trechos; instrução longa gera deriva de voz.
- **Texto literal** em **`text`** (≤ **4.000 bytes**; `prompt + text` ≤ **8.000 bytes**): direção dentro de `text` vaza para o áudio.
- **Eventos inline** entre colchetes: `[short pause]`, `[laughs]`, `[sigh]`, `[extremely fast]`. Single ou multi-speaker (`2.5-flash-lite` só single).

## Rota 3 — Gemini 3.8 TTS na Gemini API / AI Studio / Vertex (`google-gemini-api`)

Modelos `gemini-3.8-flash-tts` e `gemini-3.8-flash-lite-tts` (`v1beta`). **Sem SSML**.
- **Estilo do turno** em **`speech_metadata.style`**: frase curta reaproveitada; traço fixo resolve-se na voz.
- **Eventos inline** em colchetes angulares: `<short pause>`, `<long pause>`, `<sigh>`, `<gasp>`, `<cough>`.
- **Multi-speaker**: declare falantes em `speech_config.speakers` e passe turnos com `speech_metadata.speaker` e `style` opcional.
- **Ênfase**: caixa alta só na palavra marcada pela fonte, com pontuação.

Em ambas as rotas Gemini, hesitação só se vier do autor; teste primeiro sem estilo.

## Exemplos

| intenção | Cloud Chirp (Rota 1) | Gemini Cloud (Rota 2) | Gemini 3.8 API (Rota 3) |
|---|---|---|---|
| pausa antes da conclusão | `O prazo fechou. <break time="700ms"/> Ninguém pediu revisão.` | `O prazo fechou. [short pause] Ninguém pediu revisão.` | `O prazo fechou. <long pause> Ninguém pediu revisão.` |
| ênfase em "nunca" | `Ele <prosody rate="92%">nunca</prosody> confirmou a venda.` | `Ele NUNCA confirmou a venda.` | `Ele NUNCA confirmou a venda.` |
| nome ambíguo | `<phoneme alphabet="ipa" ph="...">nome</phoneme>` testado | grafia falável testada | grafia falável testada |
| estilo / multi-speaker | voz + `<prosody>` | `prompt` curto + alias | `speech_metadata.style` + `speaker` |

Par contrário: usar `<short pause>` na Rota 2 ou `[short pause]` na Rota 3 quebra contratos; SSML completo ou `<emphasis>` no Chirp viram marcação morta. Sem intenção declarada, entregue o texto limpo igual.

## Conferência

Confira: rota/modelo/voz nomeados; sintaxe exclusiva da rota (zero SSML nas rotas Gemini; zero mistura SSML/`[pause]` no Chirp); orçamento, linha de clareza e palavras idênticas ao limpo (salvo caixa de ênfase); limites de bytes respeitados em fronteira de frase; linter `verificar_falado.py --motor <rota> --limpo limpo.txt marcado.txt`.
