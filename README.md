<div align="center">

# SuperWriting

**Suíte modular de escrita humana para agentes de IA em duas skills complementares.**
*Por Limit Breaking*

[![Versão](https://img.shields.io/badge/versão-4.12-f59e0b?style=flat-square)](super-writing/CHANGELOG.md)
[![Formato](https://img.shields.io/badge/formato-Agent%20Skills-1f2937?style=flat-square)](super-writing/SKILL.md)
[![Skills](https://img.shields.io/badge/skills-2%20pacotes%20(27%20módulos)-1f2937?style=flat-square)](super-writing/graph.json)
[![Python](https://img.shields.io/badge/scripts-Python%203%20(stdlib)-3776ab?style=flat-square)](super-writing/scripts/)
[![Licença](https://img.shields.io/badge/licença-MIT-10b981?style=flat-square)](super-writing/LICENSE)

</div>

---

A **SuperWriting 4.12** segue o padrão aberto **Agent Skills** (*progressive disclosure*, leitura seletiva por seção e separação de domínios inspirada no *SkillsBench 2026*), dividida em **duas skills complementares e 100% autocontidas**:

| Skill | Foco | Núcleo (`SKILL.md`) | Módulos | Scripts e Assets |
| :--- | :--- | :--- | :--- | :--- |
| **[`super-writing`](super-writing/SKILL.md)** | Escrita universal com modos editoriais `precisao` e `autoral`, conforto neurocognitivo, voz por amostra, humanização PT-BR/EN, copy ética, storytelling, jornalismo, argumentação, SEO e revisão independente. | 127 linhas · ~4.790 tokens | 17 módulos universais | `route.py` (`--budget`, `--secoes`, `--modo`), `validate_graph.py` (`--ci`, `--budget`), `ci_check.py`, `analyze.py` (`--lint`, `--por-frase`, `--triagem`, `--genero`, `--inventario`, `--diff`, `--against`, `--baseline`), `voice_profile.py`, `contrato_saida.py`, `travessia.py` |
| **[`super-writing-video`](super-writing-video/SKILL.md)** | Produção de vídeo e áudio: roteiros falados, ganchos de retenção, embalagem de YouTube, seleção fiel em transcrições, par diretor/narração sincronizado e teleprompter por blocos. | 73 linhas · ~2.363 tokens | 10 módulos de vídeo | `route.py` (`--budget`, `--secoes`), `validate_graph.py` (`--ci`, `--budget`), `ci_check.py`, `check_sync.py`, `retencao.py`, `pontuar_gancho.py`, `validar_embalagem.py`, `contrato_saida.py`, `travessia.py`, `assets/narracao.html` |

Ambas trazem invariantes inegociáveis no topo do `SKILL.md`, fronteira negativa na `description` (evitando disparo indevido em código-fonte, logs ou schemas JSON/SQL), camada opcional `agents/openai.yaml`, licença `MIT` declarada e zero travessões na própria prosa da skill.

> **Na prática: antes e depois**
>
> | Tipo | Texto típico de IA | Com a SuperWriting |
> | :--- | :--- | :--- |
> | **Abertura de vídeo** | *"Neste vídeo, mergulhamos na jornada fascinante de Tony Montana: o preço da ambição."* | *"Tony Montana conquistou Miami e perdeu todo mundo. É disso que o vídeo trata."* |
> | **Aviso de serviço** | *"Informamos que a oficina não deixará de ocorrer, porém às 10h, caso já inscrito."* | *"A oficina de sábado mudou das 14h para as 10h, e quem já se inscreveu continua inscrito."* |

---

## Arquitetura em duas skills e grafo validado

```mermaid
flowchart LR
    U["Pedido do usuário"] --> D{"Descoberta (Level 1)<br/>Fronteiras positivas e negativas"}
    D -->|Código, SQL, logs| X["Não dispara"]
    D -->|Texto geral| C["super-writing/SKILL.md<br/>~4.790 tokens · 17 módulos"]
    D -->|Vídeo, gancho, YouTube| V["super-writing-video/SKILL.md<br/>~2.363 tokens · 10 módulos"]
    C --> RC["route.py / graph.json<br/>Modos precisao/autoral · --secoes · --budget"]
    V --> RV["route.py / graph.json<br/>Módulos de vídeo sob demanda · --secoes · --budget"]
    RC -.-> A["analyze.py + voice_profile.py<br/>Triagem, inventário factual, --diff, Delta e cartão de voz"]
    RV -.-> S["check_sync.py + validar_embalagem.py<br/>Sincronia diretor x narração, contrato e YouTube"]
    RV -.-> R["retencao.py + pontuar_gancho.py<br/>Retenção real e pontuação pelo elo mais fraco"]
    RV -.-> T["assets/narracao.html<br/>Teleprompter por blocos"]
```

- **Orçamento e tetos medidos**: ambos os `SKILL.md` ficam abaixo do teto de `< 5.000` tokens e `< 500` linhas da spec `agentskills.io`, com tetos de rota simples e completa medidos e validados automaticamente por `validate_graph.py` (incluindo detecção de módulos órfãos, condições sem uso, instruções duplicadas entre e dentro de arquivos, marcadores de custo em links fora da rota e modo leitura direta vs. seções).
- **Modos editoriais sem duplicar regras (`precisao` × `autoral`)**: trava de fato dura nos dois modos; `precisao` protege forma, ressalvas e inventário factual em textos jurídicos, técnicos, relatórios e e-mails formais; `autoral` preserva ritmo, posição e voz em ensaios, opinião, argumentação e voz calibrada.
- **Conforto neurocognitivo sem pseudociência**: carga cognitiva restrita ao assunto (forma previsível, surpresa no conteúdo), ordem dado-antes-do-novo, fronteiras prosódicas no roteiro falado e limites de evidência declarados em `psychology.md`, `spoken.md`, `visual.md` e `research/SOURCES.md`.
- **Verificação determinística com contrato duro de saída (Level 3)**: preservação factual (`analyze.py --diff` e `--inventario`), triagem antes de reescrever (`--triagem`), estilometria local (`mattr_50`, `mtld`, `cv_frases`, `taxa_ancoragem`, `variacao_aberturas`, `densidade_conectivos`, `flesch_pt`, Burrows Delta, `--por-frase`, `--genero`, `--against`/`--baseline`), cartão persistente de voz (`voice_profile.py`), sincronia palavra por palavra + contrato narrativo (`check_sync.py`), retenção (`retencao.py`), pontuação de gancho (`pontuar_gancho.py`) e validação de embalagem YouTube (`validar_embalagem.py`), tudo em Python 3 stdlib sem dependências externas.

---

## Instalação

### Claude Code, Codex, Gemini CLI e Antigravity (Agent Skills)

Instale apenas `super-writing/` para escrita geral, ou as **duas pastas lado a lado** para incluir vídeo, YouTube, teleprompter e checagem de sincronia de versão via `ci_check.py`:

```bash
# Instalação global (exemplo Claude Code)
cp -r super-writing ~/.claude/skills/super-writing
cp -r super-writing-video ~/.claude/skills/super-writing-video

# Ou no projeto atual
cp -r super-writing .agents/skills/super-writing
cp -r super-writing-video .agents/skills/super-writing-video
```

### ChatGPT (GPT personalizado / Projeto) e Gemini (Gem)

Cole o corpo de [`super-writing/SKILL.md`](super-writing/SKILL.md) (e, se trabalhar com vídeo, também [`super-writing-video/SKILL.md`](super-writing-video/SKILL.md)) sem o cabeçalho YAML entre `---`. Para profundidade extra, anexe os arquivos desejados de `references/` na base de conhecimento.

---

## Mapa dos 27 módulos

### `super-writing/references/` (17 módulos universais)

| Área | Módulos | Quando entram |
| :--- | :--- | :--- |
| **Voz, forma e humanização** | [`voice.md`](super-writing/references/voice.md) · [`voice-calibration.md`](super-writing/references/voice-calibration.md) · [`humanization.md`](super-writing/references/humanization.md) · [`humanization-ptbr.md`](super-writing/references/humanization-ptbr.md) · [`humanization-en.md`](super-writing/references/humanization-en.md) · [`visual.md`](super-writing/references/visual.md) · [`spoken.md`](super-writing/references/spoken.md) | Calibrar por amostra, entrevista/perfil persistente e 10 gêneros, estrutura anti-IA, catálogos nativos PT-BR ou inglês sob demanda, legibilidade em tela ou escrita falada. |
| **Narrativa, atenção e conversão** | [`storytelling.md`](super-writing/references/storytelling.md) · [`psychology.md`](super-writing/references/psychology.md) · [`attention.md`](super-writing/references/attention.md) · [`creativity.md`](super-writing/references/creativity.md) · [`copywriting.md`](super-writing/references/copywriting.md) · [`seo.md`](super-writing/references/seo.md) | Cenas e causalidade, conforto neurocognitivo e psicologia da atenção, perda no meio, ângulos novos, copy ética e SEO natural. |
| **Precisão, revisão e manutenção** | [`journalism.md`](super-writing/references/journalism.md) · [`argumentation.md`](super-writing/references/argumentation.md) · [`reviewer.md`](super-writing/references/reviewer.md) · [`maintenance.md`](super-writing/references/maintenance.md) | Apuração e credibilidade, defesa de argumentos (Toulmin enxuto), revisão editorial independente no Modo Avançado e evolução controlada da skill. |

### `super-writing-video/references/` (10 módulos de vídeo e áudio)

| Área | Módulos | Quando entram |
| :--- | :--- | :--- |
| **Ganchos e retenção** | [`ganchos.md`](super-writing-video/references/ganchos.md) · [`ganchos-ciclo.md`](super-writing-video/references/ganchos-ciclo.md) · [`ganchos-diagnostico.md`](super-writing-video/references/ganchos-diagnostico.md) · [`ganchos-formatos.md`](super-writing-video/references/ganchos-formatos.md) · [`ganchos-dados.md`](super-writing-video/references/ganchos-dados.md) · [`gancho-transcricao.md`](super-writing-video/references/gancho-transcricao.md) | Aberturas, ciclos com *rehook*, diagnóstico sem reescrita, arquétipos/modelagem sem copiar, análise com dados e seleção fiel de falas em transcrições. |
| **Roteiro, YouTube e narração** | [`roteiro.md`](super-writing-video/references/roteiro.md) · [`roteiro-entrega.md`](super-writing-video/references/roteiro-entrega.md) · [`youtube.md`](super-writing-video/references/youtube.md) · [`narracao.md`](super-writing-video/references/narracao.md) | Estrutura de roteiro, par sincronizado diretor/narração, embalagem de YouTube + CTA animado e página do narrador. |

---

## Ferramentas locais (Python 3 stdlib, zero dependências)

```bash
# Resolver rotas, modo editorial, índice de seções e orçamento de tokens
python3 super-writing/scripts/route.py humanizar --condicao texto_ptbr --compact --budget
python3 super-writing/scripts/route.py humanizar --condicao texto_en --condicao com_amostra --compact --budget
python3 super-writing/scripts/route.py argumento --genero ensaio --secoes --budget
python3 super-writing-video/scripts/route.py escrever_roteiro --condicao trabalhar_abertura --condicao entregar_dois_arquivos --compact --budget

# CI completo (validate_graph + todos os testes + higiene LF/BOM/prefixo + sincronia de versão)
python3 super-writing/scripts/ci_check.py --with-sibling

# Estilometria local, triagem, diagnóstico por frase, referência PT-BR por gênero, inventário e preservação factual
python3 super-writing/scripts/analyze.py texto.md --triagem --lint --publicado --por-frase --genero noticia
python3 super-writing/scripts/analyze.py --diff fonte.txt rascunho.txt --json
python3 super-writing/scripts/analyze.py --against rascunho.txt amostra1.txt amostra2.txt
python3 super-writing/scripts/analyze.py legenda.srt --transcricao --json

# Cartão persistente e editável de voz autoral (exporta cartão compacto ~150-250 tokens)
python3 super-writing/scripts/voice_profile.py criar --nome "Autor" --amostras amostra1.txt -o /tmp/perfil.json
python3 super-writing/scripts/voice_profile.py prompt /tmp/perfil.json

# Ferramentas de vídeo: sincronia + contrato, retenção real, pontuação de gancho e embalagem YouTube
python3 super-writing-video/scripts/check_sync.py assunto-diretor.md assunto-narracao.md
python3 super-writing-video/scripts/retencao.py dados-retencao.csv
python3 super-writing-video/scripts/pontuar_gancho.py "O backup estava ligado há 6 meses e voltou vazio."
python3 super-writing-video/scripts/validar_embalagem.py embalagem.md

# Benchmark científico (36 casos: 15 dev + 21 held_out), ablação e evals (dry-run sem modelo)
python3 super-writing/tests/benchmark.py list
python3 super-writing/tests/run_evals.py --dry-run
```

### Teleprompter por blocos ([`super-writing-video/assets/narracao.html`](super-writing-video/assets/narracao.html))

Página HTML autossuficiente (abre direto no navegador, sem servidor) para gravar roteiros sem rolagem: um bloco de respiração por vez ajustando a fonte automaticamente no celular ou PC, telas separadas de leitura/edição/configuração, atalhos configuráveis para teclado, *clicker*, pedal e OpenDeck, modo experimental opcional de avanço por voz (desligado por padrão) e persistência isolada por projeto e revisão.

---

## Pesquisa, auditoria e benchmark (fora do uso diário)

Toda a documentação técnica da evolução fica isolada em `super-writing/research/` para não adicionar nenhum token ao uso normal da skill:

- [`AUDITORIA.md`](super-writing/research/AUDITORIA.md): auditoria profunda da baseline (pontos fortes, problemas comprovados, gargalos e riscos).
- [`COMPARATIVO.md`](super-writing/research/COMPARATIVO.md): engenharia reversa dos 5 repositórios externos com SHAs, licenças e matriz de decisão.
- [`ARQUITETURA.md`](super-writing/research/ARQUITETURA.md): evolução arquitetural, responsabilidades dos módulos e medições reais de `--budget`.
- [`BENCHMARK.md`](super-writing/research/BENCHMARK.md): metodologia, resultados determinísticos e cegos (incluindo ablação e concorrentes), limitações e pendências.
- [`RELATORIO_EXECUTIVO.txt`](super-writing/research/RELATORIO_EXECUTIVO.txt): síntese executiva em PT-BR.
- [`SOURCES.md`](super-writing/research/SOURCES.md): registro de fontes científicas (incluindo base de neuroescrita), licenças e limites declarados.

---

## Estrutura do repositório

```text
SuperWriting/
├── AGENTS.md                        # Aponta agentes para ambas as skills
├── README.md                        # Visão geral do projeto
├── super-writing/                   # Skill 1: Escrita Universal (Agent Skills, MIT)
│   ├── SKILL.md                     # Núcleo universal (~4.790 tokens)
│   ├── LICENSE                      # Licença MIT
│   ├── agents/openai.yaml           # Metadados opcionais da camada de distribuição
│   ├── graph.json                   # Manifesto dos 17 módulos, modos editoriais e tetos medidos
│   ├── references/                  # 17 módulos sob demanda (inclui humanization-ptbr, humanization-en, voice-calibration, reviewer)
│   ├── scripts/                     # route.py, validate_graph.py, ci_check.py, analyze.py, baselines_ptbr.json, voice_profile.py, contrato_saida.py, travessia.py
│   ├── tests/                       # 227 testes, CASOS.md (129 casos ED), triggers.json, benchmark.py (36 casos), ablacao.py, run_evals.py
│   ├── research/                    # Auditoria, comparativo, arquitetura, benchmark, SOURCES.md e relatório TXT
│   └── CHANGELOG.md                 # Histórico completo de versões
└── super-writing-video/             # Skill 2: Vídeo, Ganchos, YouTube & Narração (MIT)
    ├── SKILL.md                     # Núcleo focado em vídeo (~2.363 tokens)
    ├── LICENSE                      # Licença MIT
    ├── agents/openai.yaml           # Metadados opcionais da camada de distribuição
    ├── graph.json                   # Manifesto dos 10 módulos de vídeo e tetos medidos
    ├── references/                  # 10 módulos sob demanda
    ├── scripts/                     # route.py, validate_graph.py, ci_check.py, check_sync.py, retencao.py, pontuar_gancho.py, validar_embalagem.py, contrato_saida.py, travessia.py
    ├── assets/narracao.html         # Teleprompter por blocos
    └── tests/                       # 107 testes: grafo, check_sync, contrato, retenção, gancho, embalagem, prefixo e teleprompter
```
