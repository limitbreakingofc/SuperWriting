# SuperWriting Video

Skill especializada em roteiros de vídeo e áudio, ganchos de retenção, YouTube, transcrições, entrega em par sincronizado (diretor e narração) e página do narrador. Fonte oficial única: [`SKILL.md`](SKILL.md).

Funciona de forma autônoma e se integra naturalmente com a skill complementar `super-writing` (voz, clareza, humanização, copy, storytelling e criatividade).

## Instalação

Três caminhos, do mais completo ao mais simples. A skill não tem dependência além de Python 3 (só biblioteca padrão) para os scripts locais; o núcleo em Markdown funciona sem script nenhum.

### 1. Pela CLI `skills` (npx)

```bash
npx skills add <owner>/<repo>
```

Forma genérica documentada da CLI do projeto vercel-labs/skills, que instala skills em vários agentes. Avisos antes de rodar: exige Node.js instalado; a CLI coleta telemetria anônima, desligável conforme a documentação dela, confira como desligar se isso importar para você. `<owner>/<repo>` é o repositório onde estas pastas forem publicadas. A confirmar na publicação, testando de verdade: o comando exato com o repositório real, como escolher as duas skills (`super-writing` e `super-writing-video`) e o agente de destino nas opções da CLI, e se a instalação preserva `scripts/`, `assets/` e `LICENSE`.

### 2. Manual, pela pasta

Copie a pasta `super-writing-video/` inteira para o diretório de skills da sua ferramenta (Claude Code, Codex, Gemini CLI, Antigravity e outros que leem o formato Agent Skills), ao lado de `super-writing/`:

```bash
cp -r super-writing-video ~/.claude/skills/super-writing-video
cp -r super-writing ~/.claude/skills/super-writing
```

Ajuste o destino ao diretório da sua ferramenta. Manter as duas lado a lado é o que permite ao `ci_check.py` conferir a sincronia de versão entre elas.

### 3. Colar só o núcleo, para web sem arquivos

Em ambiente sem acesso a arquivos (GPT personalizado, Gem, instruções de projeto e similares), cole o corpo de `SKILL.md` sem o frontmatter YAML, junto com o núcleo de `super-writing/SKILL.md` se quiser voz e humanização. O núcleo carrega as invariantes e o método; o que fica de fora são os módulos de `references/`, os scripts e a página do narrador em `assets/`, então roteiro e embalagem rodam só com o núcleo e a página de leitura não vai junto.

### Nota sobre plugin no ecossistema GPT

No ecossistema GPT, skill é o formato de autoria e plugin é o formato de distribuição: empacotar estas skills também como plugin só de skill é um passo de distribuição futuro, ainda não incluído aqui e a testar quando for feito. Até lá, os caminhos acima são os suportados.

## Licença

MIT, no arquivo [`LICENSE`](LICENSE) e no campo `license` do frontmatter do `SKILL.md`. Use, copie e adapte mantendo o aviso de copyright.

## Ferramentas locais

```bash
# Resolver módulos, índice de seções e orçamento de tokens de uma tarefa de vídeo
python3 scripts/route.py escrever_roteiro --condicao trabalhar_abertura --condicao entregar_dois_arquivos --compact --budget
python3 scripts/route.py criar_abertura --secoes --budget

# Validar sincronia integral e contrato narrativo entre arquivo do diretor e arquivo de narração
python3 scripts/check_sync.py assunto-diretor.md assunto-narracao.md

# Analisar retenção real, pontuar gancho pelo elo mais fraco e validar embalagem YouTube
python3 scripts/retencao.py dados-retencao.csv
python3 scripts/pontuar_gancho.py "O backup estava ligado há 6 meses e voltou vazio."
python3 scripts/validar_embalagem.py embalagem.md

# Validar manifesto, spec Agent Skills, orçamento (--budget), duplicatas, links e índice
# (--ci anota no formato do GitHub Actions; --check-external-links usa rede, o padrão não)
python3 scripts/validate_graph.py --budget
python3 scripts/validate_graph.py --ci --check-external-links

# CI mínimo: validate_graph + bateria de testes + higiene de prefixo + sincronia de versão com a skill irmã
python3 scripts/ci_check.py --ci --with-sibling

# Rodar os testes desta skill
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

- **Teleprompter (`assets/narracao.html`)**: página pronta para narrar em tela por blocos sem rolagem, com leitura, edição e configuração separadas e atalhos configuráveis para teclado, *clicker*, pedal e OpenDeck.
