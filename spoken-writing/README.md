<div align="center">

# spoken-writing

**Texto humanizado adaptado para ser ouvido: narrador humano, podcast, apresentação ou TTS.**

[![Versão](https://img.shields.io/badge/versão-4.42-f59e0b?style=flat-square)](https://github.com/limitbreakingofc/SuperWriting/blob/main/super-writing/CHANGELOG.md)
[![Infraestrutura](https://img.shields.io/badge/parte%20de-SuperWriting-1f2937?style=flat-square)](https://github.com/limitbreakingofc/SuperWriting)
[![Licença](https://img.shields.io/badge/licença-MIT-10b981?style=flat-square)](LICENSE)

</div>

Parte da [SuperWriting](https://github.com/limitbreakingofc/SuperWriting) que prepara para escuta de primeira passagem somente texto que já passou pela [`human-writing`](../human-writing/SKILL.md). Como todo texto da SuperWriting, o destinado a voz passa pelo portão final da humanização de texto. A ordem é sempre humanização de texto primeiro (etapas 1, 2, 3 e 5, pulando visual, mesmo com texto aparentemente limpo) e humanização de voz depois, reaproveitando o inventário migrando números, horas, moedas e porcentagens para `travado` + `risco_sonoro`.

A saída padrão é **texto limpo** pronto para ler (com `Notas acompanhantes:` opcional fora da fala para links e tabelas descartados). Versão marcada deriva dele, com as mesmas palavras, só quando um motor é nomeado.

## Peças e adaptadores

| Etapa | Módulo | O que faz |
| :---: | :--- | :--- |
| 0–1 | [`references/contrato-inventario.md`](references/contrato-inventario.md) | Contrato de escuta (incluindo `participantes`), travas e `risco_sonoro` (JSON de 7 campos em `auditoria`) |
| 2 | [`references/orientacao.md`](references/orientacao.md) | Quadro antes do detalhe, papel, atribuição, viradas, fronteira de cena, um nome por coisa e fecho |
| 3 | [`references/respiracao.md`](references/respiracao.md) | Uma ideia por fôlego, ritmo variado, pontuação-direção e ênfase como intenção |
| 4 | [`references/palavra-falavel.md`](references/palavra-falavel.md) | Números por extenso, sigla normal, respelling como hipótese e remoção de choque sonoro |
| 5 | [`references/escuta.md`](references/escuta.md) | Primeira passagem inteira, teste do distraído e checagem mecânica |
| 6 | [`adaptador-google.md`](references/adaptador-google.md) · [`adaptador-elevenlabs.md`](references/adaptador-elevenlabs.md) · [`adaptador-muse.md`](references/adaptador-muse.md) | Tradução de intenção para **Google** (três rotas incompatíveis: Cloud TTS clássico, Gemini-TTS Cloud API e Gemini 3.8 API), **ElevenLabs** (`v4`/`v3`/`v2`) ou **Muse** (texto puro) |
| 7 | [`references/prova.md`](references/prova.md) | Só ao gerar: aprovação exata, consentimento de voz clonada, prévia/A-B com calibração de custo e transcrição |

O núcleo [`SKILL.md`](SKILL.md) centraliza objetivo, balizas, quatro modos (`curto`, `padrão`, `auditoria` e `diagnóstico`), gate falado de cinco perguntas e regras comuns de marcação.

## Verificação e linter local

O verificador [`scripts/verificar_falado.py`](scripts/verificar_falado.py) usa a biblioteca padrão do Python 3. Informe o arquivo de texto e, se houver, o inventário com `--inventario`. Para áudio puro, use `--sem-tela`. Para conferir a versão marcada, selecione o modelo com `--motor` e forneça o texto aprovado com `--limpo`.

Motores aceitos: `google-cloud`, `google-cloud-chirp`, `google-gemini-cloud`, `google-gemini-api`, `elevenlabs-v4`, `elevenlabs-v3`, `elevenlabs-v2`, `muse`.

## Instalação

Extraia o ZIP portátil desta revisão e instale as pastas no diretório de skills do seu agente.

Para usar a adaptação de fala, instale também a `human-writing`: a falada não funciona sem a humanização de texto antes.

Licença MIT ([`LICENSE`](LICENSE)).
