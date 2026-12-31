# Entrega de roteiro: narração e diretor

Consultar quando o vídeo narrado tem cenas/edição planejadas, narrador e editor distintos, teleprompter ou aprovação de roteiro longo. Dispensar em áudio sem cena ou peça curta feita por uma só pessoa (salvo pedido do par). Relacionados: [roteiro.md](roteiro.md) (+~151 tokens est. fora da rota), `spoken-writing`, [youtube.md](youtube.md) (+~682 tokens est. fora da rota) e [narracao.md](narracao.md) (+~623 tokens est. fora da rota).

## Quando entregar o par e fonte única

- **Dois arquivos (padrão com cenas):** `assunto-diretor.md` (fonte única) e `assunto-narracao.md` (extraído dele), com mesmo cabeçalho (título, versão, data, duração) e numeração de cenas.
- **Só narração:** áudio/podcast/locução sem cena. **Só diretor:** apresentador em tópicos ou fala provisória. **Arquivo único:** peça curta gravada e editada pela mesma pessoa.

Toda mudança de fala nasce no diretor e atualiza a narração (ajuste de gravação volta ao diretor); mudança só de edição ainda sobe a versão do par junta. Confira integralmente cena a cena e palavra a palavra com `python3 scripts/check_sync.py assunto-diretor.md assunto-narracao.md` (divergência de fala, número, negação, autoria ou vazamento de produção bloqueia).

## Formatos dos dois arquivos

- **Narração:** cabeçalho curto + texto já humanizado (`human-writing`) e falável (`spoken-writing`), uma respiração por linha, linha em branco nas viradas e nº de cena discreto. Sem título de cena, imagem, link, fonte nem instrução de edição; marcação mínima (**negrito** só na virada, `[pausa]` e `[pronúncia: ...]` raros). Tela por blocos -> [narracao.md](narracao.md) (+~623 tokens est. fora da rota).
- **Diretor:** cabeçalho (promessa, público, formato, duração, destino; título/miniatura via [youtube.md](youtube.md) (+~682 tokens est. fora da rota)) e, por cena, **só os campos com material real**: `Cena N / função`, `Fala` (idêntica à narração), `Imagem` (com origem/crédito/link conferido), `Tela`, `Áudio`, `Edição`, `Prova/lacuna` e contrato de promessa/pagamento em roteiro longo ([roteiro.md](roteiro.md) (+~151 tokens est. fora da rota)). Feche com checagem sem som, só áudio, links e sincronia.

Notas de produção: em formato curto, distribua o arco entre tela, legenda e fim sem esconder o essencial nem repetir superfícies. Em série, cada vídeo paga a própria promessa sozinho (continuidade nunca é pedágio). Em vídeo longo sob aprovação, revise abertura e primeiro pagamento cedo e teste um blueprint sonoro provisório antes de filmar (não substitui a prova da `spoken-writing`).

## Exemplo curto da mesma cena nos dois formatos

Material fictício: em março, o volume de acessos ficou estável, mas a fatura de nuvem dobrou (causa ainda não explicada nesta cena).

Diretor

```text
Cena 1
Fala: Em março, o tráfego ficou igual. Mas a conta de nuvem dobrou.
Imagem: gráfico de acessos estável ao lado da fatura de março, com dados internos ocultos.
```

Narração

```text
Cena 1
Em março, o tráfego ficou igual.
[pausa]
Mas a conta de nuvem dobrou.
```
