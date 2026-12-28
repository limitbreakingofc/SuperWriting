# SuperWriting

Skill universal de escrita humana para agentes de IA. Fonte oficial única: [`SKILL.md`](SKILL.md).

Para roteiros de vídeo, ganchos de retenção, embalagem de YouTube, transcrições e página do narrador, instale também a skill complementar `super-writing-video/`.

## Instalação

Três caminhos, do mais completo ao mais simples. A skill não tem dependência além de Python 3 (só biblioteca padrão) para os scripts locais; o núcleo em Markdown funciona sem script nenhum.

### 1. Pela CLI `skills` (npx)

```bash
npx skills add <owner>/<repo>
```

Forma genérica documentada da CLI do projeto vercel-labs/skills, que instala skills em vários agentes. Avisos antes de rodar: exige Node.js instalado; a CLI coleta telemetria anônima, desligável conforme a documentação dela, confira como desligar se isso importar para você. `<owner>/<repo>` é o repositório onde estas pastas forem publicadas. A confirmar na publicação, testando de verdade: o comando exato com o repositório real, como escolher as duas skills (`super-writing` e `super-writing-video`) e o agente de destino nas opções da CLI, e se a instalação preserva `scripts/`, `tests/` e `LICENSE`.

### 2. Manual, pela pasta

Copie a pasta `super-writing/` inteira para o diretório de skills da sua ferramenta (Claude Code, Codex, Gemini CLI, Antigravity e outros que leem o formato Agent Skills), e `super-writing-video/` ao lado dela se produzir vídeo ou áudio:

```bash
cp -r super-writing ~/.claude/skills/super-writing
cp -r super-writing-video ~/.claude/skills/super-writing-video
```

Ajuste o destino ao diretório da sua ferramenta. Manter as duas lado a lado é o que permite ao `ci_check.py` conferir a sincronia de versão entre elas.

### 3. Colar só o núcleo, para web sem arquivos

Em ambiente sem acesso a arquivos (GPT personalizado, Gem, instruções de projeto e similares), cole o corpo de `SKILL.md` sem o frontmatter YAML. O núcleo carrega as invariantes e o método; o que fica de fora são os módulos de `references/` e os scripts, então tarefas que pediriam um módulo específico rodam só com o núcleo. Para vídeo nesse ambiente, cole também o núcleo de `super-writing-video/SKILL.md`.

### Nota sobre plugin no ecossistema GPT

No ecossistema GPT, skill é o formato de autoria e plugin é o formato de distribuição: empacotar estas skills também como plugin só de skill é um passo de distribuição futuro, ainda não incluído aqui e a testar quando for feito. Até lá, os caminhos acima são os suportados.

## Licença

MIT, no arquivo [`LICENSE`](LICENSE) e no campo `license` do frontmatter do `SKILL.md`. Use, copie e adapte mantendo o aviso de copyright.

## Roteamento, validação e análise

```bash
# Resolver módulos, modo editorial, seções e orçamento de tokens para uma tarefa
python3 scripts/route.py humanizar --condicao texto_ptbr --compact --budget
python3 scripts/route.py argumento --genero ensaio --secoes --budget

# Validar spec Agent Skills, orçamento (--budget), módulos órfãos, duplicatas, links, travessões e índice
# (--ci anota no formato do GitHub Actions; --check-external-links usa rede, o padrão não)
python3 scripts/validate_graph.py --budget
python3 scripts/validate_graph.py --write-index
python3 scripts/validate_graph.py --ci --check-external-links

# CI mínimo: validate_graph + bateria de testes + higiene de prefixo + sincronia de versão com a skill irmã
python3 scripts/ci_check.py --ci --with-sibling

# Analisar ritmo, MATTR-50, MTLD, ancoragem, aberturas, conectivos, flesch_pt, triagem, --por-frase, --genero e lint PT-BR
python3 scripts/analyze.py arquivo.md --triagem --lint --publicado --por-frase --genero noticia --json
python3 scripts/analyze.py --diff fonte.txt rascunho.txt --json
python3 scripts/analyze.py --against rascunho.txt amostra1.txt amostra2.txt
python3 scripts/analyze.py arquivo.srt --transcricao --json

# Cartão persistente de voz autoral (cria/atualiza/remove/promove perfil e exporta cartão compacto)
python3 scripts/voice_profile.py criar --nome "Autor" --amostras amostra1.txt -o /tmp/perfil.json
python3 scripts/voice_profile.py prompt /tmp/perfil.json

# Rodar a bateria de testes (estilometria, diff, perfil de voz, grafo, orçamento,
# triggers, benchmark com incerteza, ablação, casos automáticos e harness de evals)
python3 -m unittest discover -s tests -p 'test_*.py' -v

# Listar casos do benchmark científico (36 casos: 15 dev + 21 held_out)
python3 tests/benchmark.py list

# Evals contra modelo: plano sem chamar modelo, e execução real com comando seu
python3 tests/run_evals.py --dry-run
python3 tests/run_evals.py --model-cmd 'seu-comando-de-modelo' --mode triggers --split held_out
```

`tests/` e `research/` servem para manutenção, avaliação científica e rastreabilidade e ficam fora do carregamento diário da skill.
