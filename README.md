<div align="center">

# SuperWriting

**Skill modular de escrita humana para agentes de IA.**  
*Por Limit Breaking*

[![Versão](https://img.shields.io/badge/versão-3.7.1-f59e0b?style=flat-square)](super-writing/CHANGELOG.md)
[![Formato](https://img.shields.io/badge/formato-Agent%20Skills-1f2937?style=flat-square)](super-writing/SKILL.md)
[![Módulos](https://img.shields.io/badge/módulos-22%20sob%20demanda-1f2937?style=flat-square)](super-writing/graph.json)
[![Python](https://img.shields.io/badge/scripts-Python%203%20(stdlib)-3776ab?style=flat-square)](super-writing/scripts/)

</div>

---

A **SuperWriting** ensina agentes de IA a escrever e revisar qualquer formato — de recados curtos a roteiros narrados, descrições de vídeo, copy e textos jornalísticos — com clareza, fatos confirmados, voz preservada e conferência antes de entregar.

Ela foi desenhada contra dois vícios comuns de modelos de linguagem: **texto genérico com cara de IA** (adjetivos inflados, moldes repetidos e fórmulas visíveis) e **alucinação para preencher lacunas** (inventar dados, provas, links ou prazos quando o material não traz).

> **Na prática — antes e depois**
>
> | Tipo | Texto típico de IA | Com a SuperWriting |
> | :--- | :--- | :--- |
> | **Abertura de vídeo** | *"Neste vídeo, mergulhamos na jornada fascinante de Tony Montana: o preço da ambição."* | *"Tony Montana conquistou Miami e perdeu todo mundo. É disso que o vídeo trata."* |
> | **Aviso de serviço** | *"Informamos que a oficina não deixará de ocorrer, porém às 10h, caso já inscrito."* | *"A oficina de sábado mudou das 14h para as 10h. Se você já se inscreveu, a inscrição continua valendo."* |

---

## Como a arquitetura funciona

Em vez de despejar milhares de palavras de instrução em toda conversa, a skill usa **carregamento progressivo** (*progressive disclosure*) guiado por um grafo declarativo ([`graph.json`](super-writing/graph.json)):

```mermaid
flowchart LR
    P["Pedido do usuário"] --> N["SKILL.md<br/>Núcleo universal (modos, voz, clareza, revisão)"]
    N -->|Ajuste pontual| E["Entrega direta<br/>(zero módulos extras)"]
    N -->|Tarefa específica| R["graph.json / route.py<br/>Roteamento por operação e condições"]
    R --> M["references/*.md<br/>Apenas os módulos necessários"]
    M --> F["Conferência final<br/>Fatos, promessa, voz e escuta"]
    F -.->|Quando precisa medir| A["scripts/analyze.py<br/>Métricas e transcrições"]
    F -.->|Roteiro para ler em tela| T["assets/narracao.html<br/>Teleprompter por blocos"]
```

- **A operação manda, não a palavra solta**: pedir *"corrija só o acento deste gancho"* usa apenas o núcleo, sem carregar módulos de gancho.
- **Três modos proporcionais ao risco**: *Rápido* (ajuste local), *Padrão* (texto comum com referência sob demanda) e *Avançado* (roteiros longos, campanhas e múltiplas fontes).
- **Sem dependência obrigatória de Python**: `scripts/route.py` resolve o grafo em linha de comando, e `scripts/validate_graph.py` mantém um índice equivalente sincronizado dentro do próprio `SKILL.md` para qualquer plataforma.

---

## Instalação

### Claude Code, Codex, Gemini CLI e Antigravity (Agent Skills)

Copie a pasta `super-writing/` inteira para o diretório de skills da sua ferramenta:

```bash
# Instalação global (exemplo Claude Code)
cp -r super-writing ~/.claude/skills/super-writing

# Ou no projeto atual
cp -r super-writing .agents/skills/super-writing
```

> Manter a pasta inteira preserva os 22 módulos em `references/`, os scripts locais em `scripts/` e a página do narrador em `assets/narracao.html`.

### ChatGPT (GPT personalizado ou instruções de projeto)

Cole o corpo de [`super-writing/SKILL.md`](super-writing/SKILL.md) (sem o cabeçalho YAML entre `---`) no campo de instruções. Você recebe o núcleo completo e o mapa de decisões; para tarefas avançadas, anexe os arquivos relevantes de `references/` como arquivos de conhecimento.

### Gemini (Gem)

Crie um Gem, cole o corpo de [`super-writing/SKILL.md`](super-writing/SKILL.md) nas instruções e, se quiser profundidade nos módulos especializados, envie os arquivos desejados de `references/` na base de conhecimento.

### Qualquer outra IA

Cole [`super-writing/SKILL.md`](super-writing/SKILL.md) no início da conversa e peça para seguir a skill em todos os textos da sessão.

---

## Mapa dos módulos (`super-writing/references/`)

A skill conta com **22 módulos especializados**, abertos apenas quando a tarefa exige:

| Área | Módulos | Quando entram |
| :--- | :--- | :--- |
| **Voz, forma e clareza** | [`voice.md`](super-writing/references/voice.md) · [`humanization.md`](super-writing/references/humanization.md) · [`visual.md`](super-writing/references/visual.md) · [`spoken.md`](super-writing/references/spoken.md) | Calibrar por amostra, remover marcas de IA, ajustar leitura em tela ou escrita falada. |
| **Roteiro e narração** | [`roteiro.md`](super-writing/references/roteiro.md) · [`narracao.md`](super-writing/references/narracao.md) · [`storytelling.md`](super-writing/references/storytelling.md) | Montar roteiro, gerar par sincronizado (diretor + narração), página de teleprompter ou narrativa. |
| **Ganchos e retenção** | [`ganchos.md`](super-writing/references/ganchos.md) · [`ganchos-ciclo.md`](super-writing/references/ganchos-ciclo.md) · [`ganchos-diagnostico.md`](super-writing/references/ganchos-diagnostico.md) · [`ganchos-formatos.md`](super-writing/references/ganchos-formatos.md) · [`ganchos-dados.md`](super-writing/references/ganchos-dados.md) · [`gancho-transcricao.md`](super-writing/references/gancho-transcricao.md) | Criar aberturas, sustentar ciclos, diagnosticar falhas, comparar arquétipos/modelar sem copiar, analisar dados ou extrair falas reais de transcrições. |
| **Atenção, busca e conversão** | [`psychology.md`](super-writing/references/psychology.md) · [`attention.md`](super-writing/references/attention.md) · [`creativity.md`](super-writing/references/creativity.md) · [`copywriting.md`](super-writing/references/copywriting.md) · [`youtube.md`](super-writing/references/youtube.md) · [`seo.md`](super-writing/references/seo.md) | Escolher mecanismo de atenção, diagnosticar queda no meio, definir lente criativa, escrever copy ética, embalagem de YouTube ou SEO natural. |
| **Precisão e evolução** | [`journalism.md`](super-writing/references/journalism.md) · [`argumentation.md`](super-writing/references/argumentation.md) · [`maintenance.md`](super-writing/references/maintenance.md) | Apuração e texto informativo confiável, defesa de argumentos e manutenção controlada da própria skill. |

---

## Ferramentas incluídas

Todos os scripts usam apenas a biblioteca padrão do **Python 3** (sem dependências externas):

```bash
# 1. Resolver quais módulos carregar para uma tarefa (saída compacta ou detalhada)
python3 super-writing/scripts/route.py escrever_roteiro --condicao narrado --condicao trabalhar_abertura --compact
python3 super-writing/scripts/route.py selecionar_gancho_real --explain

# 2. Validar integridade do grafo, links internos, numeração do núcleo e índice sincronizado
python3 super-writing/scripts/validate_graph.py

# 3. Medir ritmo, duração de leitura/narração e repetições (aceita texto, SRT e WebVTT)
python3 super-writing/scripts/analyze.py roteiro.txt --json
python3 super-writing/scripts/analyze.py legenda.srt --transcricao --json

# 4. Rodar a bateria automatizada de testes
python3 -m unittest discover -s super-writing/tests -p 'test_*.py' -v
```

### Teleprompter por blocos ([`assets/narracao.html`](super-writing/assets/narracao.html))

Página HTML autossuficiente (abre direto no navegador, sem servidor) para gravar roteiros sem rolagem:
- Mostra **um bloco de respiração por vez**, ajustando a fonte automaticamente para caber inteiro na tela do celular ou PC.
- Separa **Ler**, **Editar** e **Configurar** em três vistas limpas.
- Suporta avanço manual, híbrido ou automático, toque nas laterais, deslize, teclado, *clicker*, pedal e **Stream Deck / OpenDeck** via atalhos configuráveis.
- Isola preferências e rascunhos por projeto e revisão no `localStorage`, com validação completa antes de importar JSON.

---

## Estrutura do repositório

```text
SuperWriting/
├── AGENTS.md                   # Regra local apontando para a skill
├── README.md                   # Visão geral do projeto
└── super-writing/              # Pasta instalável (Agent Skills)
    ├── SKILL.md                # Núcleo universal (seções 1–7 + índice sincronizado)
    ├── graph.json              # Manifesto de entradas, módulos, condições e travas
    ├── README.md               # Guia técnico do pacote
    ├── CHANGELOG.md            # Histórico completo de versões
    ├── references/             # 22 módulos sob demanda
    ├── scripts/                # route.py, validate_graph.py e analyze.py
    ├── assets/                 # narracao.html (teleprompter por blocos)
    ├── tests/                  # Testes automatizados + 126 casos editoriais (CASOS.md)
    └── research/               # Fontes, estudos e limites declarados (SOURCES.md)
```

---

## Documentação complementar

- [Núcleo da skill (`super-writing/SKILL.md`)](super-writing/SKILL.md)
- [Guia técnico do pacote (`super-writing/README.md`)](super-writing/README.md)
- [Histórico de versões (`super-writing/CHANGELOG.md`)](super-writing/CHANGELOG.md)
- [Fontes e limites das referências (`super-writing/research/SOURCES.md`)](super-writing/research/SOURCES.md)
- [Protocolo e casos de regressão (`super-writing/tests/README.md`)](super-writing/tests/README.md)
