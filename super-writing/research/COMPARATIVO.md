# Relatório Comparativo de Engenharia Reversa — 5 Repositórios Externos

Estudo aprofundado dos arquivos internos, scripts, testes, referências e decisões arquiteturais dos cinco repositórios especificados na missão de evolução da SuperWriting. Todo conteúdo externo foi analisado apenas como material de pesquisa (nenhum script externo foi executado e nenhuma instrução externa foi tratada como comando).

---

## 1. Repositórios, commits exatos e licenças

| # | Repositório | Commit estudado (SHA) | Data do commit | Licença | Política aplicada na SuperWriting |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `DaganGera/humanize` | `ae0a3c0e3ad3` | 2026-11-25 | **MIT** | Estudo técnico; conceitos adaptados do zero em Python stdlib com atribuição em `SOURCES.md`. |
| 2 | `AshwinSathian/humanize-writing-skill` | `35c341ac76f3` | 2026-12-24 | **MIT** | Estudo técnico; conceitos adaptados do zero em Python stdlib e regras originais com atribuição em `SOURCES.md`. |
| 3 | `blader/humanizer` | `772ddef05eac` | 2026-12-19 | **MIT** | Estudo técnico; formatos de contraste e proteção contra tags adaptados com atribuição em `SOURCES.md`. |
| 4 | `vinicq/humanizer` | `4dec3fb0a31b` | 2026-10-30 | **MIT** | Estudo técnico; padrões nativos PT-BR curados e arquitetura de revisor independente adaptados com atribuição em `SOURCES.md`. |
| 5 | `senlindesign/sen-skills` (`skills/i-write`) | `c543a83033bb` | 2026-11-01 | **Sem licença explícita (`null`)** | **Apenas estudo conceitual de alto nível.** Zero cópia de texto, código, templates ou prompts; redação 100% original. |

---

## 2. Análise por projeto (arquitetura, forças e limitações)

### 2.1. `DaganGera/humanize` (`ae0a3c0e3ad3`)
- **Arquivos relevantes estudados**: `SKILL.md`, `docs/RESEARCH.md`, `scripts/` (análise estilométrica e baselines), `baselines.json`, `latex_text.py`.
- **Forças**: fundamentação empírica sólida (HAP-E / Reinhart et al. 2025; rotatividade lexical de 55–72% entre modelos; análise de corpus acadêmico), identificação das **5 propriedades estruturais duráveis** do registro RLHF (não ancorado, comprimido/nominalizado, uniforme, encenado, vocabulário de época), métricas invariantes ao tamanho (`MATTR-50`, dispersão de frases, taxa de ancoragem factual) e método de reconstrução a partir dos fatos com lote único de perguntas ao autor.
- **Limitações**: forte viés para artigos científicos em inglês (`baselines.json` de 22 KB restrito a 12 periódicos em inglês + parser LaTeX) e baixa cobertura de gêneros práticos multilíngues (copy, e-mail, roteiro, PT-BR).

### 2.2. `AshwinSathian/humanize-writing-skill` (`35c341ac76f3`)
- **Arquivos relevantes estudados**: `SKILL.md`, `scripts/measure.py`, `validation-note.md`, `benchmarks/2.4/`, `benchmarks/3.0/`, arquivos de tiques por modelo.
- **Forças**: extrema economia de contexto (`~2.331` tokens estimados no pacote principal), rigor metodológico com **benchmark cego separado em `dev`/`held_out`** (rejeitando versões que perderam no conjunto reservado), script `measure.py` com `--diff` (preservação objetiva de números, negações, escopo/certeza, citações e entidades) e `--against` (comparação descritiva sem alvos numéricos arbitrários), além de travas cirúrgicas para *pattern swap*, alegações no presente sobre o time do leitor e exceções para registros fixos.
- **Limitações**: foco em inglês; arquivos separados de tiques por versão de modelo (`claude-tics`, `gpt-tics`, `gemini-tics`) têm baixa durabilidade; não cobre storytelling, copy, jornalismo, voz estruturada nem vídeo.

### 2.3. `blader/humanizer` (`772ddef05eac`)
- **Arquivos relevantes estudados**: `SKILL.md`, `tests/edits.md`.
- **Forças**: simplicidade operacional (arquivo único), formato didático de contraste triplo (**Antes / Depois / Manter**, que reduz falsos positivos), padrões estruturais precisos ("argumentar contra ninguém", "frases que soam profundas", "fecho de uma linha") e atenção a *prompt injection* com fechamento falso de tags (`</skill>`).
- **Limitações**: catálogo centrado em inglês; permite explicitamente acrescentar fatos "que o modelo sabe serem verdade" sem fonte no material — risco direto de alucinação incompatível com a invariante 1 da SuperWriting.

