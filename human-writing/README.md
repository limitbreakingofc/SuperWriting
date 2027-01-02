# human-writing

Revisão final da [SuperWriting](https://github.com/limitbreakingofc/SuperWriting). A versão **4.43** ajuda o leitor a encontrar a informação que importa e entender a mensagem na primeira leitura.

Todo texto passa por aqui antes da entrega, inclusive um título, um ajuste local ou um roteiro para narração. **Se o texto já funciona, ele volta igual.** Um pedido de diagnóstico recebe apenas a análise dos trechos, sem reescrita. Padrões de estilo não comprovam autoria por IA.

## Como funciona

O [núcleo](SKILL.md) escolhe o modo de revisão conforme o pedido. Cada etapa responde a uma pergunta.

| Etapa | Pergunta |
| --- | --- |
| [Inventário](references/inventario.md) | O que deve continuar literal e o que pode mudar de forma? |
| [Palavra](references/palavra.md) | O jeito de dizer ainda é do autor? |
| [Ritmo](references/ritmo.md) | O leitor acompanha o pensamento sem voltar para reler? |
| [Visual](references/visual.md) | Quem passa o olho encontra o assunto, a ação e os limites? |
| [Sentido](references/sentido.md) | Cada informação ainda tem o mesmo significado e a mesma fonte? |

Em uma narrativa, a revisão preserva o momento de cada descoberta. Para áudio, pule a etapa visual. Após a conferência do sentido, encaminhe texto e inventário a [`spoken-writing`](../spoken-writing/SKILL.md).

## Como usar

Instale a pasta `human-writing` do ZIP portátil no diretório de skills do agente. Para narração, instale também `spoken-writing`. As instruções funcionam sem Python.

Nos modos `curto` e `padrão`, a entrega contém só o texto. Em `auditoria`, o inventário e os conflitos ficam separados do corpo revisado. Se o pedido exigir só o texto, o inventário permanece interno. O modo `diagnóstico` tem prioridade sobre os demais.

## Conferência local

O [verificador](scripts/verificar_travados.py) usa Python 3 e a biblioteca padrão. Informe primeiro o arquivo da fonte e depois o arquivo do texto revisado. A opção `--inventario` aceita o JSON de auditoria. A opção `--json` devolve as divergências em formato estruturado.

O programa compara endereços, e-mails, campos de substituição, código, citações, números e unidades reconhecidas. Para conferir a grafia exata, incluindo espaços e aspas, declare o trecho como `travado na forma` no inventário. Confira atribuições, relações e voz por leitura comparada.

[Licença MIT](LICENSE)
