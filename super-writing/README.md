# SuperWriting

Skill universal de escrita humana para agentes de IA. Fonte oficial única: [`SKILL.md`](SKILL.md).

## Instalação

- **Agent Skills (Claude Code, Codex, Gemini CLI, Antigravity)**: instale a pasta `super-writing/` inteira. Os 22 módulos em `references/`, os scripts em `scripts/` e o teleprompter em `assets/narracao.html` funcionam juntos quando a pasta completa está disponível.
- **Colar só o núcleo (GPT personalizado, Gem, instruções de projeto)**: use o corpo de `SKILL.md` (sem o frontmatter YAML). É válido para textos comuns e correções pontuais; para tarefas especializadas, anexe os arquivos relevantes de `references/`.

## Roteamento e validação

O arquivo [`graph.json`](graph.json) declara entradas, módulos, condições, bloqueios (`impede`) e checagens (`valida`). O conteúdo editorial vive nos arquivos Markdown.

```bash
# Resolver módulos para uma tarefa
python3 scripts/route.py escrever_roteiro --condicao narrado --compact
python3 scripts/route.py escrever_roteiro --condicao narrado --explain

# Validar manifesto, links internos, numeração do SKILL.md e índice
python3 scripts/validate_graph.py

# Regenerar o bloco de rotas dentro do SKILL.md após editar graph.json
python3 scripts/validate_graph.py --write-index
```

Sem Python, o índice gerado no rodapé do `SKILL.md` resolve exatamente o mesmo grafo.

## Ferramentas locais

- **Teleprompter (`assets/narracao.html`)**: página pronta para narrar em tela por blocos, sem rolagem, com telas separadas de leitura, edição e configuração, e suporte a teclado, *clicker*, pedal e OpenDeck. Regras em [`references/narracao.md`](references/narracao.md).
- **Analisador (`scripts/analyze.py`)**: calcula palavras, frases, diversidade lexical, repetições e duração estimada de leitura/narração. Aceita texto comum e transcrições SRT/WebVTT:
  ```bash
  python3 scripts/analyze.py arquivo.srt --transcricao --json
  ```
- **Testes e pesquisa**: `tests/` e `research/` servem para manutenção e rastreabilidade — ficam fora do carregamento diário da skill. Rodar testes a partir desta pasta:
  ```bash
  python3 -m unittest discover -s tests -p 'test_*.py' -v
  ```