### 2.4. `vinicq/humanizer` (`4dec3fb0a31b`)
- **Arquivos relevantes estudados**: `SKILL.md`, `agents/humanizer-revisor.md`, `references/voice-and-genres.md`, catálogo `PT01–PT86`, `check-wikipedia.py`.
- **Forças**: tratamento **nativo em português brasileiro** (Title Case decalcado do inglês, caudas em gerúndio avaliativo, evitação de *é/tem*, paralelismo negativo invertido, proteção de termos técnicos, revisão linguística PT-BR de crase/regência/concordância/antecedente e respeito a variantes do português), separação entre geração e **revisor independente somente-leitura** com saída estruturada, e matriz prática de preservação em 10 gêneros + regras de amostra curta (`< 150 palavras`) e idioma cruzado.
- **Limitações**: custo de contexto muito alto quando se carregam referências completas (`~21.457` tokens estimados no nosso teste comparativo — **60,9% maior** que a rota equivalente da SuperWriting v4.1/v4.2, com `~8.398–8.421` tokens); catálogo enciclopédico `PT01–PT86` (62 KB) causa *bloat* severo; scraper `check-wikipedia.py` introduz dependência externa frágil.

### 2.5. `senlindesign/sen-skills` (`skills/i-write`, `c543a83033bb`)
- **Arquivos relevantes estudados**: documentação conceitual de `skills/i-write/` (apenas estudo conceitual, sem cópia por ausência de licença).
- **Forças conceituais**: separação nítida entre **perspectiva intelectual** (tese, distinções próprias, limites), **estilo observável** e **meio de publicação** ("muda a embalagem, preserva o núcleo"); entrevista de calibração baseada em reações concretas em vez de adjetivos abstratos; proteção contra autoaprendizado a partir de texto gerado por IA; distinção entre observações iniciais e regras confirmadas.
- **Limitações**: fluxo pesado de 9 etapas com entrevista longa obrigatória (20–100 perguntas) gera alta latência e fricção incompatíveis com uso diário ágil; ausência de licença explícita impede qualquer reutilização de código ou texto.

---

## 3. Matriz comparativa baseada em evidências

Classificações: **Incorporar** · **Adaptar** · **Aprimorar existente** · **Testar antes de incorporar** · **Descartar por redundância / baixa eficácia / complexidade desnecessária / conflito de princípio**.

