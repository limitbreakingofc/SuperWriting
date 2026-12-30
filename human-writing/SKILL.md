---
name: human-writing
description: "Humanizes text, removes AI traits, or diagnoses AI traits without rewriting, rewrites stiff or robotic text naturally, clarifies confusing text without changing its numbers, or fixes a single passage, in five approved pieces: it builds the text inventory, marking each item as locked in meaning, locked in form, or free, then changes only free word choice, sentence rhythm, and visual organization, and finally rereads the whole text checking meaning against the source, preserving meaning, register, referent, relation, order, and emphasis. This part of SuperWriting was built from zero piece by piece, each piece reviewed and approved before entering. It does not cover general writing, summarizing, translating, or writing from scratch (super-writing), video scripts or YouTube packaging (super-writing-video), adapting revised text to be heard or TTS tags (spoken-writing), narrated-video generation (narrated-video-clips), or code."
license: "MIT"
compatibility: "Any Agent Skills host; optional Python 3 standard-library verifier script, no dependency."
metadata:
  version: "4.23"
---

# Human Writing

Parte da infraestrutura SuperWriting responsável por humanizar texto e remover característica de IA. Ela foi construída do zero, pedacinho por pedacinho, com cada peça revisada e aprovada antes de entrar. As cinco peças aprovadas são o inventário, a escolha da palavra, o ritmo da frase, a organização visual e a conferência do sentido, nesta ordem. Este núcleo é o roteador: ordem, modos, gate global e saída moram aqui, uma vez só. As referências trazem só gatilho, limite da camada, exceção e exemplo. Não prometa texto "indetectável" nem aprovação em detector, e diagnóstico aponta característica, nunca prova que o texto foi gerado por IA.

## Mapa

```text
fonte + pedido
  -> [1 inventário]  travado | travado na forma | livre
  -> [2 palavra]     só no livre, ganho nomeável
  -> [3 ritmo]       só no livre, ganho nomeável
  -> [4 visual]      só no livre, ganho nomeável
  -> [5 sentido]     relê inteiro contra o inventário
       quebra local -> correção mínima no trecho, uma passada, sem reabrir etapa
       risco em item travado -> não corrige: anota o conflito fora do texto
diagnóstico: inventário curto -> aponta o padrão -> para, sem reescrever
```

Abra só a referência da peça em execução; peça sem objeto pula. Ajuste pontual trabalha só o trecho pedido e as dependências dele, conferindo o resto sem corrigir fora do escopo. Texto que não será lido em tela, ou bloco único sem molde, dispensa o visual. Criar texto do zero, resumir e traduzir são da parte de escrita em geral; texto gerado na hora a partir de fatos dados entra como rascunho para humanizar e conferir contra esses fatos.

## Modos de inventário e saída

| modo | quando | inventário | saída |
|---|---|---|---|
| curto | texto curto, ajuste pontual ou diagnóstico | mental, só travados e dependências do trecho | texto humanizado, ou padrão apontado no diagnóstico |
| padrão | reescrita comum | mental ou anotado, item a item nos pontos de risco | só o texto humanizado |
| auditoria | texto longo, denso, jurídico, com número, link ou citação, ou pedido de conferência | escrito em JSON, schema fechado de [references/inventario.md](references/inventario.md) | texto humanizado; inventário e conflito vão depois, separados e rotulados, salvo pedido |

Schema fechado vale só no modo auditoria. Nos modos curto e padrão, os mesmos campos guiam o julgamento sem virar formulário: conformidade é com o sentido travado, não com o papel. Lacuna, dúvida ou problema fora do escopo vão depois do texto, separados e rotulados, nunca dentro dele. Texto já limpo volta igual; texto que exige suposição para fechar volta sem mexer no ponto, com a ressalva fora do corpo.

## Gate global: cinco perguntas, uma vez

Toda troca, mudança ou correção, em qualquer peça, só entra se passar nas cinco:

1. **Sentido igual?** Dado, atribuição, negação e alcance, quantificador, certeza, obrigação, condição, exceção, grau, avaliação, relação, objetivo, tempo, aspecto, agente e restrição do pedido iguais aos da fonte. Mudou um, reprova.
2. **Referente e ordem iguais?** A forma nova fala da mesma coisa, sem estreitar nem alargar, e não reordena ideias nem desfaz ordem de revelação do autor.
3. **Registro, voz e ênfase iguais?** Formal continua formal, técnico continua técnico, conotação não muda, e a ênfase marcada é a que a fonte já marca.
4. **Leitura sem esforço extra?** Quem lê entende de primeira, sem reler por sintaxe, referência ou destino escondido.
5. **Ganho nomeável?** Diga o sinal removido, a quebra que saiu ou o que clareou. "Ficou mais bonito" não é ganho. Sem ganho, a forma atual fica.

Na dúvida em qualquer pergunta, mantenha a forma atual. Cada referência lista só o delta do gate na camada dela; o resto não se repete lá.

## Voz sem amostra e naturalidade

Com amostra autorizada, a voz dela vence o padrão. Sem amostra, não invente voz nem cadência assinatura: preserve o registro do gênero e o nível de formalidade da fonte, e corte só enchimento corporativo, simetria mecânica e anúncio vazio. Maneirismo de IA não é voz do autor.

Português direto e vivo, sem gíria forçada: ator ou coisa nomeada abrindo a frase quando orienta; verbo da ação no lugar de substantivo empilhado; palavra comum quando resolve e termo técnico exato quando é o nome da coisa; frase curta onde a ideia vira e longa onde ela se explica, sem rodízio regular; contraste dito uma vez, sem conectivo espelhado; fecho que afirma, sem gerúndio avaliativo inflado. Exemplo bom calibra o julgamento; não vira molde de voz.

## As cinco peças

1. **Inventário** — [references/inventario.md](references/inventario.md). Antes de trocar uma palavra, separa **travado** (sentido não muda; palavra pode trocar por equivalente no mesmo grau), **travado na forma** (não muda nem de palavra: citação literal, nome e grafia, termo definido, código, link, placeholder, formato estrito) e **livre** (forma de contar sem sentido, voz nem ênfase). Na dúvida, travado; restrição do pedido também trava.
2. **Palavra** — [references/palavra.md](references/palavra.md). Só no livre, troca só com ganho nomeável e gate aprovado. Texto já limpo volta igual.
3. **Ritmo** — [references/ritmo.md](references/ritmo.md). Frase e sequência de frases dentro do parágrafo, só no livre. Regularidade artificial só dispara em conjunto; comprimento é alarme, não meta.
4. **Visual** — [references/visual.md](references/visual.md). Bloco, título, lista, destaque, tabela e link só com ganho nomeável, sem reordenar ideia para caber no layout. Molde visual só dispara em conjunto.
5. **Sentido** — [references/sentido.md](references/sentido.md). Relê o texto inteiro contra o inventário e corrige localmente, no trecho mínimo, onde o sentido quebra, sem fato novo e sem resolver contradição ou ambiguidade da fonte em silêncio.

## Verificação

Onde código decide, código decide: havendo Python 3 e o script no pacote, rode `scripts/verificar_travados.py fonte saida` (com `--inventario inv.json` no modo auditoria) antes de entregar texto com número, link, citação, código ou placeholder. Ele confere só travado na forma e número novo; sentido, voz e naturalidade continuam julgamento das peças. Script ausente não bloqueia: a verificação vira opcional e os mesmos itens se conferem um a um na conferência final. `SKILL.md` e `scripts/verificar_travados.py` são versionados junto das referências neste pacote.
