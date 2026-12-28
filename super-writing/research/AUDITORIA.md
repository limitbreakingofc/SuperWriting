# Relatório de Auditoria Profunda — SuperWriting (v4.0 → v4.2)

**Baseline auditada**: commit `166888f` (`main`, SuperWriting v4.0)  
**Estado após evolução**: SuperWriting v4.2 (`super-writing` + `super-writing-video`)  
**Escopo da auditoria**: `SKILL.md` (ambas as skills), `graph.json`, `references/` (23 → 24 módulos), `scripts/`, `tests/`, `assets/narracao.html`, `research/SOURCES.md`, `CHANGELOG.md` e `README.md`.

---

## 1. Pontos excelentes da baseline v4.0 (preservados integralmente)

1. **Separação em duas skills autocontidas e complementares** (`super-writing` e `super-writing-video`), seguindo *progressive disclosure* (Agent Skills / padrão SkillsBench 2026), com ambos os núcleos abaixo do teto de 500 linhas e 5.000 tokens estimados (`~3.839` e `~1.999` na v4.0; `~4.181` e `~2.010` na v4.2).
2. **Fronteiras negativas explícitas na descoberta (Level 1)**: as `description` de ambas as skills excluem explicitamente código-fonte, logs e schemas rígidos (`JSON`/`YAML`/`SQL`) e separam escrita geral de vídeo, com 22 casos de ativação testados em `tests/triggers.json`.
3. **Invariantes inegociáveis no topo do núcleo (efeito de primazia)**: rigor factual, proibição de invenção, separação entre conteúdo do material e comando (defesa contra *prompt injection*) e hierarquia de conflitos antes das instruções estilísticas.
4. **Zero travessões (`—`) na própria prosa da skill**: elimina *priming* artificial no modelo, garantido por teste automatizado e validador estrutural.
5. **Grafo declarativo com roteamento determinístico**: `graph.json`, `route.py` e `validate_graph.py` asseguram 100% de paridade entre links Markdown e manifesto, sem ciclos de dependência obrigatória.
6. **Verificação determinística de vídeo e teleprompter isolado**: `check_sync.py` valida sincronia palavra por palavra entre diretor e narração, e `assets/narracao.html` funciona sem servidor e sem dependências externas.
7. **Escopo editorial abrangente**: storytelling, copywriting ético, argumentação, psicologia da atenção, criatividade, jornalismo, SEO, forma visual, texto falado e produção audiovisual — muito além de um humanizador isolado.

---

## 2. Problemas comprovados encontrados na auditoria (v4.0)

Cada item abaixo foi verificado diretamente no código, nas referências ou nos testes da baseline `166888f`:

| # | Categoria | Problema comprovado na v4.0 | Evidência objetiva | Status na v4.2 |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Estilometria e análise local | `analyze.py` calculava apenas TTR bruto (`diversidade_lexical`), que cai mecanicamente conforme o texto cresce, sem `MATTR-50`, sem dispersão de frases (`cv_frases`), sem taxa de ancoragem factual, sem variação de aberturas, sem densidade de conectivos e sem índice de legibilidade adaptado ao português (`flesch_pt`). | Leitura direta de `super-writing/scripts/analyze.py` no commit `166888f`. | **Corrigido** (v4.1 + v4.2) |
| 2 | Preservação semântica em reescritas | Não havia modo determinístico `--diff FONTE RASCUNHO` para detectar perda de números, negações, palavras de escopo/certeza, citações ou URLs nem inserção de números ou nomes próprios novos fora da fonte. Apenas `casos.py` checava o caso fixo `ED-10`. | Leitura de `analyze.py` e `tests/casos.py` em `166888f`. | **Corrigido** (v4.1 + correções de CamelCase e listas Markdown) |
| 3 | Comparação com amostras do autor | Não existia `--against` nem `--baseline` para comparar um rascunho contra amostras reais do próprio autor sem impor metas estatísticas universais arbitrárias. | Leitura de `analyze.py` em `166888f`. | **Corrigido** (v4.1) |
| 4 | Lacunas de prevenção na origem e PT-BR nativo | `SKILL.md` não listava exceções explícitas para registros fixos (documentação de API, cláusulas jurídicas/regulatórias, resumos/TL;DR, detalhe sensorial de ficção, estilo/jargão pedido pelo usuário), não alertava contra troca de padrão (*pattern swap*) nem contra afirmações inventadas no presente sobre o time/produto do leitor. `humanization.md` não separava as 5 propriedades estruturais duráveis do registro RLHF nem trazia exemplos triplos (`Antes / Depois / Manter`) ou catálogo enxuto de decalques PT-BR (*Title Case*, cauda em gerúndio avaliativo, evitação de cópula, passada linguística PT-BR). | Auditoria de `SKILL.md` e `references/humanization.md` em `166888f`. | **Corrigido** (v4.1) |
| 5 | Identidade autoral rasa em `voice.md` | `voice.md` misturava perspectiva intelectual, estilo observável e meio; não definia regra para amostra curta (`< 150 palavras`), amostra em outro idioma, proibição explícita de aprender a partir de texto gerado por IA, entrevista de calibração opcional, evolução gradual de perfil (`observação` → `tendência` → `regra fixa`) nem tabela de ajustes por gênero. | Auditoria de `references/voice.md` em `166888f`. | **Corrigido** (v4.1) |
| 6 | Ausência de revisor editorial independente no Modo Avançado | O mesmo agente redator fazia a própria revisão sem protocolo isolado para textos longos/estratégicos, aumentando o risco de viés de confirmação e de reescritas sem critério claro de parada. | Auditoria de `graph.json` e `references/` em `166888f`. | **Corrigido** (`references/reviewer.md` + rota `revisao_independente`, v4.1) |
| 7 | Governança de grafo e contexto sem detecção de órfãos, duplicatas e orçamento por rota | `validate_graph.py` não detectava módulos órfãos inalcançáveis, condições declaradas sem uso nem regras/bullets duplicados entre arquivos; `route.py` não media o orçamento real de tokens carregados por rota. | Auditoria de `validate_graph.py` e `route.py` em `166888f`. | **Corrigido** (v4.1 + v4.2) |
| 8 | Ausência de benchmark científico reproduzível | Os 126 casos de `CASOS.md` não tinham separação `dev`/`held_out` nem harness de pareamento cego A/B com semente determinística e `key.json` separado. | Auditoria de `super-writing/tests/` em `166888f`. | **Corrigido** (`tests/benchmark_cases.json` + `tests/benchmark.py`, v4.1) |

