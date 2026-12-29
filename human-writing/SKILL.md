---
name: human-writing
description: "Builds the inventory of a text before any word changes: it marks each item as locked in meaning, locked in form, or free, so later humanization changes only what is free. This part of SuperWriting is under construction piece by piece, and the inventory is its only approved piece so far. It does not cover general writing (super-writing), video scripts or YouTube packaging (super-writing-video), narrated-video generation (narrated-video-clips), or code."
license: "MIT"
compatibility: "Any Agent Skills host; no script required."
metadata:
  version: "4.16"
---

# Human Writing

Parte da infraestrutura SuperWriting responsável, no desenho final, por humanizar texto e remover característica de IA. Ela está sendo construída do zero, pedacinho por pedacinho: cada peça entra só depois de revisão e aprovação. Hoje a única peça aprovada é o inventário. Não trate esta parte como humanização completa e não prometa texto "indetectável" nem aprovação em detector.

## Inventário: primeiro, o que não pode mudar

Antes de trocar uma palavra, faça o inventário de [references/inventario.md](references/inventario.md). Ele separa cada item em **travado** (o sentido não muda; a palavra pode trocar por equivalente no mesmo grau), **travado na forma** (não muda nem de palavra: citação literal, nome e grafia, termo definido, código, link, placeholder, formato estrito) ou **livre** (forma de contar que não carrega sentido, voz nem ênfase). Na dúvida entre travado e livre, travado; restrição do pedido também trava.

O inventário é interno e proporcional ao risco. Ele não prova que o texto ficou humano; ele garante que a etapa seguinte não troque o que o texto diz. As próximas peças da humanização ainda não entraram nesta parte.
