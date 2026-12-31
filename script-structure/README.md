<div align="center">

# script-structure

**Parte da SuperWriting.**

[![Versão](https://img.shields.io/badge/versão-4.40-f59e0b?style=flat-square)](https://github.com/limitbreakingofc/SuperWriting/blob/main/super-writing/CHANGELOG.md)
[![Licença](https://img.shields.io/badge/licença-MIT-10b981?style=flat-square)](LICENSE)

</div>

Todo texto entregue a partir desta parte passa sempre pela [`human-writing`](../human-writing/SKILL.md) antes da entrega, mesmo quando parece limpo: nenhum texto sai sem essa passagem. Consulte o [núcleo](SKILL.md) para decidir quando usar a skill. Para instalar a versão completa, extraia o [ZIP portátil](https://github.com/limitbreakingofc/SuperWriting/releases/download/v4.40/SuperWriting-4.40.zip) e indique o diretório ao instalador.

```bash
# Use a pasta onde extraiu o ZIP portátil
npx skills add ./pasta-extraida
```

## Conferir um esqueleto

Copie o bloco de texto do [exemplo de roteiro](references/conferencia.md) para `esqueleto.md` nesta pasta.

```bash
python3 scripts/verificar_estrutura.py esqueleto.md
python3 -m unittest discover -s tests
```

O programa indica a linha de um vínculo quebrado ou de uma fonte ausente. Confira também se a resposta de cada bloco realmente cumpre a promessa. Use os [casos de avaliação](tests/eval_cases.json) para testar essa leitura.
