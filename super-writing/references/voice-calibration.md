# Calibração ativa, perfil persistente e preservação por gênero

Consultar para montar perfil do zero (entrevista), gerenciar cartão CLI ou adaptar voz entre gêneros. Dispensar quando uma amostra simples bastar.

## Entrevista rápida (opcional)

Só quando faltar amostra e o autor pedir calibração (dispensar em ajuste pontual). Agrupe só o essencial:
1. **Reação concreta:** mostre 2–3 frases comuns da área e pergunte o que soa falso e como ele diria.
2. **Posição:** que erro do público mais corrige e que conselho genérico evita.
3. **Substituição:** duas versões curtas do mesmo fato (seca vs conversada) para ele escolher e ajustar.

## Perfil editável e CLI

Separe confirmados de hipóteses (`perspectiva | público | registro | vocabulário | humor | ritmo | aberturas/fechamentos | exemplos curtos | regras fixas | tendências (2+ amostras) | observações | evitar`). Só confirmação explícita vira regra fixa; registre variação por canal.

Com Python: `scripts/voice_profile.py` (`criar`, `atualizar`, `promover`, `prompt`, `comparar`) gera JSON com baseline de `analyze.py` e exporta cartão (~150–250 tokens). Sem perfil, `scripts/analyze.py --against RASCUNHO AMOSTRAS...` dá diagnóstico pontual.

## Preservação por gênero

| Gênero | Preservar sempre | O que estraga se mexer demais |
| :--- | :--- | :--- |
| E-mail / chat | Direto ao ponto, tom relacional, abreviações naturais | Formalizar demais ou estruturar como artigo |
| Relatório executivo | Conclusão primeiro, números exatos, recomendações | Diluir síntese com narrativa longa |
| Docs técnica / API | Parâmetros, termos exatos, ordem previsível | Trocar termo técnico por sinônimo "leve" |
| Revisão de código / PR | Foco no defeito, escopo objetivo, código intacto | Suavizar até esconder o erro |
| Didático | Progressão familiar -> técnico e exemplos concretos | Cortar etapas intermediárias |
| Acadêmico / científico | Metodologia, limites, citações, cautela epistêmica | Virar hipótese cautelosa em certeza absoluta |
| Post / campanha | Ângulo claro, promessa fiel, ritmo de tela | Chavão motivacional ou *broetry* mecânica |
| Proposta comercial | Problema do cliente, escopo, preço, condição real | Adjetivo no lugar de prova |
| Ficção / literário | Subtexto, detalhe sensorial, pausa, ritmo | Explicar emoções ou cortar atmosfera |
| Microcopy / docstring | Consistência terminológica, brevidade, ação clara | Variar rótulos ou inventar humor em erro |

## Consentimento e completude

Perfil de voz é dado pessoal: exige autorização explícita (onde fica, quem lê, como altera/apaga). O CLI exige `--confirmar-destino` em repo git e `--sobrescrever` (com backup `.bak`) para não sobrescrever em silêncio; nunca salve perfil real dentro da skill. `completude` conta fontes e campos vazios (alta 3+, média 2, baixa 1/0): campo vazio não é traço neutro; n-grama entra no máximo como observação.
