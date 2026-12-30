---
name: spoken-writing
description: "Adapts already revised text to be heard by a human narrator or a text-to-speech engine, preserving meaning, register, and emphasis: it sets the listening contract and spoken inventory, works on orientation, breathing, and speakable word choice, checks the whole by a first listening, and only when an engine is named translates declared intention into that engine's tags (Google, ElevenLabs, or Muse). It does not humanize text for the page (human-writing), write from scratch, summarize, or translate (super-writing), create video scripts, hooks, or YouTube packaging (super-writing-video), clone voices, or promise that an engine will obey pause, emphasis, or pronunciation."
license: "MIT"
compatibility: "Any Agent Skills host; optional Python 3 standard-library verifier script, no dependency."
metadata:
  version: "4.25"
---

# Spoken Writing

## Objetivo

**Texto narrado que soa humano e se entende de primeira, com qualidade excelente de leitura e voz.** Recebe o texto já revisado pela escrita em geral — humanizado para a página quando o destino pede — e trabalha em cima dele: orientação, ritmo e palavra para a boca, texto limpo pronto para ler, e tags só quando um motor é nomeado. Não refaz o trabalho das irmãs; texto que nasce para o ouvido não passa pela organização visual da página.

## Balizas: aplicadas, não decorativas

Toda entrega confere as seis; baliza quebrada bloqueia ou volta para a dona:

1. **Sentido intacto.** Dado, atribuição, negação, condição e grau iguais aos do texto revisado.
2. **Uma escuta basta.** Quem ouve uma vez, sem voltar e sem ver, sabe de quem e do que se fala.
3. **Boca sem tropeço.** Fôlego, pronúncia e palavra que o ouvido reconhece sem ver.
4. **Naturalidade acima de técnica.** Regra só dispara onde há tropeço real; sem tropeço, texto volta igual. Nada de pausa, ênfase, hesitação ou emoção por cota — é isso que artificializa.
5. **Texto carrega, tag empurra.** Marcação só onde o texto sozinho não carrega, e só com motor nomeado.
6. **Sem promessa de motor.** Pausa, ênfase e pronúncia são intenção declarada; quem prova é a escuta do áudio gerado.

Este núcleo é o roteador — mapa, modos, gate e fronteira uma vez só; as referências trazem só gatilho, limite da camada, exceção e exemplo.

## Mapa e grafo

```text
super-writing cria / human-writing revisa e humaniza
  -> spoken-writing recebe o texto revisado e trabalha em cima dele
texto revisado + pedido
  -> [0 contrato de escuta] quem ouve | uma vez? | tela? | duração | humano/TTS | registro
  -> [1 inventário falado] travado | travado na forma | livre | risco sonoro
  -> [2 orientação]        quadro | atribuição | virada | fronteira de cena | um nome por coisa | fecho
  -> [3 respiração]        fôlego | fechar o que abriu | ritmo variado | surpresa pousada | pontuação-direção
  -> [4 palavra falável]   número por extenso | sigla normal | respelling hipótese | cacofonia
  -> [5 escuta]            primeira passagem contra o inventário + verificador
       tropeço local -> correção mínima no trecho, uma passada, sem reabrir etapa
       risco em item travado -> não corrige: anota o conflito fora do texto
  => TEXTO LIMPO pronto para ler   (para aqui sem motor pedido)
  -> [6 adaptador só com motor nomeado] Google | ElevenLabs | Muse
       orçamento de tags + linha de clareza limpa + linter do adaptador
  -> [7 prova só se for gerar] aprovação exata -> prévia/A-B -> transcrição -> correção no trecho
diagnóstico: contrato curto -> aponta onde o ouvido tropeça -> para, sem reescrever
```

Abra só a referência da peça em execução; peça sem objeto pula. Ajuste pontual trabalha só o trecho pedido e suas dependências, conferindo o resto sem corrigir fora do escopo. Cada regra nomeia a restrição de escuta de onde nasceu e quando não dispara; fato travado e restrição vencem a regra.

## Peças e arquivos

Ordem de execução:

