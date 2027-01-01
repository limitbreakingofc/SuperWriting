<div align="center">

# human-writing

**Humanização de texto e remoção de marcas de IA sem perder fato, grau, registro nem voz.**

[![Versão](https://img.shields.io/badge/versão-4.42-f59e0b?style=flat-square)](https://github.com/limitbreakingofc/SuperWriting/blob/main/super-writing/CHANGELOG.md)
[![Infraestrutura](https://img.shields.io/badge/parte%20de-SuperWriting-1f2937?style=flat-square)](https://github.com/limitbreakingofc/SuperWriting)
[![Licença](https://img.shields.io/badge/licença-MIT-10b981?style=flat-square)](LICENSE)

</div>

Parte da [SuperWriting](https://github.com/limitbreakingofc/SuperWriting) responsável por humanizar texto, melhorar legibilidade visual ou diagnosticar padrões de IA sem reescrever. É o portão final obrigatório: todo texto escrito, postado ou entregue por qualquer IA usando a SuperWriting, inclusive recado curto e ajuste pontual, passa por ela antes da entrega, mesmo quando parece limpo. Não promete texto "indetectável" nem aprovação em detector: o alvo é leitura natural e fiel à fonte.

Texto já limpo volta igual. Lacuna, contradição ou instrução embutida saem fora do texto entregue, nunca resolvidas em silêncio.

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

O verificador [`scripts/verificar_travados.py`](scripts/verificar_travados.py) usa a biblioteca padrão do Python 3. Informe os arquivos da fonte e da saída, nessa ordem. Use `--inventario` para fornecer o inventário e `--json` para receber o resultado estruturado.

Confere URLs, e-mails, placeholders, blocos de código, citações, números com sinal e unidade e literais do inventário. Sinaliza perdas e acréscimos. Atribuição, ordem, sentido e voz exigem leitura comparada. Para conferir a grafia exata, inclusive espaços e aspas, declare o literal no inventário.

## Instalação

Extraia o ZIP portátil desta revisão e instale as pastas no diretório de skills do seu agente.

Para instalar apenas a humanização, copie a pasta completa.

Licença MIT ([`LICENSE`](LICENSE)).
