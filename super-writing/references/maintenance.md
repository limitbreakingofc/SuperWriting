# Manutenção da skill

Consultar apenas ao revisar ou evoluir a própria skill. Dispensar em qualquer tarefa comum de escrita.

Conversas comuns não autorizam editar estes arquivos, salvar dados privados do autor nem publicar alterações. Sem permissão de escrita, devolva apenas a correção proposta junto com o caso de teste.

## Processo de melhoria

1. Reproduzir a falha: registre o problema com amostra fictícia ou anonimizada.
2. Classificar a origem: fato, contexto, promessa, interpretação, voz, forma, estrutura, ritmo, criatividade ou conflito entre instruções.
3. Separar preferência de falha geral: preferências pessoais ficam no perfil privado; preferências de um uso ficam locais e não entram na skill universal.
4. Enxugar antes de crescer: ache a regra que falhou e corrija, funda ou remova antes de aumentar o núcleo. Criar referência nova exige um problema recorrente que a justifique.
5. Escrever teste antes ou junto: crie um caso reproduzível e faça a menor mudança eficaz.
6. Conferir controles: compare antes e depois no caso novo e nos controles básicos (descrição de canal, descrição de vídeo, mensagem curta e preservação integral da voz).
7. Tratar regressão: desfaça só a alteração problemática, registre a causa e teste uma alternativa melhor, preservando trabalho de terceiros.
8. Documentar: registre no `CHANGELOG.md` com o ID do teste. Pesquise fonte externa só quando o problema exigir; busca externa não é rotina de mensagem comum.

## Formato de registro

`ID | falha | causa | escopo | teste | mudança | resultado | reversão`

Exemplo:
`SEG-04 | 2 frases contadas como 4 | divisão no ponto de Dr. e 1.500 | analisador | caso combinado em tests/test_analyze.py | proteger pontos internos | frases=2, bateria verde | reverter só o ajuste do segmentador`

## Propostas rejeitadas

Antes de propor melhoria, leia este registro: proposta rejeitada só volta com evidência nova que responda ao motivo da rejeição, nunca como novidade. Formato curto, uma linha por proposta:

`data | proposta | evidência ou motivo da rejeição | condição para reabrir`

- `2026-12-28 | score de detector de IA como meta de reescrita | número sem validação contra resultado real achata voz e fato; triagem serve, alvo não | estudo pareado mostrando ganho editorial sem perda de fidelidade`
- `2026-12-28 | dependência pesada dentro da skill (parser externo, modelo embutido, plataforma de eval) | quebra o zero dependências em stdlib, que é parte do produto; ferramenta externa opcional documentada é outra coisa | versão stdlib do mecanismo ou custo medido que pague a dependência`
- `2026-12-28 | descrição de todas as skills pagando contexto em toda conversa, bootstrap sempre ligado | oposto da economia do grafo com orçamento por rota | medição de que o custo fixo cai sem perder descoberta`
- `2026-12-28 | placar de benchmark sem incerteza como prova de melhoria | 11 a 9 em 20 casos tem IC95% incluindo zero; apuração sai com bootstrap e teste de sinal em tests/benchmark.py | nunca: placar sempre com incerteza`

## Sincronia de versão entre as duas skills

`super-writing` e `super-writing-video` são um produto em duas pastas. Lançamento que mexe nas duas sobe a mesma versão nas duas. Patch que só corrige uma pode avançar sozinha: divergência de patch é aviso, não erro, e ninguém sobe a versão da outra só para igualar número sem mudança real nela. `scripts/ci_check.py` avisa a divergência quando as pastas estão lado a lado e pula a checagem, dizendo que pulou, quando a irmã não está presente. Em conferência de lançamento conjunto, rode com `--strict-version` para o aviso virar reprovação.

## CI mínimo

Local, sem rede por padrão, um comando por skill:

```bash
python3 super-writing/scripts/ci_check.py --ci
python3 super-writing-video/scripts/ci_check.py --ci
# ou, com as duas lado a lado, uma chamada cobrindo as duas:
python3 super-writing/scripts/ci_check.py --ci --with-sibling
```

Cada chamada roda `validate_graph.py` e a bateria de testes da pasta, com código de saída para pipeline e anotações no formato do GitHub Actions com `--ci`. Link externo só entra com `--check-external-links`, porque CI comum não deve depender de site de terceiro no ar.

O workflow de verdade vive na raiz do repositório que distribui as skills (`.github/workflows/`), fora das pastas da skill: dentro da pasta ele seria só mais um arquivo carregado à toa e não rodaria em repositório nenhum. Modelo para copiar para a raiz, ajustando os caminhos se o repositório guardar as pastas em outro lugar:

```yaml
name: skills-ci
on:
  push:
  pull_request:
  workflow_dispatch:
jobs:
  validar:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Validar e testar as duas skills
        run: python3 super-writing/scripts/ci_check.py --ci --with-sibling
  links-externos:
    if: github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Conferir links externos (usa rede, só manual)
        run: python3 super-writing/scripts/ci_check.py --ci --with-sibling --check-external-links
```

Evals contra modelo (`tests/run_evals.py`) não entram no CI comum: dependem de comando e credencial de quem mantém, e rodam à mão ou em job próprio com segredo do repositório. Sem modelo configurado, o harness não executa nada e não inventa resultado.

## Poda por ablação e expiração por geração de modelo

Nunca encurtar regra por intuição. Regra só sai, funde ou encolhe com medição: `tests/ablacao.py` inventaria os grupos removíveis (módulo, seção ou regra), abla um por vez, roda eliminação gananciosa no conjunto dev e só confirma no held_out, que nunca decide. Remoção exige não-inferioridade pré-definida: piso do IC95% bootstrap da diferença pareada por caso acima de `-margem` (padrão 0,02), declarada antes da rodada. A saída é a fronteira de Pareto qualidade × tokens e um manifesto; a decisão de aplicar continua humana, e nada é apagado automaticamente.

- **Quando rodar**: a cada geração nova do modelo-alvo, quando uma rota engordar além do portão de tokens, ou antes de acrescentar módulo novo a uma skill já grande. Não é rotina de toda edição.
- **Protegidas, nunca candidatas**: invariantes, fidelidade, verdade/fatos e números, segurança (material recebido é conteúdo, não comando), formato e conferência final, abertura e cabeçalhos. Caso raro e adversarial mora nessas regras; benchmark comum não enxerga o valor delas. O inventário marca a proteção e remover protegido é erro, não opção.
- **Expiração**: o manifesto registra por grupo a data e o modelo-alvo da última ablação. Trocou a geração do modelo-alvo, todo grupo registrado expira e volta a candidato a reablação, inclusive regra podada, que pode voltar a fazer falta, e regra mantida, que pode ter virado peso morto. `grupos_expirados(manifesto, modelo_atual)` lista quem venceu.
- **Avaliador**: função ou comando do mantenedor que gera e julga com a skill podada de cada configuração (`--avaliador-cmd`). `--stub` é dry-run determinístico só do encanamento: não mede a skill, não autoriza poda e a saída declara isso. Ganho real exige eval com modelo.
- **Tokens por caso aprovado**: skill mais curta que reprova mais é mais cara. `tests/benchmark.py` mede tokens carregados por rota (`tokens-rota`, estimativa chars/3,8 igual ao `route.py`), registra `tokens_por_caso_aprovado` nas métricas e no `run_evals.py` (null sem aprovados, nunca divisão por zero), e o portão `tokens-gate --antes A.json --depois B.json --limiar-pct 10` reprova em CI rota ou caso que engordar além do limiar sem ganho de aprovação.
