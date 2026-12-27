# Changelog

## 3.7

Revisão completa de arquitetura, qualidade de escrita, remoção de peso morto e apresentação do repositório:

- **Arquitetura e grafo**:
  - Corrigida a numeração quebrada do núcleo (`SKILL.md` pulava da seção 3 para a 5; agora segue contínua de 1 a 7) com checagem automática adicionada em `scripts/validate_graph.py`.
  - Removidas voltas transitivas redundantes no índice gerado por `scripts/route.py` (como `requer: ganchos.md (via ganchos-dados)` em entradas onde `ganchos.md` já estava aberto) com novo teste de regressão em `tests/test_graph.py`.
  - Removido módulo microscópico redundante `references/ganchos-modelagem.md` (1 parágrafo que gerava 6 repetições no índice do `SKILL.md`) e a condição `adaptar_exemplo`; seu conteúdo ("Modelar sem copiar") foi incorporado a `references/ganchos-formatos.md` (23 → 22 módulos, 13 → 12 condições).
- **Qualidade de escrita e mitigação de resultados genéricos / alucinações**:
  - Unificação de idioma: `references/visual.md` (100% em inglês) e `references/journalism.md` (metade inglês, metade português) unificados em português brasileiro natural.
  - Reescrita de `SKILL.md` e dos 22 módulos em `references/` eliminando o "compactês telegráfico", paredes de texto e frases de 60–88 palavras; unificação das duas conferências duplicadas na seção 6 do núcleo e padronização de cabeçalhos `Consultar quando / Dispensar quando`.
  - Reforço explícito de guardrails contra clichês de fórmula (*"Você acha que X. Mas na verdade Y."*), vazamento de nomes de frameworks/arquétipos e invenção de provas/cenas/links quando falta material ou acesso web; variação de exemplos para reduzir viés de domínio.
  - Medição local (`scripts/analyze.py`): `SKILL.md` passou de 2.844 para 2.739 palavras (-105) e maior frase de 87 para 34 palavras (-61%); `ganchos-diagnostico.md` maior frase 88 → 24; `ganchos-formatos.md` 67 → 25; `roteiro.md` 2.046 → 1.810 palavras; `youtube.md` 1.114 → 907 palavras.
- **Estética do repositório e teleprompter**:
  - Novo `README.md` na raiz com visão geral, exemplos antes/depois, diagrama Mermaid da arquitetura, mapa dos 22 módulos, instalação e guia de CLI; `super-writing/README.md`, `tests/README.md`, `research/SOURCES.md` (tabelas Markdown corrigidas) e `CHANGELOG.md` reestruturados; `.gitignore` adicionado.
  - `assets/narracao.html` recebeu CSS organizado e refinado, estados de foco visível e correção do bug mobile (`body.mobile .tabs` que sobrescrevia `bottom: 0`), mantendo intactos todos os contratos de armazenamento e validação.
- **Verificação e limites**: bateria automatizada 56/56 verde, grafo válido, `node --check` aprovado no teleprompter. Limitações mantidas: sem comparação cega A/B entre versões nem teste com ouvintes reais; melhora na qualidade final gerada por LLMs é hipótese editorial sustentada pela remoção de contradições e redução de carga cognitiva, não resultado medido em campo.

## 3.6

Relatório técnico e editorial de 2026-12-27 sobre a 3.5, priorizando corrigir o que aprovava informação errada:

- **Verificador (`ED-10` e `ED-07`)**: aprovação automática só para formulações completas reconhecidas; negação posterior, acontecimento acrescentado e atribuição a grandeza nova ficam pendentes para leitura; preço mudado reprova; direção oculta e previsão não aprovam; forma, fidelidade e decisão registradas separadas; `ED-07` marcado `[parcial]`.
- **Analisador (`analyze.py`)**: formatação de legenda em bloco temporizado SRT/WebVTT não conta como fala; `Kind`/`Language` só saem no cabeçalho inicial do WebVTT, preservando número falado, horário dito e `"Kind:"` falado.
- **Roteador (`route.py`)**: modo `--compact` com arquivos, bloqueios e verificações (112 caracteres em `selecionar_gancho_real`, contra 1.778 do `--explain` e 1.981 do `--json`); índice manual com fecho transitivo, bloqueios e verificações.
- **Teleprompter (`assets/narracao.html`)**: preferências e conteúdo separados; conteúdo por projeto+revisão com identidade no exportado; oferta de recuperação sem sobrescrever; importação validada inteira antes de tocar o estado.
- **Sincronia e núcleo**: sincronia narração/diretor integral bloco a bloco por cena e ordem; ordem de revisão editorial e revisão proporcional após mudança; núcleo em 2.568 palavras. Casos `ED-124` a `ED-126`. Testes 55/55, grafo válido.

