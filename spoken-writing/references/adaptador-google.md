# Adaptador Google: três rotas incompatíveis

Só entra com motor nomeado sobre o texto limpo fechado (regras comuns em `SKILL.md`). Não inventa intenção nem muda palavra sem voltar ao núcleo e à aprovação. O Google tem **três rotas incompatíveis**: nomeie rota, modelo e voz antes de marcar.

## Rota 1 — Cloud TTS clássico (`google-cloud` / `google-cloud-chirp`)

| família | SSML | consequência |
|---|---|---|
| Standard, WaveNet, Neural2 | completo | Neural2 dá erro em SSML malformado; outras removem tag inválida |
| Studio | parcial | sem `<emphasis>`, `<mark>`, `<lang>` e `pitch` (erro) |
| Chirp 3 HD | parcial, síncrono | aceita `<break>`, `<say-as>`, `<sub>`, `<phoneme>`, `<prosody>`, `<p>`, `<s>`; ignora `<emphasis>` |

Pausa -> `<break>`; `<say-as>` só por exceção; sigla/nome ambíguo -> `<sub alias>` ou `<phoneme>` IPA; altura/ritmo -> `<prosody>`; `<emphasis>` só em família completa. No Chirp 3 HD, `[pause short]`, `[pause]`, `[pause long]` funcionam apenas em `markup` (nunca misture com SSML nem IPA/X-SAMPA). Limite síncrono: **5.000 bytes** em fronteira de frase.

## Rota 2 — Gemini-TTS na Cloud TTS API (`google-gemini-cloud`)

Modelos `gemini-2.5-flash-tts`, `gemini-2.5-pro-tts`, `gemini-3.1-flash-tts-preview`. **Sem SSML** (`input.ssml` retorna `INVALID_ARGUMENT`).
- **`prompt`** (≤ **4.000 bytes**): estilo curto reaproveitado (longo causa deriva).
- **`text`** (≤ **4.000 bytes**; `prompt + text` ≤ **8.000 bytes**): só texto literal; eventos inline entre colchetes (`[short pause]`, `[laughs]`, `[sigh]`, `[extremely fast]`). Single/multi-speaker (`2.5-flash-lite` só single).

## Rota 3 — Gemini 3.8 TTS na Gemini API (`google-gemini-api`)

Modelos `gemini-3.8-flash-tts` e `gemini-3.8-flash-lite-tts` (`v1beta`). **Sem SSML**.
- **`speech_metadata.style`**: frase curta reaproveitada; traço fixo resolve-se na voz.
- **Eventos inline:** `<short pause>`, `<long pause>`, `<sigh>`, `<gasp>`, `<cough>`.
- **Multi-speaker:** `speech_config.speakers` + turnos com `speech_metadata.speaker`. **Ênfase:** caixa alta só na palavra da fonte, com pontuação. Teste primeiro sem estilo; hesitação só se vier do autor.

## Exemplos

| intenção | Cloud Chirp (Rota 1) | Gemini Cloud (Rota 2) | Gemini 3.8 API (Rota 3) |
|---|---|---|---|
| pausa antes da conclusão | `O prazo fechou. <break time="700ms"/> Ninguém pediu revisão.` | `O prazo fechou. [short pause] Ninguém pediu revisão.` | `O prazo fechou. <long pause> Ninguém pediu revisão.` |
| ênfase em "nunca" | `Ele <prosody rate="92%">nunca</prosody> confirmou a venda.` | `Ele NUNCA confirmou a venda.` | `Ele NUNCA confirmou a venda.` |
| nome ambíguo | `<phoneme alphabet="ipa" ph="...">nome</phoneme>` testado | grafia falável testada | grafia falável testada |
| estilo / multi-speaker | voz + `<prosody>` | `prompt` curto + alias | `speech_metadata.style` + `speaker` |

Par contrário: `<short pause>` na Rota 2 ou `[short pause]` na Rota 3 quebram contratos; SSML/`<emphasis>` sem suporte viram marcação morta. Sem intenção declarada, entregue o texto limpo igual.

## Conferência

Rota/modelo/voz nomeados, sintaxe exclusiva, orçamento e linha de clareza respeitados, palavras iguais ao limpo, bytes em fronteira de frase e `verificar_falado.py --motor <rota> --limpo limpo.txt marcado.txt`.
