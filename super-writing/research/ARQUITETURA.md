# Arquitetura da SuperWriting 4.34

A distribuição reúne seis pastas instaláveis. Cada uma tem instruções e referências próprias. O agente escolhe a dona da entrega e abre só as referências necessárias. O orçamento abaixo é a soma dos núcleos para fins de comparação. Uma solicitação comum usa apenas parte desse total.

| Núcleo | 4.33 | 4.34 |
| --- | ---: | ---: |
| super-writing | 4.479 | 3.091 |
| human-writing | 2.640 | 2.363 |
| spoken-writing | 2.578 | 2.568 |
| script-structure | 1.446 | 1.214 |
| hook-writing | 1.290 | 1.129 |
| super-writing-video | 2.452 | 1.486 |
| **Soma** | **14.885** | **11.851** |

Estimativa calculada com `round(len(texto) / 3.8)` para cada `SKILL.md` em UTF-8, incluindo o cabeçalho, comparada com o commit `661b703`. A redução de 20,4% mede extensão. O consumo real depende do modelo, das referências e das etapas escolhidas.

## Onde fazer cada mudança

| Responsabilidade | Fonte |
| --- | --- |
| Catálogo das seis pastas, teste conjunto e validação de versão | `super-writing/scripts/ci_check.py` |
| Regras de leitura e orçamento | `graph.json` de cada uma das duas skills com grafo |
| Resolução, validação e registro opcional | `super-writing/scripts/route.py`, `validate_graph.py` e `travessia.py` |
| Alertas compactos de escrita, gancho e vídeo | `super-writing/scripts/contrato_saida.py` |
| Correspondência entre promessa e entrega no roteiro e no par de produção | `script-structure/scripts/verificar_estrutura.py` |
| ZIP portátil sem links | `tools/empacotar.py` na raiz do checkout |

No código-fonte, os consumidores mantêm os caminhos antigos por meio de links relativos. Por isso a raiz do grafo vem da pasta pela qual o script foi chamado. Seguir o link até a implementação antes de escolher o grafo faria vídeo ler as regras de escrita. O validador importa o roteador por caminho local para permitir validar dois grafos no mesmo processo. A licença fica em cada skill para acompanhar a cópia individual.

O roteador visita as dependências em largura, indexadas por origem. Cada módulo entra uma vez. Para calcular o maior orçamento, basta ativar juntas as condições independentes. A expansão condicional só acrescenta arquivos e os bloqueios restringem ações. O validador separa as condições incompatíveis antes de medir. Se uma nova regra puder remover módulos, reavalie essa propriedade e os testes de cobertura.

## Histórico

O documento a seguir descreve a versão 4.2. Para a distribuição atual, use os dados acima.

## Documentação arquitetural da versão 4.2

Registro da evolução arquitetural da SuperWriting, fluxo operacional, responsabilidades dos módulos, critérios de roteamento, orçamento real de tokens e decisões técnicas.

---

## 1. Evolução arquitetural (v3.7 → v4.0 → v4.2)

