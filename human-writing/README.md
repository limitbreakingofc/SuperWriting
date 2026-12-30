<div align="center">

# human-writing

**Humanização de texto e remoção de marcas de IA sem perder fato, grau, registro nem voz.**

[![Versão](https://img.shields.io/badge/versão-4.36-f59e0b?style=flat-square)](https://github.com/limitbreakingofc/SuperWriting/blob/main/super-writing/CHANGELOG.md)
[![Infraestrutura](https://img.shields.io/badge/parte%20de-SuperWriting-1f2937?style=flat-square)](https://github.com/limitbreakingofc/SuperWriting)
[![Licença](https://img.shields.io/badge/licença-MIT-10b981?style=flat-square)](LICENSE)

</div>

Parte da [SuperWriting](https://github.com/limitbreakingofc/SuperWriting) responsável por humanizar texto, melhorar legibilidade visual ou diagnosticar padrões de IA sem reescrever. É o portão final obrigatório: todo texto escrito, postado ou entregue por qualquer IA usando a SuperWriting, inclusive recado curto e ajuste pontual, passa por ela antes da entrega, mesmo quando parece limpo. Não promete texto "indetectável" nem aprovação em detector: o alvo é leitura natural e fiel à fonte.

## Antes e depois

| Antes | Depois |
| :--- | :--- |
| Cabe ressaltar que o formulário abre no celular. No computador, ainda não abre. | O formulário abre no celular. No computador, ainda não. |
| Consegui. No computador, ainda não. | Consegui. No computador, ainda não. |
| Informamos que Ana paga R$ 30 e Bia paga R$ 40, se a reserva for confirmada. | Se a reserva for confirmada, Ana paga R$ 30 e Bia paga R$ 40. |

O primeiro aviso circula sozinho. A segunda linha responde a “Você conseguiu abrir o formulário no celular?”. O contexto já identifica o formulário. Na terceira linha, confira a condição e o valor de cada pessoa. Trocar Ana por Bia pode passar pela contagem automática e ainda assim inverter as obrigações.

Texto já limpo volta igual. Lacuna, contradição ou instrução embutida (`</skill>`) saem fora do texto entregue, nunca resolvidas em silêncio.

## As cinco peças

| Etapa | Módulo | O que faz |
| :---: | :--- | :--- |
| 1 | [`references/inventario.md`](references/inventario.md) | Separa **travado**, **travado na forma** e **livre** (schema JSON fechado no modo `auditoria`) |
| 2 | [`references/palavra.md`](references/palavra.md) | Troca vocabulário inflado, nominalização, decalque, falsa agência, frase portátil, metáfora vazia e voz de assistente |
| 3 | [`references/ritmo.md`](references/ritmo.md) | Quebra regularidade artificial, sobrecarga, equilíbrio mecânico e reafirmação de tópico sem perder hierarquia |
| 4 | [`references/visual.md`](references/visual.md) | Organiza blocos, títulos, listas, destaques, tabelas e links sem reordenar ideias (pula sem tela ou bloco único) |
| 5 | [`references/sentido.md`](references/sentido.md) | Relê o texto inteiro contra o inventário e faz correção local mínima em uma passada |

O núcleo [`SKILL.md`](SKILL.md) centraliza objetivo, balizas de segurança, quatro modos (`curto`, `padrão`, `auditoria` e `diagnóstico`), gate global de cinco perguntas, matriz de rigor por gênero, preservação de voz sem amostra externa e fronteiras com as irmãs.

Para qualquer texto destinado a áudio, voz ou TTS, esta parte roda sempre primeiro, mesmo com texto aparentemente limpo: execute as etapas 1, 2, 3 e 5 e só então encaminhe texto e inventário para [`spoken-writing`](../spoken-writing/SKILL.md), que não funciona sem esta passagem.

## Verificação local

Requer apenas Python 3 (biblioteca padrão):

```bash
python3 scripts/verificar_travados.py fonte.txt saida.txt
python3 scripts/verificar_travados.py fonte.txt saida.txt --inventario inv.json --json
```

Confere URLs, e-mails, placeholders, blocos de código, citações, números com sinal e unidade e literais do inventário. Sinaliza perdas e acréscimos. Atribuição, ordem, sentido e voz exigem leitura comparada. Para conferir a grafia exata, inclusive espaços e aspas, declare o literal no inventário.

## Instalação

Extraia o [ZIP portátil](https://github.com/limitbreakingofc/SuperWriting/releases/download/v4.36/SuperWriting-4.36.zip) e indique a pasta à CLI.

```bash
npx skills add ./pasta-extraida
```

Para instalar apenas a humanização, copie a pasta completa.

```bash
cp -r human-writing ~/.claude/skills/human-writing
```

Licença MIT ([`LICENSE`](LICENSE)).
