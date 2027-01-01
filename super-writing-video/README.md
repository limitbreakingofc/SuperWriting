# SuperWriting — super-writing-video

Prepara títulos, miniaturas e descrições de YouTube, o par sincronizado de diretor e narração e a página do narrador. Todo texto entregue — título, descrição, CTA, diretor e narração — passa sempre pela `human-writing` antes da entrega, mesmo quando parece limpo: nenhum texto sai sem essa passagem. O método está no [núcleo](SKILL.md). Para definir os blocos do roteiro use `script-structure`. Para criar ou diagnosticar a abertura use `hook-writing`.

## Instalação

Extraia o ZIP portátil desta revisão e escolha as seis skills no instalador.

Para usar só esta parte com Python 3.9 ou superior, copie a pasta inteira para o diretório de skills do agente. Em um clone com links simbólicos, use `cp -RL` para incluir os scripts compartilhados na cópia. O Markdown funciona sem Python. Uma instalação só com o texto do núcleo dispensa os scripts, as referências e a página HTML.

## Licença

MIT, no arquivo [`LICENSE`](LICENSE) e no campo `license` do frontmatter do `SKILL.md`. Use, copie e adapte mantendo o aviso de copyright.

## Ferramentas locais

Os scripts usam a biblioteca padrão do Python. Consulte `--help` em cada ferramenta para ver os argumentos.

- [Rotas](scripts/route.py) seleciona os módulos e informa o orçamento de leitura.
- [Sincronia](scripts/check_sync.py) confere a fala e os vínculos narrativos do par diretor e narração.
- [Retenção](scripts/retencao.py) lê os dados exportados pelo YouTube Studio. O painel de avaliação da abertura pertence à `hook-writing`.
- [Embalagem](scripts/validar_embalagem.py) verifica título, texto da miniatura, capítulos e descrição.
- [Validação do grafo](scripts/validate_graph.py) confere o manifesto, o índice, os links e os limites de leitura. No repositório, a integração contínua executa os testes e compara versões.
- O [teleprompter](assets/narracao.html) abre o editor sem texto preenchido. Digite as falas ou importe um roteiro. A leitura exibe um bloco por vez e permite configurar os atalhos.