| Dimensão | v3.7.1 (monolítica) | v4.0 (baseline auditada) | v4.2 (atual) |
| :--- | :--- | :--- | :--- |
| **Empacotamento** | 1 skill única com escrita geral + vídeo misturados | 2 skills complementares e autocontidas (`super-writing` + `super-writing-video`) | 2 skills complementares mantidas, com camada de pesquisa/benchmark isolada |
| **Núcleo universal (`SKILL.md`)** | ~5.912 tokens estimados (acima do teto de 5.000) | 119 linhas · ~3.839 tokens estimados | 120 linhas · ~4.181 tokens estimados (abaixo do teto de 5.000) |
| **Núcleo vídeo (`SKILL.md`)** | Embutido na skill única | 70 linhas · ~1.999 tokens estimados | 70 linhas · ~2.010 tokens estimados |
| **Módulos sob demanda** | 22 módulos mistos | 13 universais + 10 vídeo (23) | 14 universais (+ `reviewer.md`) + 10 vídeo (24) |
| **Verificação determinística (Level 3)** | `analyze.py` básico (contagens + TTR bruto) | + `--lint` básico e `check_sync.py` (vídeo) | + `MATTR-50`, `cv_frases`, `diff_adjacente`, `taxa_ancoragem`, `variacao_aberturas`, `densidade_conectivos`, `flesch_pt`, `--diff`, `--against`, `--baseline`, `--lint` PT-BR |
| **Governança estrutural** | Ciclos, links e índice | + spec Agent Skills, orçamento e zero travessões | + módulos órfãos, condições sem uso, itens duplicados entre módulos e `--budget` por arquivo e por rota |
| **Avaliação científica** | 126 casos manuais em `CASOS.md` | + 22 casos de ativação (`triggers.json`) | + `benchmark_cases.json` (`10 dev` + `10 held_out`) e `benchmark.py` (`list`/`prepare`/`metrics`/`score`) |
| **Testes automatizados** | 58 testes | 74 testes (`51` + `23`) | **86 testes** (`63` + `23`) |

---

## 2. Fluxo operacional (da solicitação à entrega)

```mermaid
flowchart TD
    P["1. Pedido do usuário"] --> L1{"2. Descoberta (Level 1)<br/>Fronteiras positivas e negativas"}
    L1 -->|Código, SQL, logs| N["Não dispara"]
    L1 -->|Texto geral| SW["3a. super-writing/SKILL.md<br/>(~4.181 tokens)"]
    L1 -->|Vídeo, gancho, YouTube| SWV["3b. super-writing-video/SKILL.md<br/>(~2.010 tokens)"]
    SW --> M{"4. Modo adaptativo<br/>(risco x complexidade)"}
    M -->|Rápido| G1["Geração/ajuste local direto<br/>(0 módulos extras)"]
    M -->|Padrão| R1["Roteador determinístico (route.py / graph.json)<br/>Carrega só módulos da operação"]
    M -->|Avançado| R2["Roteamento + planejamento + apuração<br/>+ revisor independente opcional (reviewer.md)"]
    R1 --> G2["5. Escrita humana desde a origem<br/>(fatos, voz, intenção, ritmo)"]
    R2 --> G2
    G1 --> C["6. Conferência proporcional"]
    G2 --> C
    C --> D["Verificação local determinística (opcional)<br/>analyze.py (--diff, --lint, --against) / check_sync.py"]
    D --> E["7. Entrega limpa (Observações fora do texto copiável)"]
```

### Modos adaptativos de processamento
- **Modo Rápido**: correção pontual, resposta curta ou recado simples. Usa só o núcleo (`ajuste_local`, 0 módulos extras), altera apenas o trecho pedido, confere sentido e entrega. Risco factual continua exigindo checagem mesmo em texto curto.
- **Modo Padrão**: e-mail, artigo comum, copy, descrição ou reescrita. Ativa somente os módulos necessários à operação pelo `graph.json` (`route.py`), gera já prevenindo sinais artificiais na origem, revisa uma vez e entrega.
- **Modo Avançado**: argumento longo, campanha, reportagem, múltiplas fontes ou risco factual/estratégico alto. Confronta versões, valida afirmações, pode usar `analyze.py --diff` e acionar o revisor independente somente-leitura (`references/reviewer.md`), encerrando assim que não restar achado alto ou médio (limite rígido de 2 rodadas de ajuste).

---

## 3. Responsabilidades dos 24 módulos

### `super-writing/references/` (14 módulos universais — total `~11.502` tokens sob demanda)