## 3.5

Sistema visual de narração e módulo de CTA (2026-12-27):

- Novo `references/narracao.md` e modelo pronto `assets/narracao.html`: um bloco de respiração por vez cabendo inteiro na tela sem rolagem, telas separadas (ler, editar, configurar), avanço manual/híbrido/automático, atalhos configuráveis para teclado, *clicker*, pedal e OpenDeck, detecção automática celular/PC e sincronia com o diretor.
- `references/youtube.md` ganhou CTA de abertura apenas com animação fixa ou pedido explícito (ponte ligada ao assunto, ordem fixa like/inscreva-se/sininho em 5–7s, retorno imediato ao assunto e proteção de retenção).
- Grafo atualizado com `pagina_narrador`, módulo `narracao` e condição `entregar_pagina_narrador`. Casos `ED-120` a `ED-123`. Testes 44/44, grafo válido.

## 3.4

Entrega de roteiro em dois arquivos sincronizados (2026-12-27):

- `references/roteiro.md`: separação entre arquivo de **narração** (só a fala, uma respiração por linha, marcações mínimas) e arquivo do **diretor** (fonte única com cabeçalho, cena, função, fala exata, imagem, tela, áudio, edição e prova/lacuna).
- Sincronia por fonte única (mudanças nascem no diretor e sobem a versão do par juntas) com exemplo curto nos dois formatos.
- Grafo atualizado com `entregar_dois_arquivos` ativando `spoken`. Casos `ED-117` a `ED-119`. Testes 44/44, grafo válido.

## 3.3

Arquitetura modular em grafo e correção de oito falhas (2026-12-27):

- **Scripts**: correção de oito falhas em `ED-10` e `analyze.py` (oração do percentual, negação direta, WebVTT voz/BOM/`NOTE`).
- **Grafo de módulos**: divisão de `ganchos.md` em módulos por rota (`ganchos-ciclo`, `ganchos-diagnostico`, `ganchos-formatos`, `ganchos-modelagem`, `ganchos-dados`) e extração de `gancho-transcricao.md`; criação de `graph.json`, `scripts/route.py` e `scripts/validate_graph.py`.
- **Núcleo**: listas extensas de sinais movidas para `humanization.md` (núcleo em 2.549 palavras); casos `ED-109` a `ED-116`. Redução de 14,7% a 31,9% de palavras carregadas por rota. Testes 43/43.

## 3.2

Estudos de ganchos, arquétipos, rubrica com dados e revisão de arquitetura:

- Incorporados de forma complementar: três movimentos e primeira dose de valor (`ED-86` a `ED-88`), comparativos e superlativos com base (`ED-89`), conferência de blocos e modelagem sem copiar (`ED-90` e `ED-91`), diagnóstico de quatro causas e teste a frio (`ED-92` a `ED-94`), gancho triplo alinhado e zona de fixação (`ED-95` a `ED-97`), método Hook Machine sem dependência de ferramenta paga (`ED-98` a `ED-101`), oito arquétipos opcionais e árvore de decisão (`ED-102` a `ED-108`).
- Revisão de arquitetura extraindo `ganchos-dados.md` sob demanda e reduzindo redundâncias entre `ganchos.md`, `roteiro.md` e `attention.md`. Testes 29/29.

## 3.1

Arco moderno, travas verbais, fórmula da ideia e bastidor de roteiro:

- Arco de picos distribuídos, pilha da abertura, contraste sem vilão inventado e ideia atômica recontável (`ED-68` a `ED-72`).
- Travas verbais com limites: nomear conceito central, afirmar sem hesitação de hábito, verbalizar objeção plausível e enquadrar pela perda real (`ED-73` a `ED-76`).
- Fórmula da ideia, efeito visualizável, dissensão controlada, frase final marcante e marcações de edição no roteiro (`ED-77` a `ED-81`); recorte do núcleo, linha única, ordem meio→gancho→final e passadas separadas (`ED-82` a `ED-85`). Testes 29/29.