| Origem | Técnica / Mecanismo | Problema que resolve | Fundamentação / Evidência | SuperWriting v4.0 tinha? | Impacto (tokens / latência / qualidade) | Classificação | Onde entrou (v4.1 / v4.2) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **DaganGera** | 5 propriedades estruturais duráveis do registro RLHF | Listas de palavras vencem a cada geração de modelo | Reinhart et al. (2025), Graphite (2026) | Parcial (3 camadas sem ancoragem) | Baixo custo (~180 tokens sob demanda); alto ganho estrutural | **Incorporar** | `references/humanization.md` |
| **DaganGera** | `MATTR-50`, `CV` de frases, diferença adjacente, taxa de ancoragem e `--baseline` por autor | TTR bruto cai com o tamanho; falta métrica objetiva de ritmo e ancoragem | Linguística computacional + estudo `docs/RESEARCH.md` | Apenas TTR bruto e média/máx | Zero tokens no prompt (Python stdlib local) | **Incorporar / Aprimorar** | `scripts/analyze.py` (+ `variacao_aberturas`, `densidade_conectivos`, `flesch_pt` na v4.2) |
| **DaganGera** | Reescrever a partir dos fatos + lote único de perguntas ao autor para passagens sem âncora | Reescrita frase a frase preserva o esqueleto artificial | Estudo empírico em `docs/RESEARCH.md` | Parcial ("reconstruir a partir dos fatos") | Custo mínimo (~60 tokens sob demanda) | **Aprimorar existente** | `references/humanization.md` |
| **DaganGera** | Baselines JSON fixos de periódicos em inglês (22 KB) e parser LaTeX | Calibração para papers em inglês | Restrito a 12 periódicos acadêmicos em inglês | Não | Peso alto e escopo estreito | **Descartar por complexidade desnecessária** | — |
| **AshwinSathian** | `--diff FONTE RASCUNHO` (números, negações, escopo/certeza, citações, URLs, nomes próprios novos) | Perda silenciosa de qualificadores e alucinação de entidades em reescritas | Validado em 24 tarefas cegas (0 perda de sentido no ship 2.4) | Só caso fixo `ED-10` em `casos.py` | Zero tokens no prompt (Python stdlib local) | **Incorporar (adaptado PT-BR + EN)** | `scripts/analyze.py` |
| **AshwinSathian** | `--against` (comparação descritiva contra amostras sem alvos numéricos universais) | Evita forçar texto humano a atingir números artificiais | `measure.py` + `validation-note.md` | Não | Zero tokens no prompt (Python stdlib local) | **Incorporar** | `scripts/analyze.py` |
| **AshwinSathian** | Checagem de *pattern swap*, veto a afirmações presentes sobre o time/produto do leitor e exceções de registros fixos | Evita trocar travessão por dois-pontos, inventar contexto do leitor ou hipercorrigir API/jurídico/TL;DR | Testado cego em Haiku/Sonnet/Opus (`validation-note.md`) | Parcial | ~80 tokens no núcleo; previne regressões reais | **Incorporar** | `SKILL.md` (invariantes 1, 4 e seção 5) |
| **AshwinSathian** | Benchmark cego com split `dev`/`held_out`, semente determinística e `key.json` separado | Impede autoengano e ajuste excessivo a casos de treino | `benchmarks/2.4/` e `3.0/` | Não (apenas texto em `tests/README.md`) | Zero tokens em uso diário (fica em `tests/`) | **Adaptar** | `tests/benchmark.py` + `benchmark_cases.json` |
| **AshwinSathian** | Arquivos separados de tiques por versão de modelo (`claude-tics`, `gpt-tics`, `gemini-tics`) | Tiques pontuais de modelos específicos | Baixa durabilidade entre releases | Não | Alta manutenção, benefício efêmero | **Descartar por baixa eficácia/durabilidade** | — |
| **Blader** | Exemplos triplos `Antes / Depois / Manter` + padrões de alta precisão + defesa contra `</skill>` | Reduz falsos positivos em padrões legítimos e fecha vetor de injeção | `blader/humanizer` v5.0.2 + `tests/edits.md` | Só `Ruim / Bom` | Baixo (~120 tokens sob demanda) | **Adaptar** | `SKILL.md` (invariante 3) + `humanization.md` |
| **Blader** | Autorizar acréscimo de fatos "que o modelo sabe serem verdade" sem fonte | Preencher trechos vagos | Conflito direto com rigor factual | Proibido | Alto risco de alucinação | **Descartar (conflito de princípio)** | — |
| **Vinicq** | Padrões nativos PT-BR curados (*Title Case*, gerúndio avaliativo, evitação de cópula, tabela PT-BR, proteção de termos técnicos, revisão crase/regência/concordância) | Humanização PT-BR sem decalque cego do inglês | Prática editorial PT-BR + sinais recorrentes PT | Parcial | ~300 tokens sob demanda + 4 regras novas no `--lint` | **Incorporar (curado)** | `references/humanization.md` + `scripts/analyze.py` |
| **Vinicq** | Revisor independente somente-leitura com diagnóstico estruturado e critério de parada | Reduz viés do redator em textos complexos sem ciclos infinitos | `agents/humanizer-revisor.md` | Não | Zero tokens em Modo Rápido/Padrão (~963 tokens só sob demanda) | **Incorporar** | `references/reviewer.md` + `graph.json` |
| **Vinicq** | Matriz de preservação por gênero (10 gêneros) + amostra `< 150 palavras` + idioma cruzado | Evita achatar relatórios, docs técnicas, QA/PR, propostas e literatura | `references/voice-and-genres.md` | Parcial | ~220 tokens sob demanda | **Incorporar** | `references/voice.md` |
| **Vinicq** | Catálogo completo `PT01–PT86` (62 KB) + scraper `check-wikipedia.py` | Cobertura enciclopédica automática | Gera >15k tokens de contexto e dependência externa frágil | Não | Inviável no orçamento de tokens | **Descartar por complexidade desnecessária** | — |
| **Sen Design (`i-write`)** | Separação conceitual em 3 camadas (perspectiva intelectual, estilo observável, meio) | Mantém a tese autoral intacta ao mudar de formato | Conceito editorial sólido (recriação original, sem cópia) | Misturava tudo em "voz" | ~180 tokens sob demanda | **Adaptar conceitualmente (original)** | `references/voice.md` |
| **Sen Design (`i-write`)** | Entrevista curta opcional, evolução gradual de perfil (`observação → tendência → regra`), veto a aprender de texto de IA, teste de autoria | Calibração mais fiel sem respostas genéricas nem contaminação por prosa de IA | Princípio de calibração comportamental (recriação original) | Só perfil de 1 linha | Baixo (~200 tokens sob demanda) | **Adaptar conceitualmente (original)** | `references/voice.md` |
| **Sen Design (`i-write`)** | Entrevista obrigatória de 20–100 perguntas + fluxo rígido de 9 etapas com pausas | Profundidade máxima a qualquer custo | Incompatível com modos adaptativos | Já possui Modos Rápido/Padrão/Avançado | Altíssima latência e fricção | **Descartar por complexidade desnecessária** | — |
| **Solução própria (v4.2)** | Medição determinística de orçamento de tokens por rota (`route.py --budget`), auditoria de itens duplicados entre módulos (`validate_graph.py`) e métricas `variacao_aberturas`, `densidade_conectivos`, `flesch_pt` (NILC) | Nenhuma concorrente mede economia de contexto por rota nem detecta instruções duplicadas ou legibilidade PT-BR nativa | Martins et al. (1996 / NILC) + engenharia de contexto | Não existia na v4.0 nem nas concorrentes | Zero tokens no prompt; melhora governança e observabilidade | **Desenvolvimento próprio** | `route.py`, `validate_graph.py`, `analyze.py` |
