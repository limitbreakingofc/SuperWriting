# Calibração ativa, perfil persistente e preservação por gênero

Consultar para montar perfil do zero, gerenciar cartão CLI ou adaptar voz entre gêneros. Dispensar quando uma amostra simples bastar.

## Entrevista rápida e perfil CLI

Só quando faltar amostra e o autor pedir calibração (dispensar em ajuste pontual): (1) mostre 2–3 frases da área e pergunte o que soa falso e como diria; (2) pergunte que erro do público mais corrige e que conselho genérico evita; (3) compare versão seca vs conversada do mesmo fato.

Separe confirmados de hipóteses (`perspectiva | público | registro | vocabulário | humor | ritmo | aberturas/fechamentos | exemplos | regras fixas | tendências (2+ amostras) | observações | evitar`). Só confirmação explícita vira regra fixa; registre variação por canal. CLI: `scripts/voice_profile.py` (`criar`, `atualizar`, `promover`, `prompt`, `comparar`) exporta cartão (~150–250 tokens); sem perfil, use `scripts/analyze.py --against RASCUNHO AMOSTRAS...`.

Perfil é dado pessoal: exige consentimento explícito (onde fica, quem lê, como apaga), `--confirmar-destino` em repo git e `--sobrescrever` com backup `.bak`; nunca salve dentro da skill. `completude` conta fontes (alta 3+, média 2, baixa 1/0): campo vazio não é traço neutro; n-grama fica só como observação.

## Preservação por gênero

| Gênero | Preservar | Não fazer |
| :--- | :--- | :--- |
| E-mail / chat | Direto, tom relacional, abreviações naturais | Formalizar ou estruturar como artigo |
| Relatório executivo | Conclusão primeiro, números exatos, recomendações | Diluir em narrativa longa |
| Docs técnica / API | Parâmetros, termos exatos, ordem previsível | Trocar termo por sinônimo "leve" |
| Revisão de código / PR | Foco no defeito, escopo objetivo, código intacto | Suavizar até esconder erro |
| Didático | Progressão familiar -> técnico e exemplos concretos | Pular etapas intermediárias |
| Acadêmico / científico | Metodologia, limites, citações, cautela epistêmica | Virar hipótese em certeza |
| Post / campanha | Ângulo claro, promessa fiel, ritmo de tela | Chavão motivacional ou *broetry* |
| Proposta comercial | Problema, escopo, preço e condição real | Adjetivo no lugar de prova |
| Ficção / literário | Subtexto, detalhe sensorial, pausa, ritmo | Explicar emoções ou cortar atmosfera |
| Microcopy / docstring | Consistência terminológica, brevidade, ação clara | Variar rótulos ou pôr humor em erro |
