# SuperWriting

Skill de escrita universal. Fonte oficial única: `SKILL.md` desta pasta.

## Instalação

- Plataformas que leem o formato Agent Skills (Claude, Codex, Gemini CLI,
  Antigravity): instale a pasta `super-writing/` inteira. Os módulos em
  `references/` e o analisador em `scripts/` só funcionam com a pasta completa.
- Colar só o corpo do `SKILL.md` em outra ferramenta (GPT personalizado, Gem,
  instruções de projeto) entrega o núcleo, sem o conteúdo das referências
  vinculadas nem o script de métricas. É uso válido e mais econômico, com
  profundidade menor nas áreas dos módulos.
- `tests/` e `research/` são manutenção e fundamentação; não entram no uso
  diário da skill.


Testes: `python3 -m unittest discover -s tests -p 'test_*.py'` a partir da pasta da skill. Analisador de transcrição: `python3 scripts/analyze.py arquivo.txt --transcricao --json` ignora marcações de tempo; sem Python, a revisão editorial segue pelo núcleo e referências.
