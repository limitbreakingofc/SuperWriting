# spoken-writing

Prepara textos para narrações, conversas, apresentações e síntese de voz. A meta é entender na primeira escuta quem fez o quê, em quais condições e com que consequência.

## Onde entra na SuperWriting

Instale esta pasta e a [human-writing](../human-writing/SKILL.md) a partir do ZIP portátil da revisão 4.43. A humanização do texto vem sempre antes da adaptação para o ouvido. O [núcleo](SKILL.md) mantém as responsabilidades separadas.

Quem pediu uma fala recebe **texto limpo, pronto para ler**. O diagnóstico indica dificuldades sem reescrever. A auditoria permite conferir fatos e pronúncias. Instruções de voz, inventário e notas ficam separados da locução.

## O que a revisão verifica

| Módulo | Pergunta |
|---|---|
| [Inventário](references/contrato-inventario.md) | Quais dados, palavras e relações precisam ficar intactos? |
| [Orientação](references/orientacao.md) | Dá para acompanhar as mudanças de cena, assunto e falante sem imagem? |
| [Respiração](references/respiracao.md) | A pausa deixa claro onde termina cada ideia? |
| [Pronúncia](references/palavra-falavel.md) | Quem ouve reconhece o nome, o valor e a unidade? |
| [Escuta](references/escuta.md) | O que uma pessoa consegue explicar depois de ouvir uma vez? |
| [Prova de áudio](references/prova.md) | A voz escolhida reproduziu a fala com fidelidade e naturalidade? |

## Ferramentas

O [verificador](scripts/verificar_falado.py) usa a biblioteca padrão do Python 3. Informe o arquivo de fala limpa e use `--sem-tela` para áudio puro. A opção `--inventario` recebe a lista JSON de sete campos. Para conferir uma versão marcada, passe essa versão como arquivo principal, indique `--motor` e forneça o texto de referência com `--limpo`.

| Adaptador | Valores de `--motor` |
|---|---|
| [Google](references/adaptador-google.md) | `google-cloud`, `google-cloud-chirp`, `google-gemini-cloud`, `google-gemini-api` |
| [ElevenLabs](references/adaptador-elevenlabs.md) | `elevenlabs-v4`, `elevenlabs-v3`, `elevenlabs-v2` |
| [Muse](references/adaptador-muse.md) | `muse` |

O verificador bloqueia o cabeçalho de notas no arquivo de fala e avisa quando uma marca de pausa pode separar a negação do verbo. Para confirmar pronúncia, compreensão e duração, é preciso ouvir o áudio final.

[Licença MIT](LICENSE)