| Módulo | Linhas | Tokens est. | Responsabilidade principal |
| :--- | ---: | ---: | :--- |
| `humanization.md` | 63 | ~2.233 | 5 propriedades estruturais RLHF, reconstrução a partir dos fatos, padrões nativos PT-BR, tabela de substituições, termos protegidos e exemplos triplos `Antes/Depois/Manter`. |
| `voice.md` | 76 | ~2.007 | Identidade autoral em 3 camadas (perspectiva, estilo, meio), perfil evolutivo, amostra curta/idioma cruzado, entrevista rápida opcional, veto a aprender de texto de IA e ajustes em 10 gêneros. |
| `copywriting.md` | 34 | ~1.046 | Conversão ética, níveis de consciência, provas verificáveis, *e daí?*, risco real e exclusão honesta. |
| `reviewer.md` | 42 | ~963 | Protocolo de revisor independente somente-leitura no Modo Avançado: 8 dimensões por prioridade, achados estruturados, bloco do que manter intacto e critério de parada. |
| `creativity.md` | 27 | ~844 | Quebra de clichês em temas saturados, lentes, dissensão controlada e escolha de ângulos. |
| `storytelling.md` | 29 | ~837 | Cenas concretas, causalidade (*mas/portanto*), conflito e arco sem moral forçada. |
| `spoken.md` | 26 | ~752 | Escrita falada, cadência por respiração, repetição de nomes/números para quem ouve uma vez. |
| `psychology.md` | 15 | ~641 | Psicologia da atenção (fluência, carga cognitiva, lacuna específica, concretude, remoção de detalhe sedutor). |
| `journalism.md` | 23 | ~556 | Apuração, atribuição rigorosa, separação fato/interpretação e transparência de fontes. |
| `maintenance.md` | 23 | ~470 | Regras de manutenção, evolução controlada e higiene do repositório (fora do uso diário). |
| `argumentation.md` | 9 | ~354 | Estrutura de tese, objeções reais sem espantalho e limites explícitos da conclusão. |
| `visual.md` | 11 | ~294 | Varredura em tela, blocos curtos, acessibilidade de links/instruções (WCAG 2.2 1.3.3). |
| `attention.md` | 13 | ~281 | Diagnóstico e recuperação de queda de ritmo no meio do texto. |
| `seo.md` | 8 | ~224 | Otimização natural para busca sem encher de palavra-chave. |

### `super-writing-video/references/` (10 módulos de vídeo — total `~11.991` tokens sob demanda)

| Módulo | Linhas | Tokens est. | Responsabilidade principal |
| :--- | ---: | ---: | :--- |
| `roteiro.md` | 77 | ~2.075 | Estrutura de roteiro, linha narrativa, quadros visuais e passadas separadas de voz alta e fatos. |
| `youtube.md` | 56 | ~1.711 | Títulos, miniaturas, descrições de vídeo/canal, CTA animado e limites verificáveis da plataforma. |
| `narracao.md` | 51 | ~1.393 | Preparação e contrato de uso do teleprompter por blocos (`assets/narracao.html`). |
| `ganchos-formatos.md` | 49 | ~1.282 | Arquétipos de gancho, modelagem estrutural sem copiar e seleção guiada pelo material. |
| `roteiro-entrega.md` | 61 | ~1.268 | Entrega em par sincronizado (`diretor` + `narração`) com ativação obrigatória de `conferir_sincronia`. |
| `ganchos-dados.md` | 45 | ~1.163 | Avaliação de desempenho de aberturas com rubrica, filtros e cautela causal. |
| `ganchos.md` | 33 | ~1.029 | Princípios de abertura, alinhamento de 3 canais (fala, imagem, texto na tela) e zona de fixação. |
| `ganchos-diagnostico.md` | 41 | ~828 | Diagnóstico das 4 falhas de gancho sem reescrever quando pedido só diagnóstico. |
| `ganchos-ciclo.md` | 22 | ~772 | Progressão em ciclos com *rehook* e apostas reais ao longo do vídeo. |
| `gancho-transcricao.md` | 19 | ~470 | Seleção fiel de falas em transcrições com trava `fabricar_fala` e verificação `conferir_origem`. |

---

