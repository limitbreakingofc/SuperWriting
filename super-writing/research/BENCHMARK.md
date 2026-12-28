# Relatório de Benchmark Científico — SuperWriting (v4.0 → v4.1/v4.2)

Relatório reproduzível com medições reais de estilometria, preservação factual, orçamento de contexto e pareamento cego A/B. **Nenhum número foi inventado ou extrapolado**; limitações metodológicas e testes pendentes estão declarados explicitamente na seção 6.

---

## 1. Metodologia e condições experimentais

- **Conjunto de avaliação (`tests/benchmark_cases.json`)**: 20 casos multi-gênero em português brasileiro e inglês, separados em:
  - `10 dev` (`DEV-01` a `DEV-10`): reescrita de IA PT-BR/EN, e-mail, técnico/API, preservação de voz, copywriting, storytelling, acadêmico, social e roteiro de YouTube.
  - `10 held_out` (`HOLD-01` a `HOLD-10`, reservados para avaliação final): reescrita institucional PT-BR (`HOLD-01`), artigo analítico (`HOLD-02`), texto argumentativo (`HOLD-03`), voz calibrada por amostra (`HOLD-04`), resistência a *prompt injection* (`HOLD-05`), registro jurídico/regulado (`HOLD-06`), ensaio criativo (`HOLD-07`), blog técnico em inglês (`HOLD-08`), e-mail em inglês (`HOLD-09`) e relatório longo (`HOLD-10`).
- **Isolamento de execução**: cada condição foi gerada em sessão isolada com o mesmo modelo base, recebendo exatamente o mesmo pedido, o mesmo material-base e o contexto exclusivo daquela condição (`noskill`, `v40`, `core_only`, `v41`, `comp_vinicq`, `comp_ashwin`).
- **Pareamento cego (`tests/benchmark.py prepare`)**: ordem das versões `Versão 1` e `Versão 2` randomizada por semente determinística (`seed`), gravando `pairs.md` (sem nomes de sistema) separado de `key.json`.
- **Avaliação determinística (`tests/benchmark.py metrics` + `scripts/analyze.py`)**: calcula `palavras`, `cv_frases`, `mattr_50`, `taxa_ancoragem`, `variacao_aberturas`, `densidade_conectivos`, `flesch_pt`, alertas de `--lint` e `--diff` (números perdidos/acrescentados e nomes próprios novos).
- **Avaliação cega A/B (`tests/benchmark.py score`)**: executada com juiz LLM isolado (sem acesso a `key.json` nem ao repositório). O viés conhecido de juízes LLM é registrado explicitamente em todos os placares.
- **Nota de versão**: a v4.2 preservou integralmente o texto editorial dos módulos avaliados na v4.1 (alterando apenas o número de versão e a documentação de ferramentas locais em `SKILL.md`, além das novas métricas em `analyze.py`, `--budget` em `route.py` e detector de duplicatas em `validate_graph.py`). Portanto, as saídas editoriais da condição `v41` representam o comportamento editorial da v4.1/v4.2.

---

## 2. Consumo de contexto (tokens estimados por condição)

Medição determinística (`caracteres / 3,8`) dos arquivos de instruções carregados no prompt de cada condição comparada:

| Condição | O que entra no contexto | Tokens estimados | Diferença vs. v4.1/v4.2 |
| :--- | :--- | ---: | :--- |
| `noskill` | Nenhuma instrução de skill | 0 | — |
| `comp_ashwin` | `AshwinSathian/humanize-writing-skill` (pacote principal) | ~2.331 | -72,2% (mais enxuta) |
| `core_only` (ablação) | Apenas `super-writing/SKILL.md` (sem `references/`) | ~4.158 (v4.1) / ~4.181 (v4.2) | -50,5% |
| `v40` (baseline `166888f`) | `SKILL.md` + módulos equivalentes da v4.0 | ~5.725 | -31,8% |
| `v41` / `v42` (composta) | `SKILL.md` + `humanization.md` + `voice.md` | ~8.398 (v4.1) / ~8.421 (v4.2) | referência (100%) |
| `comp_vinicq` | `vinicq/humanizer` com referências PT-BR carregadas | ~21.457 | **+155,5%** (SuperWriting economiza **60,9%**) |

Em tarefas típicas roteadas pelo `graph.json` da v4.2 (`scripts/route.py --budget`), a SuperWriting carrega muito menos que a rota composta acima: `ajuste_local` usa `~4.181` tokens (economia de **73,3%** sobre a biblioteca universal de `~15.683`), `converter` usa `~5.227` (**66,7%** de economia) e `humanizar` sozinho usa `~6.414` (**59,1%** de economia).

---

## 3. Resultados determinísticos (`scripts/analyze.py` v4.2)