1. **Contrato + inventário falado** — [references/contrato-inventario.md](references/contrato-inventario.md). Para quem soa, o que não muda, risco sonoro.
2. **Orientação** — [references/orientacao.md](references/orientacao.md). O mapa que o ouvido recebe no lugar da página.
3. **Respiração** — [references/respiracao.md](references/respiracao.md). Fôlego, ritmo variado, pontuação-direção, ênfase como intenção.
4. **Palavra falável** — [references/palavra-falavel.md](references/palavra-falavel.md). Palavra que a boca diz e o ouvido reconhece sem ver.
5. **Escuta + verificador** — [references/escuta.md](references/escuta.md), `scripts/verificar_falado.py`. Código caça o mecânico; ouvido julga o resto.
6. **Adaptador Google** — [references/adaptador-google.md](references/adaptador-google.md). Cloud com SSML por família de voz; Gemini sem SSML, estilo curto e evento inline. Rotas separadas.
7. **Adaptador ElevenLabs** — [references/adaptador-elevenlabs.md](references/adaptador-elevenlabs.md). Tag de atuação nos modelos novos; pausa comedida só nos antigos.
8. **Adaptador Muse** — [references/adaptador-muse.md](references/adaptador-muse.md). Texto puro: intenção em pontuação, quebra e palavra.
9. **Prova** — [references/prova.md](references/prova.md). Só ao gerar: aprovação exata, prévia/A-B por risco, transcrição.
10. **Eval** — `tests/`. Compreensão após uma escuta, lembrança, tropeço, transcrição, preferência cega. Detector não é alvo.

## Modos e saída

| modo | quando | inventário | saída |
|---|---|---|---|
| curto | áudio de conversa, recado, ajuste pontual | mental: travados, risco sonoro, dependências | só o texto limpo |
| padrão | narração, podcast, apresentação, vídeo sem embalagem | mental ou anotado nos pontos de risco | texto limpo; marcação só com motor nomeado |
| auditoria | número/nome decisivo, duração fechada, TTS, pedido de conferência | JSON, schema de [references/contrato-inventario.md](references/contrato-inventario.md) | texto limpo; inventário, risco e conflito depois, rotulados, salvo pedido |
| diagnóstico | apontar onde o ouvido tropeça | contrato e inventário curtos | padrão apontado, sem reescrever |

Saída padrão: texto limpo, sem marcação. Versão marcada deriva dele, mesmas palavras, só com motor nomeado; divergência de palavra entre versões bloqueia a entrega. Lacuna e problema fora do escopo vão depois do texto, rotulados, nunca dentro dele. Texto já falável volta igual.

## Gate falado: cinco perguntas, uma vez

Toda troca, quebra ou marcação só entra se passar nas cinco:

1. **Sentido igual?** Dado, número, atribuição, negação, condição, certeza, grau, relação e restrição iguais aos do texto revisado.
2. **Referente claro numa escuta?** Quem ouve uma vez, sem voltar e sem ver, sabe de quem e do que se fala.
3. **Cabe no fôlego?** Uma ideia por grupo de respiração, pausa onde a ideia vira, sem picotar por cota.
4. **Pronúncia sem ambiguidade?** Narrador ou motor lê número, sigla, nome e símbolo sem tropeçar nem adivinhar.
5. **Ganho ouvido nomeável?** O tropeço que saiu, a virada que clareou, a pausa que pousou. "Soou mais bonito" não é ganho.

Na dúvida, mantenha a forma atual. Cada referência lista só o delta do gate na sua camada.

## Fronteira com as irmãs

| pedido | dona |
|---|---|
| humanizar para a página, organizar visual | `human-writing` |
| adaptar texto revisado para ouvir: áudio, narração, podcast, apresentação, TTS | `spoken-writing` |
| roteiro de vídeo, gancho, retenção, CTA, embalagem, par diretor/narração | `super-writing-video` |
| criar, resumir, traduzir | `super-writing` |

Característica de IA que sobrou volta para a human-writing; gancho que falta é da peça de vídeo. Sem amostra do autor, não invente voz, gíria, hesitação nem intimidade: mandam o registro do gênero e a formalidade do texto revisado.

## Intenção e adaptador

O núcleo declara intenção — pausa, ênfase, pronúncia, forma do número, ritmo, estilo do turno. O adaptador traduz para a sintaxe do motor nomeado ou declara que não há tradução, e a intenção volta para pontuação e palavra. Pausa tem três sintaxes incompatíveis e uma forma portátil: a pontuação. Sintaxe de um motor nunca vaza para o texto limpo nem para outro motor; adaptador não inventa intenção nem muda palavra sem voltar ao núcleo e à aprovação.

Marcação comum aos adaptadores, uma vez só: orçamento — tag só onde o texto sozinho não carrega, uma ou duas por ponto, nunca três, colada nas palavras que colore; energia de base não é tag, tag é pico, contraste espaçado vence intensidade constante e trecho baixo pede retorno. Linha de clareza limpa: número, data, preço, nome decisivo e palavra-chave sem tag dentro. Reação rara e espaçada, nunca sobre número, oferta ou tema sensível, sem encenação ou música. Respelling cirúrgico, hipótese até o ouvido confirmar; marca e sigla normais primeiro. Linter: incompatível, excesso, repetição e tag em linha de clareza são erro; aviso exige justificativa.
