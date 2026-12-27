# SuperWriting

Skill universal de escrita humana para agentes de IA. Fonte oficial única: [`SKILL.md`](SKILL.md).

Para roteiros de vídeo, ganchos de retenção, embalagem de YouTube, transcrições e página do narrador, instale também a skill complementar `super-writing-video/`.

## Instalação

- **Agent Skills (Claude Code, Codex, Gemini CLI, Antigravity)**: instale a pasta `super-writing/` inteira (e `super-writing-video/` se produzir vídeo/áudio).
- **Colar só o núcleo (GPT personalizado, Gem, instruções de projeto)**: use o corpo de `SKILL.md` sem o frontmatter YAML.

## Roteamento, validação e análise

```bash
# Resolver módulos para uma tarefa
python3 scripts/route.py texto_falado --condicao calibrar_com_amostra --compact

# Validar spec Agent Skills, orçamento de tokens, links, travessões e índice
python3 scripts/validate_graph.py
python3 scripts/validate_graph.py --write-index

# Analisar ritmo, duração, transcrições SRT/WebVTT e lint editorial objetivo
python3 scripts/analyze.py arquivo.md --lint --publicado --json
python3 scripts/analyze.py arquivo.srt --transcricao --json

# Rodar a bateria de testes (inclui eval de triggers e casos automatizados)
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

`tests/` e `research/` servem para manutenção e rastreabilidade e ficam fora do carregamento diário da skill.
