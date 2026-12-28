<div align="center">

# SuperWriting

**Suíte modular de escrita humana para agentes de IA em duas skills complementares.**  
*Por Limit Breaking*

[![Versão](https://img.shields.io/badge/versão-4.3.1-f59e0b?style=flat-square)](super-writing/CHANGELOG.md)
[![Formato](https://img.shields.io/badge/formato-Agent%20Skills-1f2937?style=flat-square)](super-writing/SKILL.md)
[![Skills](https://img.shields.io/badge/skills-2%20pacotes%20(26%20módulos)-1f2937?style=flat-square)](super-writing/graph.json)
[![Python](https://img.shields.io/badge/scripts-Python%203%20(stdlib)-3776ab?style=flat-square)](super-writing/scripts/)

</div>

---

A **SuperWriting 4.3.1** segue o padrão aberto **Agent Skills** (*progressive disclosure* + separação de domínios inspirada no *SkillsBench 2026*), dividida em **duas skills complementares e 100% autocontidas**:

| Skill | Foco | Núcleo (`SKILL.md`) | Módulos | Scripts e Assets |
| :--- | :--- | :--- | :--- | :--- |
| **[`super-writing`](super-writing/SKILL.md)** | Escrita universal: mensagens, e-mails, copy ética, jornalismo, storytelling, argumentação, SEO, voz, humanização PT-BR e revisão independente. | 122 linhas · ~4.351 tokens | 16 módulos universais | `route.py` (`--budget`), `validate_graph.py` (`--budget`), `analyze.py` (`--lint`, `--por-frase`, `--genero`, `--diff`, `--against`, `--baseline`, `flesch_pt`), `voice_profile.py` |
| **[`super-writing-video`](super-writing-video/SKILL.md)** | Produção de vídeo e áudio: roteiros, ganchos de retenção, YouTube, transcrições, par diretor/narração e teleprompter. | 70 linhas · ~2.010 tokens | 10 módulos de vídeo | `route.py` (`--budget`), `validate_graph.py` (`--budget`), `check_sync.py`, `assets/narracao.html` |

Ambas trazem invariantes inegociáveis no topo do `SKILL.md`, fronteira negativa explícita na `description` (evitando disparo indevido em código-fonte, logs ou schemas JSON/SQL) e zero travessões na própria prosa da skill.

> **Na prática — antes e depois**
>
> | Tipo | Texto típico de IA | Com a SuperWriting |
> | :--- | :--- | :--- |
> | **Abertura de vídeo** | *"Neste vídeo, mergulhamos na jornada fascinante de Tony Montana: o preço da ambição."* | *"Tony Montana conquistou Miami e perdeu todo mundo. É disso que o vídeo trata."* |
> | **Aviso de serviço** | *"Informamos que a oficina não deixará de ocorrer, porém às 10h, caso já inscrito."* | *"A oficina de sábado mudou das 14h para as 10h. Se você já se inscreveu, a inscrição continua valendo."* |

---

## Arquitetura em duas skills e grafo validado

```mermaid
flowchart LR
    U["Pedido do usuário"] --> D{"Descoberta (Level 1)<br/>Fronteiras positivas e negativas"}
    D -->|Código, SQL, logs| X["Não dispara"]
    D -->|Texto geral| C["super-writing/SKILL.md<br/>~4.351 tokens · 16 módulos"]
    D -->|Vídeo, gancho, YouTube| V["super-writing-video/SKILL.md<br/>~2.010 tokens · 10 módulos"]
    C --> RC["route.py / graph.json<br/>Módulos sob demanda (--budget)"]
    V --> RV["route.py / graph.json<br/>Módulos de vídeo sob demanda (--budget)"]
    RC -.-> A["scripts/analyze.py + voice_profile.py<br/>Estilometria, --por-frase, --genero, --diff, cartão de voz"]
    RV -.-> S["scripts/check_sync.py<br/>Sincronia diretor x narração"]
    RV -.-> T["assets/narracao.html<br/>Teleprompter por blocos"]
```

- **Orçamento controlado**: ambos os `SKILL.md` ficam bem abaixo do teto recomendado de `< 5.000` tokens e `< 500` linhas da spec `agentskills.io`, verificado automaticamente por `validate_graph.py` (com detecção de módulos órfãos, condições sem uso, itens duplicados entre arquivos e relatório `--budget`).
- **Fonte única de verdade**: 100% dos links internos entre módulos são registrados no respectivo `graph.json` e validados pelo validador.
- **Verificação determinística (Level 3)**: preservação factual (`analyze.py --diff`), estilometria local (`mattr_50`, `cv_frases`, `taxa_ancoragem`, `variacao_aberturas`, `densidade_conectivos`, `flesch_pt`, `--por-frase`, `--genero`, `--against`/`--baseline`), cartão persistente de voz (`voice_profile.py`), lint PT-BR (`analyze.py --lint`) e sincronia palavra por palavra diretor × narração (`check_sync.py`) rodam localmente em Python 3 stdlib sem dependências externas.

---

## Instalação

### Claude Code, Codex, Gemini CLI e Antigravity (Agent Skills)

Instale apenas `super-writing/` para escrita geral, ou as **duas pastas** para incluir vídeo, YouTube e teleprompter:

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

## Mapa dos 26 módulos

### `super-writing/references/` (16 módulos universais)

| Área | Módulos | Quando entram |
| :--- | :--- | :--- |
| **Voz, forma e clareza** | [`voice.md`](super-writing/references/voice.md) · [`voice-calibration.md`](super-writing/references/voice-calibration.md) · [`humanization.md`](super-writing/references/humanization.md) · [`humanization-ptbr.md`](super-writing/references/humanization-ptbr.md) · [`visual.md`](super-writing/references/visual.md) · [`spoken.md`](super-writing/references/spoken.md) | Calibrar por amostra, entrevista/perfil persistente e 10 gêneros, estrutura anti-IA, catálogo nativo PT-BR sob demanda, legibilidade em tela ou escrita falada. |
| **Narrativa, atenção e conversão** | [`storytelling.md`](super-writing/references/storytelling.md) · [`psychology.md`](super-writing/references/psychology.md) · [`attention.md`](super-writing/references/attention.md) · [`creativity.md`](super-writing/references/creativity.md) · [`copywriting.md`](super-writing/references/copywriting.md) · [`seo.md`](super-writing/references/seo.md) | Cenas e causalidade, psicologia da atenção, perda no meio, ângulos novos, copy ética e SEO natural. |
| **Precisão, revisão e manutenção** | [`journalism.md`](super-writing/references/journalism.md) · [`argumentation.md`](super-writing/references/argumentation.md) · [`reviewer.md`](super-writing/references/reviewer.md) · [`maintenance.md`](super-writing/references/maintenance.md) | Apuração e credibilidade, defesa de argumentos, revisão editorial independente no Modo Avançado e evolução controlada da skill. |

### `super-writing-video/references/` (10 módulos de vídeo e áudio)

| Área | Módulos | Quando entram |
| :--- | :--- | :--- |
| **Ganchos e retenção** | [`ganchos.md`](super-writing-video/references/ganchos.md) · [`ganchos-ciclo.md`](super-writing-video/references/ganchos-ciclo.md) · [`ganchos-diagnostico.md`](super-writing-video/references/ganchos-diagnostico.md) · [`ganchos-formatos.md`](super-writing-video/references/ganchos-formatos.md) · [`ganchos-dados.md`](super-writing-video/references/ganchos-dados.md) · [`gancho-transcricao.md`](super-writing-video/references/gancho-transcricao.md) | Aberturas, ciclos com *rehook*, diagnóstico sem reescrita, arquétipos/modelagem sem copiar, análise com dados e seleção fiel de falas em transcrições. |
| **Roteiro, YouTube e narração** | [`roteiro.md`](super-writing-video/references/roteiro.md) · [`roteiro-entrega.md`](super-writing-video/references/roteiro-entrega.md) · [`youtube.md`](super-writing-video/references/youtube.md) · [`narracao.md`](super-writing-video/references/narracao.md) | Estrutura de roteiro, par sincronizado diretor/narração, embalagem de YouTube + CTA animado e página do narrador. |

---

## Ferramentas locais (Python 3 stdlib, zero dependências)

```bash
# Resolver rotas e medir orçamento de tokens carregados em cada skill
python3 super-writing/scripts/route.py humanizar --condicao texto_ptbr --compact --budget
python3 super-writing/scripts/route.py calibrar_voz --condicao perfil_ou_generos --compact --budget
python3 super-writing/scripts/route.py revisao_independente --compact --budget
python3 super-writing-video/scripts/route.py escrever_roteiro --condicao trabalhar_abertura --condicao entregar_dois_arquivos --compact --budget

# Validar spec Agent Skills, orçamento (--budget), módulos órfãos, duplicatas, links, travessões e índices
python3 super-writing/scripts/validate_graph.py --budget
python3 super-writing-video/scripts/validate_graph.py --budget

# Estilometria local, diagnóstico por frase, referência PT-BR por gênero, lint e preservação factual
python3 super-writing/scripts/analyze.py texto.md --lint --publicado --por-frase --genero noticia --json
python3 super-writing/scripts/analyze.py --diff fonte.txt rascunho.txt --json
python3 super-writing/scripts/analyze.py --against rascunho.txt amostra1.txt amostra2.txt
python3 super-writing/scripts/analyze.py legenda.srt --transcricao --json

# Cartão persistente e editável de voz autoral (exporta cartão compacto ~150-250 tokens)
python3 super-writing/scripts/voice_profile.py criar --nome "Autor" --amostras amostra1.txt -o /tmp/perfil.json
python3 super-writing/scripts/voice_profile.py prompt /tmp/perfil.json

# Validar sincronia integral bloco a bloco entre arquivo do diretor e arquivo de narração
python3 super-writing-video/scripts/check_sync.py assunto-diretor.md assunto-narracao.md

# Rodar todas as baterias de testes automatizados (92 testes) e listar casos do benchmark científico
python3 -m unittest discover -s super-writing/tests -p 'test_*.py' -v
python3 -m unittest discover -s super-writing-video/tests -p 'test_*.py' -v
python3 super-writing/tests/benchmark.py list
```

### Teleprompter por blocos ([`super-writing-video/assets/narracao.html`](super-writing-video/assets/narracao.html))

Página HTML autossuficiente (abre direto no navegador, sem servidor) para gravar roteiros sem rolagem: um bloco de respiração por vez ajustando a fonte automaticamente no celular ou PC, telas separadas de leitura/edição/configuração, atalhos configuráveis para teclado, *clicker*, pedal e OpenDeck, e persistência isolada por projeto e revisão.

---

## Pesquisa, auditoria e benchmark (fora do uso diário)

Toda a documentação técnica da evolução fica isolada em `super-writing/research/` para não adicionar nenhum token ao uso normal da skill:

- [`AUDITORIA.md`](super-writing/research/AUDITORIA.md): auditoria profunda da baseline v4.0 (pontos fortes, problemas comprovados, gargalos e riscos).
- [`COMPARATIVO.md`](super-writing/research/COMPARATIVO.md): engenharia reversa dos 5 repositórios externos com SHAs, licenças e matriz de decisão.
- [`ARQUITETURA.md`](super-writing/research/ARQUITETURA.md): evolução arquitetural, responsabilidades dos módulos e medições reais de `--budget`.
- [`BENCHMARK.md`](super-writing/research/BENCHMARK.md): metodologia, resultados determinísticos e cegos (incluindo ablação e concorrentes), limitações e pendências.
- [`RELATORIO_EXECUTIVO.txt`](super-writing/research/RELATORIO_EXECUTIVO.txt): síntese executiva em PT-BR.
- [`SOURCES.md`](super-writing/research/SOURCES.md): registro de fontes científicas, licenças e limites declarados.

---

## Estrutura do repositório

```text
SuperWriting/
├── AGENTS.md                        # Aponta agentes para ambas as skills
├── README.md                        # Visão geral do projeto
├── super-writing/                   # Skill 1: Escrita Universal (Agent Skills)
│   ├── SKILL.md                     # Núcleo universal (~4.351 tokens)
│   ├── graph.json                   # Manifesto dos 16 módulos universais
│   ├── references/                  # 16 módulos sob demanda (inclui humanization-ptbr, voice-calibration, reviewer)
│   ├── scripts/                     # route.py, validate_graph.py, analyze.py, baselines_ptbr.json, voice_profile.py
│   ├── tests/                       # Testes (69), casos.py (129 casos), triggers.json, benchmark.py
│   ├── research/                    # Auditoria, comparativo, arquitetura, benchmark, SOURCES.md e relatório TXT
│   └── CHANGELOG.md                 # Histórico completo de versões
└── super-writing-video/             # Skill 2: Vídeo, Ganchos, YouTube & Narração
    ├── SKILL.md                     # Núcleo focado em vídeo (~2.010 tokens)
    ├── graph.json                   # Manifesto dos 10 módulos de vídeo
    ├── references/                  # 10 módulos sob demanda
    ├── scripts/                     # route.py, validate_graph.py, check_sync.py
    ├── assets/narracao.html         # Teleprompter por blocos
    └── tests/                       # Testes (23): grafo, check_sync e teleprompter
```
