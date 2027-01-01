# Entrega de roteiro: narração e diretor

Consultar quando o vídeo narrado tem cenas/edição planejadas, narrador e editor distintos, teleprompter ou aprovação de roteiro longo. Dispensar em áudio sem cena ou peça curta feita por uma só pessoa (salvo pedido do par). Relacionados: [roteiro.md](roteiro.md) (+~177 tokens est. fora da rota), `spoken-writing`, [youtube.md](youtube.md) (+~661 tokens est. fora da rota) e [narracao.md](narracao.md) (+~613 tokens est. fora da rota).

## Quando entregar o par e fonte única

- **Dois arquivos (padrão com cenas):** o roteiro do diretor é a fonte única da qual se extrai a narração, e ambos usam o mesmo cabeçalho (título, versão, data, duração) e numeração de cenas.
- **Só narração:** áudio/podcast/locução sem cena. **Só diretor:** apresentador em tópicos ou fala provisória. **Arquivo único:** peça curta gravada e editada pela mesma pessoa.

Toda mudança de fala nasce no diretor e atualiza a narração (ajuste de gravação volta ao diretor); mudança só de edição ainda sobe a versão do par junta. Confira integralmente cena a cena e palavra a palavra com `scripts/check_sync.py` (divergência de fala, número, negação, autoria ou vazamento de produção bloqueia).

## Formatos dos dois arquivos

- **Narração:** cabeçalho curto + texto já humanizado (`human-writing`) e falável (`spoken-writing`), uma respiração por linha, linha em branco nas viradas e nº de cena discreto. Sem título de cena, imagem, link, fonte nem instrução de edição; marcação mínima (**negrito** só na virada, `[pausa]` e `[pronúncia: ...]` raros). Tela por blocos -> [narracao.md](narracao.md) (+~613 tokens est. fora da rota).
- **Diretor:** cabeçalho (promessa, público, formato, duração, destino; título/miniatura via [youtube.md](youtube.md) (+~661 tokens est. fora da rota)) e, por cena, **só os campos com material real**: `Cena N / função`, `Fala` (idêntica à narração), `Imagem` (com origem/crédito/link conferido), `Tela`, `Áudio`, `Edição`, `Prova/lacuna` e contrato de promessa/pagamento em roteiro longo ([roteiro.md](roteiro.md) (+~177 tokens est. fora da rota)). Feche com checagem sem som, só áudio, links e sincronia.

Notas de produção: em formato curto, distribua o arco entre tela, legenda e fim sem esconder o essencial nem repetir superfícies. Em série, cada vídeo paga a própria promessa sozinho (continuidade nunca é pedágio). Em vídeo longo sob aprovação, revise abertura e primeiro pagamento cedo e teste um blueprint sonoro provisório antes de filmar (não substitui a prova da `spoken-writing`).
