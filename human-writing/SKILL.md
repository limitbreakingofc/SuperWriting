---
name: human-writing
description: "Humanizes text, removes AI traits, or diagnoses AI traits without rewriting, rewrites stiff or robotic text naturally, clarifies confusing text without changing its numbers, or fixes a single passage, in five approved pieces: it builds the text inventory, marking each item as locked in meaning, locked in form, or free, then changes only free word choice, sentence rhythm, and visual organization, and finally rereads the whole text checking meaning against the source, preserving meaning, register, referent, relation, order, and emphasis. This part of SuperWriting was built from zero piece by piece, each piece reviewed and approved before entering. It does not cover general writing, summarizing, translating, or writing from scratch (super-writing), video scripts or YouTube packaging (super-writing-video), narrated-video generation (narrated-video-clips), or code."
license: "MIT"
compatibility: "Any Agent Skills host; optional Python 3 standard-library verifier script, no dependency."
metadata:
  version: "4.21"
---

# Human Writing

Parte da infraestrutura SuperWriting responsável por humanizar texto e remover característica de IA. Ela foi construída do zero, pedacinho por pedacinho, com cada peça revisada e aprovada antes de entrar. As cinco peças aprovadas são o inventário, a escolha da palavra, o ritmo da frase, a organização visual e a conferência do sentido, nesta ordem. Não prometa texto "indetectável" nem aprovação em detector, e diagnóstico aponta característica, nunca prova que o texto foi gerado por IA.

## Mapa

```text
fonte + pedido
  -> [1 inventário]  travado | travado na forma | livre   (schema fechado)
  -> [2 palavra]     só no livre, ganho nomeável
  -> [3 ritmo]       só no livre, ganho nomeável
  -> [4 visual]      só no livre, ganho nomeável
  -> [5 sentido]     relê inteiro contra o inventário
       problema de palavra/ritmo/visual -> volta à peça dona
       item travado na forma -> verificador determinístico, quando houver script
diagnóstico: inventário curto -> aponta o padrão -> para, sem reescrever
```

Abra só a referência da peça em execução; peça sem objeto pula. Ajuste pontual trabalha só o trecho pedido e as dependências dele, conferindo o resto sem corrigir fora do escopo. Texto que não será lido em tela, ou bloco único sem molde, dispensa o visual. Criar texto do zero, resumir e traduzir são da parte de escrita em geral; aqui, texto gerado na hora a partir de fatos dados entra como rascunho para humanizar e conferir contra esses fatos. Entregue o texto humanizado; lacuna, dúvida ou problema fora do escopo vão depois do texto, separados e rotulados, nunca dentro dele.

## As cinco peças

1. **Inventário** — [references/inventario.md](references/inventario.md). Antes de trocar uma palavra, separa **travado** (sentido não muda; palavra pode trocar por equivalente no mesmo grau), **travado na forma** (não muda nem de palavra: citação literal, nome e grafia, termo definido, código, link, placeholder, formato estrito) e **livre** (forma de contar sem sentido, voz nem ênfase). Na dúvida, travado; restrição do pedido também trava. Registro escrito usa o schema fechado da peça, estado que passa de peça em peça.
2. **Palavra** — [references/palavra.md](references/palavra.md). Só no livre, troca só com ganho nomeável e candidata aprovada no teste da peça. Na dúvida, a palavra atual fica; texto já limpo volta igual.
3. **Ritmo** — [references/ritmo.md](references/ritmo.md). Frase e sequência de frases dentro do parágrafo, só no livre e com ganho nomeável. Regularidade artificial só dispara em conjunto; comprimento é alarme, não meta.
4. **Visual** — [references/visual.md](references/visual.md). Bloco, título, lista, destaque, tabela e link só com ganho nomeável, sem reordenar ideia para caber no layout. Molde visual só dispara em conjunto.
5. **Sentido** — [references/sentido.md](references/sentido.md). Relê o texto inteiro contra o inventário e corrige só onde o sentido quebra, sem fato novo e sem resolver contradição ou ambiguidade da fonte em silêncio.

## Verificação

Onde código decide, código decide: havendo Python 3, rode `scripts/verificar_travados.py fonte saida` (com `--inventario inv.json` quando o inventário estiver escrito) antes de entregar texto com número, link, citação, código ou placeholder. Ele confere só travado na forma e número novo; sentido, voz e naturalidade continuam julgamento das peças. Sem script, confira os mesmos itens um a um na conferência final de cada peça.
