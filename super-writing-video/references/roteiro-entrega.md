# Arquivos de direção e narração

Use o par quando narrador e editor precisarem de versões próprias ou quando o pedido o exigir. Em áudio sem imagem, entregue só a narração. Se o apresentador usa tópicos, o diretor pode bastar. Para uma produção curta individual, um arquivo pode reunir o necessário.

## Prepare o diretor primeiro

A versão do diretor é a fonte única das falas. Identifique título, versão, data, duração e destino. Preserve a ordem do [roteiro.md](roteiro.md) (+~286 tokens est. fora da rota). Para título e capa, consulte [youtube.md](youtube.md) (+~614 tokens est. fora da rota).

Abra cada cena com número e função. Use apenas campos com material real.

- `Fala` contém as palavras exatas que o público ouvirá.
- `Imagem` identifica a evidência visual, a origem e o crédito.
- `Tela` indica o texto necessário para acompanhar ou conferir um dado.
- `Áudio` e `Edição` orientam som, silêncio, duração e cortes.
- `Prova/lacuna` registra o que sustenta a cena e o que falta confirmar.

Identifique promessas, respostas e fontes conforme o roteiro. Mantenha os comentários de produção fora da fala.

## Extraia e confira

Depois de `human-writing` e `spoken-writing`, copie as falas na ordem, com o mesmo cabeçalho e a mesma numeração de cenas. Dê uma linha a cada fôlego e deixe espaço nas viradas. Use ênfase ou marcação de pausa e pronúncia só onde a leitura exigir. Retire rubricas, links, fontes e instruções de edição da versão do narrador. Para a tela, veja [narracao.md](narracao.md) (+~459 tokens est. fora da rota).

Execute `scripts/check_sync.py` no par inteiro. Se faltar uma cena ou houver diferença de palavra, valor, negação ou autoria, corrija no diretor e extraia de novo. Confira também sem som e sem imagem quando houver mídia. Toda alteração de fala na gravação volta ao diretor. Atualize a versão dos dois arquivos até em mudança apenas de montagem.