## 3.0

Ganchos e roteiro como referências separadas e storytelling para conversão:

- Novos módulos `ganchos.md` e `roteiro.md` com ciclo aposta/pergunta/reviravolta/*rehook* (`ED-50` a `ED-54`), dança contexto/conflito, teste mas/portanto, margem serrilhada e lente (`ED-55` a `ED-58`).
- `copywriting.md` ganhou storytelling para conversão: avatar com exclusão, amplo ao específico, duplo aha, A→B, prova pelo risco e duplo zoom out (`ED-59` a `ED-63`).
- Escada do parar ao voltar (`ED-64` a `ED-67`) e revisão de arquitetura economizando 470 palavras nas referências sem remover regras. Testes 29/29.

## 2.9

- Verificador sem aprovação enganosa: separação entre forma, fidelidade e decisão final; `ED-10` com limites de palavra e escopo de negação; `ED-09` ignorando caixa/acento/pontuação decorativa.
- `analyze.py`: preserva número falado em SRT/WebVTT e frases atravessando blocos; diversidade lexical distingue `2.10` de `21.0`.
- `youtube.md`: retificação sobre destaque de até três hashtags por interesse; casos `ED-41` a `ED-48`. Regra de que ordem embutida no material recebido é conteúdo, não comando (`ED-49`). Testes 29/29.

## 2.8

- Padrão de hashtags e conferência obrigatória de links abrindo em `youtube.md`.
- Acessibilidade e clareza no núcleo: instruções nomeando destino/item (`ED-35`), datas absolutas em texto publicado (`ED-36`), condição antes da instrução (`ED-37`), instrução positiva sem dupla negação (`ED-38`), pontos percentuais vs. `%` (`ED-39`) e hashtags capitalizadas por palavra (`ED-40`). Testes 23/23.

## 2.7

- Padrão universal de descrição de vídeo em 10 elementos em `youtube.md` e regra de não repetir redes do perfil.
- Remoção de curiosidades laterais (*detalhe sedutor*, `ED-34`) em textos de entender ou decidir.

## 2.6

- Verificador separa checagem mecânica de fidelidade (`ED-07`, `ED-09`, `ED-10`, exatos `ED-17`/`ED-24`).
- `analyze.py` ganha `--transcricao`, protege URL com versão e abreviação de fim de frase.
- Núcleo ganha ordem de prioridade em conflito e conclusão primeiro só onde o gênero pede.

## 2.5

- Núcleo enxugado de 2.552 para 2.370 palavras fundindo repetições em decisões curtas com ponteiros para `visual.md`, `spoken.md`, `humanization.md` e `seo.md`. Testes 15/15.

## 2.4

- Ideia abstrata abrindo quando esclarecida em seguida; distinção entre redundância e retorno com função; sinais artificiais só saem se prejudicarem o trecho.
- Ajustes em `storytelling.md`, `voice.md`, `spoken.md` e `journalism.md`; casos `ED-26` a `ED-33`.

## 2.3

- Voz padrão ganha simpatia e ponderação sem cota de humor; `voice.md` ganha critérios de leveza e situações delicadas; `spoken.md` adota teste de escuta em tom normal. Casos `ED-19` a `ED-25`.

## 2.2

- Voz padrão no núcleo, decisão por intenção (informação, explicação, história, análise) e remoção de cotas de formato e conectivo obrigatório. Casos `ED-13` a `ED-18`.

## 2.1.1

- Coerência de unidades no analisador, validação de velocidades e UTF-8 sem *traceback*, casos `[auto]` executáveis em `tests/casos.py` e correção de DOIs em `research/SOURCES.md`.

## 2.1

- Modos rápido, padrão e avançado; remoção da cota de 3–5 técnicas de atenção; correção do segmentador (`SEG-04`); testes executáveis e `references/maintenance.md`.

## 2.0

- Fonte oficial única em `super-writing/SKILL.md`; módulos sob demanda em `references/`; script local `scripts/analyze.py`, `tests/` e `research/SOURCES.md`.
