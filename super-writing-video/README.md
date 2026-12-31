# SuperWriting — super-writing-video

Prepara títulos, miniaturas e descrições de YouTube, o par sincronizado de diretor e narração e a página do narrador. Todo texto entregue — título, descrição, CTA, diretor e narração — passa sempre pela `human-writing` antes da entrega, mesmo quando parece limpo: nenhum texto sai sem essa passagem. O método está no [núcleo](SKILL.md). Para definir os blocos do roteiro use `script-structure`. Para criar ou diagnosticar a abertura use `hook-writing`.

## Instalação

Extraia o [ZIP portátil](https://github.com/limitbreakingofc/SuperWriting/releases/download/v4.37/SuperWriting-4.37.zip) e escolha as seis skills no instalador.

```bash
npx skills add ./pasta-extraida
```

Para usar só esta parte com Python 3.9 ou superior, copie a pasta a partir da raiz do repositório com `cp -RL super-writing-video ~/.claude/skills/`. Ajuste o diretório ao seu agente. A opção `-L` inclui os scripts compartilhados na cópia. O Markdown funciona sem Python. Uma instalação só com o texto do núcleo dispensa os scripts, as referências e a página HTML.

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
# A linha a seguir requer a skill hook-writing ao lado da pasta de vídeo
python3 ../hook-writing/scripts/pontuar_gancho.py "O backup estava ligado há 6 meses e voltou vazio."
python3 scripts/validar_embalagem.py --titulo "Multa depois da devolução" --miniatura "Livro entregue" --descricao descricao.md

# Validar manifesto, spec Agent Skills, orçamento (--budget), duplicatas, links e índice
# (--ci anota no formato do GitHub Actions; --check-external-links usa rede, o padrão não)
python3 scripts/validate_graph.py --budget
python3 scripts/validate_graph.py --ci --check-external-links

# CI mínimo: validate_graph + bateria de testes + higiene de prefixo + sincronia de versão entre as partes
python3 scripts/ci_check.py --ci --with-sibling

# Rodar os testes desta skill
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

- **Teleprompter (`assets/narracao.html`)**: página pronta para narrar em tela por blocos sem rolagem, com leitura, edição e configuração separadas e atalhos configuráveis para teclado, *clicker*, pedal e OpenDeck.