## 4. Critérios de roteamento e estratégia de economia de tokens

### Regra de ouro do roteamento
- **A operação manda, não o substantivo**: corrigir um acento dentro de um gancho usa `ajuste_local` (0 módulos extras), não `criar_abertura`.
- **Decisões objetivas via script determinístico**: `scripts/route.py` resolve dependências (`requer`), complementos condicionais (`ativa_se`), bloqueios e verificações a partir de `graph.json` sem gastar uma chamada extra de LLM.
- **Interpretação contextual via modelo**: classificar intenção, risco factual, necessidade de amostra autoral e escolha do modo (Rápido / Padrão / Avançado) fica com o modelo dentro do próprio turno.

### Orçamento real medido por rota (`scripts/route.py ... --budget --json`)

Estimativa determinística adotada pelo validador e pelo roteador: `caracteres / 3,8`.

| Skill | Rota representativa | Tokens carregados (est.) | Biblioteca completa (est.) | Economia vs. tudo |
| :--- | :--- | ---: | ---: | ---: |
| `super-writing` | `ajuste_local` (Modo Rápido) | ~4.181 | ~15.683 | **73,3%** |
| `super-writing` | `revisao_independente` | ~5.144 | ~15.683 | **67,2%** |
| `super-writing` | `converter` | ~5.227 | ~15.683 | **66,7%** |
| `super-writing` | `calibrar_voz` | ~6.188 | ~15.683 | **60,5%** |
| `super-writing` | `humanizar` | ~6.414 | ~15.683 | **59,1%** |
| `super-writing` | `texto_falado --condicao calibrar_com_amostra` | ~6.940 | ~15.683 | **55,7%** |
| `super-writing` | `humanizar calibrar_voz` (rota composta pesada) | ~8.421 | ~15.683 | **46,3%** |
| `super-writing-video` | `ajuste_local` | ~2.010 | ~14.001 | **85,6%** |
| `super-writing-video` | `criar_abertura` | ~3.039 | ~14.001 | **78,3%** |
| `super-writing-video` | `titulo_ou_descricao` | ~3.721 | ~14.001 | **73,4%** |
| `super-writing-video` | `escrever_roteiro` + abertura + par sincronizado | ~6.382 | ~14.001 | **54,4%** |

### Isolamento de ferramentas de desenvolvimento
Os diretórios `super-writing/tests/` (86 testes totais contando vídeo + benchmark) e `super-writing/research/` (fontes, auditoria, comparativo, arquitetura, benchmark e relatório executivo) são completamente excluídos do `graph.json` e do carregamento diário. O usuário nunca paga custo de contexto por manutenção ou pesquisa durante tarefas normais de escrita.

---

## 5. Decisões técnicas e justificativas

1. **Manter duas skills separadas em vez de reunificar**: evita carregar ~14.000 tokens de domínio de vídeo em tarefas de texto geral e vice-versa, mantendo ambos os `SKILL.md` abaixo do teto de 5.000 tokens.
2. **Python 3 stdlib com zero dependências externas**: garante execução imediata e determinística em qualquer VM/ambiente de agente sem `pip install`, conflito de versões ou risco de segurança na cadeia de suprimentos.
3. **Métricas como diagnóstico, nunca como alvo rígido**: `MATTR-50`, `cv_frases`, `taxa_ancoragem`, `variacao_aberturas`, `densidade_conectivos` e `flesch_pt` revelam sintomas objetivos, mas não substituem julgamento editorial nem impõem distribuição universal única entre gêneros.
4. **Revisor independente como módulo opcional no Modo Avançado**: evita dobrar chamadas de modelo em tarefas simples, reservando a revisão isolada para peças de alto risco factual ou estratégico, com limite rígido de 2 rodadas.
5. **Detector de duplicatas e `--budget` no validador**: impede regressão silenciosa de inflação de contexto e repetição de regras entre `SKILL.md` e `references/` à medida que a skill evolui.
