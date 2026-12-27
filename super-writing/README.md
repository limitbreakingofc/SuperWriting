# SuperWriting

Skill de escrita universal. Fonte oficial única: `SKILL.md` desta pasta.

## Instalação

- Plataformas que leem o formato Agent Skills (Claude, Codex, Gemini CLI,
  Antigravity): instale a pasta `super-writing/` inteira. Os módulos em
  `references/`, a página do narrador em `assets/narracao.html` e o analisador em `scripts/` só funcionam com a pasta completa.
- Colar só o corpo do `SKILL.md` em outra ferramenta (GPT personalizado, Gem,
  instruções de projeto) entrega o núcleo e o índice de rotas, sem o conteúdo
  das referências vinculadas nem os scripts. É uso válido e mais econômico,
  com profundidade menor nas áreas dos módulos; correção pontual e texto
  comum funcionam só com o núcleo.
- `graph.json` registra entradas, módulos e ligações (requer, ativa_se,
  ver_tambem, impede, valida) para seleção e validação; o conteúdo editorial
  fica nos Markdown. Sem Python, o índice gerado no `SKILL.md` decide igual.
  Com Python: `python3 scripts/route.py escrever_roteiro --condicao narrado
  --explain` mostra arquivos e motivos; `python3 scripts/validate_graph.py`
  confere manifesto, links e índice (`--write-index` regenera o índice).
- Roteiro para narrar em tela: `references/narracao.md` desenha a página de
  leitura por blocos e `assets/narracao.html` é o modelo pronto, um bloco
  inteiro por vez sem rolagem, edição e configuração separadas da leitura,
  atalhos configuráveis para teclado, clicker, pedal e OpenDeck.
- `tests/` e `research/` são manutenção e fundamentação; não entram no uso
  diário da skill.


Testes: `python3 -m unittest discover -s tests -p 'test_*.py'` a partir da pasta da skill. Analisador de transcrição: `python3 scripts/analyze.py arquivo.txt --transcricao --json` ignora marcações de tempo; sem Python, a revisão editorial segue pelo núcleo e referências.