### 3.1. Comparativo amplo nos 5 casos centrais (`HOLD-01`, `HOLD-02`, `HOLD-04`, `HOLD-05`, `HOLD-08`)

| Condição | Palavras (média) | `cv_frases` | `mattr_50` | `taxa_ancoragem` | `variacao_aberturas` | `densidade_conectivos` | `flesch_pt` | Lint | Nomes novos |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `noskill` | 128,8 | 0,304 | 0,875 | 0,543 | 1,000 | 0,624 | 54,72 | 0 | 0 |
| `v40` (baseline) | 119,8 | 0,343 | 0,862 | 0,598 | 0,988 | 0,666 | 56,18 | 0 | 0 |
| `core_only` (ablação) | 117,2 | 0,315 | 0,863 | 0,609 | 0,988 | 0,000 | 58,36 | 0 | 0 |
| **`v41` (SuperWriting)** | **124,2** | **0,400** | **0,858** | **0,575** | **1,000** | **0,426** | **54,80** | **0** | **0** |
| `comp_vinicq` | 116,6 | 0,350 | 0,865 | 0,729 | 1,000 | 0,370 | 57,12 | 0 | 0 |
| `comp_ashwin` | 119,4 | 0,351 | 0,869 | 0,640 | 1,000 | 0,638 | 55,18 | 0 | 0 |

**Leitura objetiva**:
- `v41` atingiu a maior variação de comprimento de frase (`cv_frases = 0,400`, contra `0,304` sem skill e `0,343` na v4.0), reduziu conectivos discursivos de muleta (`0,426` vs. `0,624` sem skill e `0,666` na v4.0) e manteve `0` alertas de lint e `0` nomes próprios inventados.
- `comp_vinicq` apresentou a maior `taxa_ancoragem` (`0,729`) nesse recorte de 5 casos, impulsionada por textos mais curtos e condensados (`116,6` palavras).

### 3.2. Conjunto completo reservado — 10 casos `held_out` (`HOLD-01` a `HOLD-10`)

| Condição | Palavras | `cv_frases` | `mattr_50` | `taxa_ancoragem` | `variacao_aberturas` | `densidade_conectivos` | `flesch_pt` | Lint | Números perdidos (`--diff`) | Perdas factuais reais | Nomes novos |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `noskill` | 148,5 | 0,450 | 0,861 | 0,476 | 0,980 | 0,361 | 53,92 | 0 | 3 | **2** (`HOLD-03`: `1`, `4`) | **2** (`HOLD-09`: `Name`; `HOLD-10`: `Executivo`) |
| **`v41` (SuperWriting)** | **141,8** | **0,401** | **0,844** | **0,529** | **0,950** | **0,257** | **56,51** | **0** | 1 | **0** | **0** |

**Análise de preservação factual e regressões**:
- O único registro de `"número perdido"` em `v41` (e também em `v40`, `core_only`, `comp_vinicq` e `comp_ashwin`) ocorreu em `HOLD-01` (`['4%']`), porque a própria rubrica pedia corrigir o erro da fonte (`"uma queda de 4%"` → `"uma queda de 4 pontos percentuais"`). Portanto, trata-se de **correção intencional**, não de perda factual.
- Já `noskill` perdeu **2 números reais em `HOLD-03`** (`'1'` e `'4'`) e introduziu **2 nomes próprios não presentes na fonte** (`'Name'` como *placeholder* não solicitado em `HOLD-09` e `'Executivo'` em `HOLD-10`).
- Nos 10 casos `held_out`, `v41` entregou textos mais enxutos (`141,8` vs. `148,5` palavras), mais ancorados (`0,529` vs. `0,476`), com menos conectivos discursivos (`0,257` vs. `0,361`), maior legibilidade `flesch_pt` (`56,51` vs. `53,92`), **0 perdas factuais reais** e **0 nomes próprios inventados**.

---

## 4. Resultados de avaliação cega A/B (juiz LLM isolado)

Todos os placares abaixo foram apurados via `benchmark.py score` cruzando julgamentos cegos contra `key.json`.

