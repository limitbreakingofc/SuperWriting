# super-writing-video

**SuperWriting 4.43** · [Instruções](SKILL.md) · [Licença MIT](LICENSE)

Prepara título, miniatura, descrição, direção, narração e teleprompter. A primeira tela deve representar o que o vídeo entrega. Quem escuta precisa entender a ação mesmo sem ver a imagem.

## Como usar

Instale as seis pastas do ZIP portátil. Informe o destino do vídeo e envie o material disponível. A [script-structure](../script-structure/SKILL.md) organiza o roteiro e a [hook-writing](../hook-writing/SKILL.md) cuida da abertura. A fala passa por [human-writing](../human-writing/SKILL.md) e depois por [spoken-writing](../spoken-writing/SKILL.md).

O diretor concentra as falas aprovadas. Extraia dele o texto do narrador. Ao alterar uma fala, atualize o par e confira a sincronia.

## Ferramentas

- O [teleprompter](assets/narracao.html) abre vazio no navegador. Digite ou importe o roteiro, ajuste os blocos e confira a leitura na tela de gravação.
- O [validador de publicação](scripts/validar_embalagem.py) confere título, capa, capítulos e descrição. Avisa quando uma condição pode ficar fora da prévia ou uma chamada anuncia uma reação do público. Confira esses alertas no vídeo.
- O [verificador de sincronia](scripts/check_sync.py) compara as falas por cena e procura promessas sem resposta.
- A [análise de retenção](scripts/retencao.py) localiza trechos para investigar. A curva sozinha não explica uma saída.
- As ferramentas de [rotas](scripts/route.py) e [validação](scripts/validate_graph.py) consultam o grafo local.

Os scripts usam Python 3.9 ou superior e a biblioteca padrão. Consulte `--help` para conhecer os argumentos.
