---
name: human-writing
description: "Humanizes word choice and sentence rhythm after building the text inventory: it marks each item as locked in meaning, locked in form, or free, then changes only free words and sentence design that carry AI traits, preserving meaning, register, referent, relation, and emphasis. This part of SuperWriting is under construction piece by piece, and the inventory, word choice, and sentence rhythm are its approved pieces so far. It does not cover general writing (super-writing), video scripts or YouTube packaging (super-writing-video), narrated-video generation (narrated-video-clips), or code."
license: "MIT"
compatibility: "Any Agent Skills host; no script required."
metadata:
  version: "4.18"
---

# Human Writing

Parte da infraestrutura SuperWriting responsável, no desenho final, por humanizar texto e remover característica de IA. Ela está sendo construída do zero, pedacinho por pedacinho: cada peça entra só depois de revisão e aprovação. Hoje as peças aprovadas são o inventário, a escolha da palavra e o ritmo da frase. Não trate esta parte como humanização completa e não prometa texto "indetectável" nem aprovação em detector.

## Inventário: primeiro, o que não pode mudar

Antes de trocar uma palavra, faça o inventário de [references/inventario.md](references/inventario.md). Ele separa cada item em **travado** (o sentido não muda; a palavra pode trocar por equivalente no mesmo grau), **travado na forma** (não muda nem de palavra: citação literal, nome e grafia, termo definido, código, link, placeholder, formato estrito) ou **livre** (forma de contar que não carrega sentido, voz nem ênfase). Na dúvida entre travado e livre, travado; restrição do pedido também trava.

O inventário é interno e proporcional ao risco. Ele não prova que o texto ficou humano; ele garante que a etapa seguinte não troque o que o texto diz.

## Palavra: depois do inventário, só no livre

Com o inventário pronto, escolha a palavra por [references/palavra.md](references/palavra.md): varra só o livre, troque só com ganho nomeável e candidata aprovada no teste de sentido, referente, registro e carga, compreensão e ganho. Na dúvida, mantenha a palavra atual; texto já limpo volta igual. Esta peça não reorganiza parágrafo nem ordem de ideias.

## Ritmo: depois da palavra, só no livre

Com a palavra escolhida, acerte o ritmo por [references/ritmo.md](references/ritmo.md): frase e sequência de frases dentro do parágrafo, quebrando, fundindo ou reordenando oração só com ganho nomeável e sem mudar sentido, relação, ênfase nem referência. Regularidade artificial só dispara em conjunto; comprimento é alarme, não meta. Na dúvida, mantenha o desenho atual. Esta peça não quebra nem funde parágrafo nem cria título ou lista: a organização visual ainda não entrou.