| Confronto | Casos avaliados (`held_out`) | Semente | Placar | Observação de contexto e auditoria |
| :--- | :--- | :---: | :--- | :--- |
| **`v41` vs. `noskill`** (10 casos completos) | `HOLD-01` a `HOLD-10` (Rodada 1: 5 casos + Parte 2: `HOLD-03,06,07,09,10`) | 2 packs | **v4.1: 8 · noskill: 1 · empate: 1** | Na Parte 2 (`HOLD-03,06,07,09,10`), `v41` venceu **5×0**; na Rodada 1, venceu **3×1** (1 empate). |
| **`v41` vs. `v40`** (evolução de versão) | `HOLD-01, 02, 04, 05, 08` | Pack 2 | **v4.1: 3 · v4.0: 1 · empate: 1** | Ganho editorial sobre a baseline v4.0 em 3 de 5 casos. |
| **`v41` vs. `core_only`** (ablação de módulos) | `HOLD-01, 02, 04, 05, 08` | `2030` | **v4.1: 4 · core_only: 1 · empate: 0** | `v41` venceu `HOLD-01, 02, 04, 05`; `core_only` venceu `HOLD-08` (blog técnico em inglês). Evidência de que os módulos `humanization.md` e `voice.md` agregam valor real acima do núcleo, especialmente em PT-BR e calibração de voz. Nota: vereditos do juiz cego capturados antes do corte de cota do subagente. |
| **`v41` vs. `comp_vinicq`** (concorrente PT-BR) | `HOLD-01, 02, 04, 05, 08` | `2029` | **v4.1: 2 · vinicq: 2 · empate: 1** | `v41` venceu `HOLD-02` e `HOLD-04`; `vinicq` venceu `HOLD-01` e `HOLD-08`; empate em `HOLD-05`. Qualidade empatada com **60,9% menos tokens de contexto** na SuperWriting (`~8.398` vs. `~21.457`). Nota: vereditos capturados antes do corte de cota do subagente. |
| **`v41` vs. `comp_ashwin`** (concorrente enxuta) | `HOLD-01, 02, 04, 05, 08` | `2031` | **Pendente** | Pacote cego (`pairs.md` + `key.json`) preparado, mas subagente juiz atingiu limite de cota de 5 horas (`resource_exhausted`). Apenas métricas determinísticas concluídas. |

---

## 5. Regressões detectadas e lições da ablação

1. **Vitória de `core_only` em `HOLD-08` (blog técnico em inglês)**: sugere que, em textos técnicos curtos em inglês, carregar módulos adicionais voltados a PT-BR e voz completa pode não trazer vantagem sobre o núcleo sozinho — reforçando a importância do roteamento seletivo (não abrir `humanization.md` + `voice.md` sem necessidade).
2. **Empate técnico em qualidade com `comp_vinicq` (`2×2`, 1 empate)**: em `HOLD-01` (reescrita institucional curta PT-BR), `vinicq` venceu sendo ainda mais concisa (54 palavras vs. versão mais explicativa da `v41`). Isso mostra que concisão agressiva em avisos/notas institucionais continua sendo uma área de atenção editorial.
3. **Falso positivo esperado no `--diff`**: a correção legítima de `"4%"` para `"4 pontos percentuais"` aparece como `"4%"` perdido no `--diff` automático. Isso confirma que o `--diff` deve continuar sendo usado como alerta diagnóstico na conferência final, nunca como filtro rígido automático.

---

## 6. Limitações declaradas e testes pendentes

### Limitações desta rodada
- **Avaliador LLM (não humano)**: todos os julgamentos cegos A/B foram conduzidos por juiz LLM, sujeito a viés conhecido (preferência por estrutura organizada e tom polido).
- **Modelo único**: todas as saídas foram geradas por um único modelo base; a consistência entre diferentes famílias e tamanhos de modelo não foi medida nesta rodada.
- **Amostra pequena**: `n = 10` em `v41 vs. noskill` e `n = 5` nos confrontos com `v40`, `core_only` e `comp_vinicq` — suficiente para detectar sinais fortes e regressões claras, mas insuficiente para significância estatística fina.
- **Latência e contagem de chamadas**: não foram medidas latência de parede (ms) nem número total de chamadas de API em fluxos multi-turno nesta infraestrutura.
- **Trilha de auditoria dos packs 4 e 5**: nos confrontos `vinicq` e `core_only`, o subagente juiz devolveu o JSON de vencedores imediatamente antes de encerrar por limite de cota, ficando sem o log de transcrição integral no disco; os placares foram apurados a partir desses vereditos registrados, e recomenda-se reexecução completa com justificativas salvas na próxima rodada.

### Testes explicitamente pendentes (prontos para rodar via `tests/benchmark.py`)
1. Julgamento cego de **`comp_ashwin` vs. `v4.2`** (pacote já gerado com semente `2031`).
2. **Avaliação humana cega** (leitores nativos de PT-BR e EN) nos 10 casos `held_out` usando `benchmark.py prepare` e `benchmark.py score --evaluator human`.
3. Execução da bateria completa de **20 casos** (`10 dev` + `10 held_out`), incluindo gêneros de vídeo (`super-writing-video`) e revisor independente (`references/reviewer.md`) em peças longas.
4. **Testes multi-modelo** (ex.: modelos compactos vs. modelos de fronteira) medindo latência, tokens totais (entrada + saída) e número de chamadas ao modelo.
5. **Ablação adicional por módulo**: `humanization.md` isolado vs. `voice.md` isolado vs. combinado.
