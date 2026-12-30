<div align="center">

# hook-writing

**Parte da SuperWriting.**

[![Versão](https://img.shields.io/badge/versão-4.36-f59e0b?style=flat-square)](https://github.com/limitbreakingofc/SuperWriting/blob/main/super-writing/CHANGELOG.md)
[![Licença](https://img.shields.io/badge/licença-MIT-10b981?style=flat-square)](LICENSE)

</div>

Todo texto entregue a partir desta parte passa sempre pela [`human-writing`](../human-writing/SKILL.md) antes da entrega, mesmo quando parece limpo: nenhum texto sai sem essa passagem. Consulte o [núcleo](SKILL.md) para decidir quando usar a skill. Para instalar a versão completa, extraia o [ZIP portátil](https://github.com/limitbreakingofc/SuperWriting/releases/download/v4.36/SuperWriting-4.36.zip) e indique o diretório ao instalador.

```bash
# Use a pasta onde extraiu o ZIP portátil
npx skills add ./pasta-extraida
```

## Avaliar uma abertura

A partir desta pasta, rode o painel de triagem em português. Confira as sugestões contra a fonte antes de mexer na frase.

```bash
python3 scripts/pontuar_gancho.py "Na segunda, ela devolveu o livro. Na sexta, o sistema ainda cobrava multa." --conciso
python3 -m unittest discover -s tests
```

Para calibrar o painel com resultados do canal, use uma métrica por arquivo e compare janelas iguais com `--calibrar registro.json --janela 7` ou `--janela 28`. A nota mede sinais do texto e pode errar. O arquivo [de casos](tests/eval_cases.json) também inclui perguntas de avaliação editorial.
