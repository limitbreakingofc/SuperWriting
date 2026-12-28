# SuperWriting Video

Skill especializada em roteiros de vídeo e áudio, ganchos de retenção, YouTube, transcrições, entrega em par sincronizado (diretor e narração) e página do narrador. Fonte oficial única: [`SKILL.md`](SKILL.md).

Funciona de forma autônoma e se integra naturalmente com a skill complementar `super-writing` (voz, clareza, humanização, copy, storytelling e criatividade).

## Instalação

Instale a pasta `super-writing-video/` ao lado de `super-writing/` no diretório de skills da sua ferramenta (Claude Code, Codex, Gemini CLI, Antigravity):

```bash
cp -r super-writing-video ~/.claude/skills/super-writing-video
```

## Ferramentas locais

```bash
# Resolver módulos e medir orçamento de tokens de uma tarefa de vídeo
python3 scripts/route.py escrever_roteiro --condicao trabalhar_abertura --condicao entregar_dois_arquivos --compact --budget

# Validar sincronia integral entre arquivo do diretor e arquivo de narração
python3 scripts/check_sync.py assunto-diretor.md assunto-narracao.md

# Validar manifesto, spec Agent Skills, orçamento (--budget), duplicatas, links e índice
python3 scripts/validate_graph.py --budget

# Rodar os testes desta skill
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

- **Teleprompter (`assets/narracao.html`)**: página pronta para narrar em tela por blocos sem rolagem, com leitura, edição e configuração separadas e atalhos configuráveis para teclado, *clicker*, pedal e OpenDeck.
