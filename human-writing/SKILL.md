---
name: human-writing
description: "Humanizes text, removes AI traits, or diagnoses AI traits without rewriting, in five approved pieces: it builds the text inventory, marking each item as locked in meaning, locked in form, or free, then changes only free word choice, sentence rhythm, and visual organization, and finally rereads the whole text checking meaning against the source, preserving meaning, register, referent, relation, order, and emphasis. This part of SuperWriting was built from zero piece by piece, each piece reviewed and approved before entering. It does not cover general writing, summarizing, translating, or writing from scratch (super-writing), video scripts or YouTube packaging (super-writing-video), narrated-video generation (narrated-video-clips), or code."
license: "MIT"
compatibility: "Any Agent Skills host; no script required."
metadata:
  version: "4.20"
---

# Human Writing

Parte da infraestrutura SuperWriting responsável por humanizar texto e remover característica de IA. Ela foi construída do zero, pedacinho por pedacinho, com cada peça revisada e aprovada antes de entrar. As cinco peças aprovadas são o inventário, a escolha da palavra, o ritmo da frase, a organização visual e a conferência do sentido, nesta ordem. Não prometa texto "indetectável" nem aprovação em detector, e diagnóstico aponta característica, nunca prova que o texto foi gerado por IA.

A ordem é fixa, mas peça sem objeto pula: ajuste pontual trabalha só o trecho pedido e as dependências dele, conferindo o resto sem corrigir fora do escopo; texto que não será lido em tela, ou bloco único sem molde, dispensa o visual; diagnóstico aponta o padrão e para, sem reescrever, com inventário curto do trecho. Criar texto do zero, resumir e traduzir são da parte de escrita em geral; aqui, texto gerado na hora a partir de fatos dados entra como rascunho para humanizar e conferir contra esses fatos. Entregue o texto humanizado; lacuna, dúvida ou problema fora do escopo vão depois do texto, separados e rotulados, nunca dentro dele.

## Inventário: primeiro, o que não pode mudar

Antes de trocar uma palavra, faça o inventário de [references/inventario.md](references/inventario.md). Ele separa cada item em **travado** (o sentido não muda; a palavra pode trocar por equivalente no mesmo grau), **travado na forma** (não muda nem de palavra: citação literal, nome e grafia, termo definido, código, link, placeholder, formato estrito) ou **livre** (forma de contar que não carrega sentido, voz nem ênfase). Na dúvida entre travado e livre, travado; restrição do pedido também trava.

O inventário é interno e proporcional ao risco. Ele não prova que o texto ficou humano; ele garante que a etapa seguinte não troque o que o texto diz.

## Palavra: depois do inventário, só no livre

Com o inventário pronto, escolha a palavra por [references/palavra.md](references/palavra.md): varra só o livre, troque só com ganho nomeável e candidata aprovada no teste de sentido, referente, registro e carga, compreensão e ganho. Na dúvida, mantenha a palavra atual; texto já limpo volta igual. Esta peça não reorganiza parágrafo nem ordem de ideias.

## Ritmo: depois da palavra, só no livre

Com a palavra escolhida, acerte o ritmo por [references/ritmo.md](references/ritmo.md): frase e sequência de frases dentro do parágrafo, quebrando, fundindo ou reordenando oração só com ganho nomeável e sem mudar sentido, relação, ênfase nem referência. Regularidade artificial só dispara em conjunto; comprimento é alarme, não meta. Na dúvida, mantenha o desenho atual. Esta peça não quebra nem funde parágrafo nem cria título ou lista: isso é a organização visual, a peça seguinte.

## Visual: depois do ritmo, só no livre

Com o ritmo acertado, organize a página por [references/visual.md](references/visual.md): bloco, título, lista, destaque, tabela e link só com ganho nomeável e sem mudar sentido, ordem das ideias nem ênfase. Visual antes da palavra é maquiagem; molde visual só dispara em conjunto. Na dúvida, mantenha a forma atual. Esta peça não reordena ideia para caber no layout.

## Sentido: por último, reler o texto inteiro

Com o visual organizado, confira o sentido por [references/sentido.md](references/sentido.md): releia o texto inteiro contra o inventário e corrija só onde o sentido quebra, sem fato novo e sem resolver contradição ou ambiguidade da fonte em silêncio. Problema de palavra, ritmo ou visual volta à peça dona dele. Texto que já faz sentido volta igual.
