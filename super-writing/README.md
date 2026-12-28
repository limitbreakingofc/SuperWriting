# SuperWriting

Skill universal de escrita humana para agentes de IA. Fonte oficial única: [`SKILL.md`](SKILL.md).

Para roteiros de vídeo, ganchos de retenção, embalagem de YouTube, transcrições e página do narrador, instale também a skill complementar `super-writing-video/`.

## Instalação

- **Agent Skills (Claude Code, Codex, Gemini CLI, Antigravity)**: instale a pasta `super-writing/` inteira (e `super-writing-video/` se produzir vídeo/áudio).
- **Colar só o núcleo (GPT personalizado, Gem, instruções de projeto)**: use o corpo de `SKILL.md` sem o frontmatter YAML.

## Roteamento, validação e análise

```bash
# Resolver módulos e medir orçamento de tokens para uma tarefa
python3 scripts/route.py humanizar --condicao texto_ptbr --compact --budget

# Validar spec Agent Skills, orçamento (--budget), módulos órfãos, duplicatas, links, travessões e índice
python3 scripts/validate_graph.py --budget
python3 scripts/validate_graph.py --write-index

# Analisar ritmo, MATTR-50, ancoragem, aberturas, conectivos, flesch_pt, --por-frase, --genero e lint PT-BR
python3 scripts/analyze.py arquivo.md --lint --publicado --por-frase --genero noticia --json
python3 scripts/analyze.py --diff fonte.txt rascunho.txt --json
python3 scripts/analyze.py --against rascunho.txt amostra1.txt amostra2.txt
python3 scripts/analyze.py arquivo.srt --transcricao --json

# Cartão persistente de voz autoral (cria/atualiza/promove perfil e exporta cartão compacto)
python3 scripts/voice_profile.py criar --nome "Autor" --amostras amostra1.txt -o /tmp/perfil.json
python3 scripts/voice_profile.py prompt /tmp/perfil.json

# Rodar a bateria de testes (69 testes: estilometria, diff, perfil de voz, grafo, orçamento, triggers e benchmark)
python3 -m unittest discover -s tests -p 'test_*.py' -v

# Listar casos do benchmark científico (10 dev + 10 held_out)
python3 tests/benchmark.py list
```

`tests/` e `research/` servem para manutenção, avaliação científica e rastreabilidade e ficam fora do carregamento diário da skill.