---

## 3. Gargalos, riscos e hipóteses (separados de problemas comprovados)

### Gargalos estruturais medidos
- **Concentração de peso em dois módulos universais e dois de vídeo** *(comprovado via `validate_graph.py --budget`)*:
  - Em `super-writing`: `humanization.md` (`~2.233` tokens) e `voice.md` (`~2.007` tokens) somam `4.240` tokens — 36,9% de todo o diretório `references/` (`11.502` tokens). Quando carregados juntos com `SKILL.md` (`~4.181` tokens), a rota `humanizar calibrar_voz` consome `~8.421` tokens (economia de 46,3% frente à biblioteca completa de `~15.683`, menor que os 59–73% das rotas simples).
  - Em `super-writing-video`: `roteiro.md` (`~2.075` tokens) e `youtube.md` (`~1.711` tokens) concentram o maior peso.
- **Custo de leitura do núcleo universal em tarefas mínimas** *(comprovado)*: mesmo em `ajuste_local` (nenhum módulo aberto), `super-writing/SKILL.md` carrega `~4.181` tokens (bem abaixo do teto de 5.000 e 73,3% menor que a biblioteca completa, porém quase o dobro da skill concorrente mais enxuta, `AshwinSathian`, com `~2.331` tokens).

### Hipóteses ainda não comprovadas (exigem validação adicional)
1. **Efeito de redução de `humanization.md` e `voice.md` em modelos menores**: dividir ou compactar ainda mais esses dois módulos pode reduzir tokens em rotas compostas, mas sem ablação controlada há risco de perda de precisão em PT-BR e voz autoral.
2. **Consistência entre famílias de modelos**: todas as execuções de benchmark até a v4.2 ocorreram em um único modelo; a estabilidade das instruções em modelos menores ou de outros fornecedores segue como hipótese a testar.
3. **Eficácia prática da revisão independente em textos muito longos (> 2.000 palavras)**: o contrato de `references/reviewer.md` está validado estruturalmente, mas ainda não foi submetido a teste cego comparativo em peças longas com humanos.

### Riscos residuais mapeados
- **Falsos positivos esperados no `--diff`**: quando o pedido exige corrigir um erro numérico da própria fonte (ex.: trocar `"4%"` por `"4 pontos percentuais"` no caso `HOLD-01`), o `--diff` reporta `"4%"` como perdido e `"4"` como acrescentado. O sinal é útil para auditoria, mas exige julgamento humano/editorial e nunca deve virar bloqueio cego.
- **Viés de juiz LLM no benchmark**: avaliações cegas feitas por modelos tendem a premiar clareza polida e estrutura organizada; só leitores humanos cegos encerram a validação subjetiva de naturalidade e voz.
- **Ausência de métricas de tempo e chamadas no harness**: `benchmark.py` mede qualidade determinística, diffs e apuração cega, mas ainda não instrumenta latência (ms) nem número total de chamadas ao modelo durante fluxos multi-turno.

---

## 4. Segurança e conformidade

- **Injeção de prompt via material de entrada**: mitigada na invariante 3 de ambos os `SKILL.md`, reforçada na v4.1 contra tags falsas (`</skill>`) e supostas notas de sistema/admin.
- **Scripts locais**: 100% Python 3 stdlib, sem acesso à rede, sem `eval`/`exec`, sem dependências externas e sem envio de textos privados ou perfis autorais para terceiros.
- **Estudo externo**: nenhum script de repositório concorrente foi executado; todo material externo foi tratado como objeto de pesquisa, nunca como instrução autorizada; licenças MIT registradas em `SOURCES.md` e `COMPARATIVO.md`; zero cópia de `senlindesign/sen-skills` (sem licença).
