# Adaptador ElevenLabs: direção de atuação, não SSML

Só entra com motor nomeado sobre o texto limpo fechado (regras comuns em `SKILL.md`). Não inventa intenção nem muda palavra sem voltar ao núcleo e à aprovação. Nomeie modelo e voz antes de marcar; voz clonada exige voz própria ou consentimento documentado.

## Escolha de modelo

- **Eleven v4 / v3** (`elevenlabs-v4`, `elevenlabs-v3`): leitura expressiva com audio tags; no `v4`, *context stitching* emenda trechos longos sem quebra de ritmo ou timbre.
- **Multilingual v2** (`elevenlabs-v2`): mais estável para long-form neutro sem atuação.
- **Flash v2.5** (`elevenlabs-v2`): econômico para prévias de ritmo/pronúncia; revalide sempre o trecho crítico no modelo final.

## Modelos novos (`v4` e `v3`)

Sem SSML e sem `<break>`. Audio tags entre colchetes — `[whispers]`, `[sighs]`, `[short pause]`, `[long pause]` — entram coladas ao trecho que modificam. Pausa também por pontuação; ênfase por caixa alta só na palavra marcada pela fonte.

Tag fora do repertório da voz pode falhar ou exagerar. Estabilidade baixa reage mais à tag com risco de exagero; estabilidade alta pode ignorar direção. Velocidade extrema cobra naturalidade. Pronúncia no `v4` aceita IPA (`/…/`) só em item ambíguo testado; nomes recorrentes vão em dicionário de pronúncia do projeto. Fatie texto longo em fronteira de frase.

## Modelos antigos (`v2` e `Flash v2.5`) e números

Use `<break time="1.5s" />` (até 3 s) com parcimônia — excesso de pausas desestabiliza a leitura. Fonema SSML existe só no Flash v2 em inglês (não resolve português). Mantenha números e siglas por extenso vindos do núcleo: nunca delegue fato travado à normalização automática.

## Exemplos

| intenção | v4 / v3 | modelos antigos (`v2`) |
|---|---|---|
| pausa antes da conclusão | `O prazo fechou. [long pause] Ninguém pediu revisão.` | `O prazo fechou. <break time="1.0s" /> Ninguém pediu revisão.` |
| trecho sussurrado | `[whispers] Não abra a porta agora.` (se a voz suportar) | sem tag: volta para pontuação/palavra |
| ênfase em "nunca" | `Ele NUNCA confirmou a venda.` | `Ele NUNCA confirmou a venda.` |
| nome recorrente | `/ˈɡuːɡəl/` testado (`v4`) ou dicionário | dicionário de pronúncia confirmado |

Par contrário: `<break>` em `v4`/`v3` é lido ou ignorado; tag em toda frase vira teatro; respellar marca conhecida piora a leitura. Sem intenção declarada, entregue o texto limpo igual.

## Conferência

Confira: modelo, voz e consentimento (se clonada); sintaxe exclusiva do modelo; orçamento, linha de clareza e repertório da voz; números/siglas por extenso do núcleo; palavras iguais ao texto limpo (salvo caixa de ênfase); fatia em fronteira de frase; linter `verificar_falado.py --motor <modelo> --limpo limpo.txt marcado.txt`.
