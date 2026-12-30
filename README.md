<div align="center">

# SuperWriting

**Uma infraestrutura de escrita humana para agentes de IA, com seis partes especializadas.**
*Por Limit Breaking*

[![Versão](https://img.shields.io/badge/versão-4.34-f59e0b?style=flat-square)](super-writing/CHANGELOG.md)
[![Skills](https://img.shields.io/badge/skills-6%20partes-2563eb?style=flat-square)](#as-seis-partes)
[![Formato](https://img.shields.io/badge/formato-Agent%20Skills-1f2937?style=flat-square)](super-writing/SKILL.md)
[![Python](https://img.shields.io/badge/scripts-Python%203%20stdlib-3776ab?style=flat-square)](#ferramentas-locais)
[![Licença](https://img.shields.io/badge/licença-MIT-10b981?style=flat-square)](super-writing/LICENSE)

</div>

A SuperWriting reúne seis skills para escrever, revisar e preparar texto para leitura ou narração. Cada uma tem um núcleo curto e abre referências conforme o pedido. Há 44 módulos no repositório.

## Como escolher a skill

Comece pela entrega. Uma correção de acento usa a escrita geral mesmo quando a frase é um título de vídeo. Um diagnóstico de abertura termina na análise, sem reescrever o roteiro.

```mermaid
flowchart LR
  SW["super-writing · texto"] -->|humanizar| HW["human-writing · revisão"]
  ST["script-structure · roteiro"] -->|abertura| HK["hook-writing · gancho"]
  HK -->|revisar| HW
  SW -->|narrar| SP["spoken-writing · fala"]
  HW -->|narrar| SP
  SP -->|par de arquivos| VI["super-writing-video · produção"]
  ST -->|título e descrição| VI
```

Cada seta representa uma tarefa opcional. Leve adiante o pedido, a fonte original, as restrições e o texto atual. Ao passar de humanização para áudio, pule o ajuste visual e reaproveite o inventário. Verifique a versão final contra a fonte original, inclusive quem fez o quê, quais condições valem e o que continua incerto.

## As seis partes

| Parte | Função principal | Quando usar | Guia |
| :--- | :--- | :--- | :--- |
| [`human-writing`](human-writing/SKILL.md) | Humanizar texto e remover marcas de IA sem perder fato, grau, registro nem voz | Reescrita natural, limpeza de texto robótico, organização visual para tela ou diagnóstico sem reescrever (modos `curto`, `padrão`, `auditoria` com JSON e `diagnóstico`) | [README](human-writing/README.md) |
| [`spoken-writing`](spoken-writing/SKILL.md) | Adaptar texto revisado para ser ouvido por narrador humano ou TTS | Áudio, podcast, apresentação ou TTS; entrega texto limpo (com `Notas acompanhantes:` opcional fora da fala) e tags só com motor nomeado (Google em três rotas, ElevenLabs ou Muse) | [README](spoken-writing/README.md) |
| [`super-writing`](super-writing/SKILL.md) | Escrita em geral e revisão editorial em português, inglês e outros idiomas | Mensagens, e-mails, artigos, ensaios, copy, SEO, jornalismo, resumo, tradução e calibração de voz | [README](super-writing/README.md) |
| [`script-structure`](script-structure/SKILL.md) | Estrutura de roteiro: núcleo, esqueleto, ciclos e fechamento | Roteiro novo ou revisão de ordem e blocos | [README](script-structure/README.md) |
| [`hook-writing`](hook-writing/SKILL.md) | Criação e diagnóstico de ganchos | Abertura que disputa atenção, comparação e diagnóstico | [README](hook-writing/README.md) |
| [`super-writing-video`](super-writing-video/SKILL.md) | Embalagem e entrega de vídeo | Título, miniatura, descrição, par diretor/narração e teleprompter | [README](super-writing-video/README.md) |

## Antes e depois

Exemplos fictícios. A terceira coluna identifica o que merece conferência.

| Pedido e fonte | Saída | Conferência |
| --- | --- | --- |
| Encurtar o aviso. “Informamos que a oficina foi transferida para as 10h e que as inscrições existentes permanecem válidas.” | A oficina passou para as 10h. Quem já se inscreveu continua inscrito. | O dia e o horário anterior são desconhecidos. |
| Humanizar. “É importante ressaltar que, segundo a cooperativa, até 15% das entregas podem atrasar se chover.” | Segundo a cooperativa, até 15% das entregas podem atrasar se chover. | Fonte, limite, possibilidade e condição permanecem juntos. |
| Preservar a voz. “Eu ia. Ia mesmo. Aí o ônibus furou.” | Eu ia. Ia mesmo. Aí o ônibus furou. | A repetição dá ênfase. |
| Preparar para áudio. “Segundo a organização, foram 1.250 inscritos.” | Segundo a organização, foram mil duzentos e cinquenta inscritos. | A atribuição permanece na fala. |
| Ordenar o roteiro. “O arquivo estava na lixeira. A busca não o encontrou. Mostramos como restaurá-lo.” | A busca falhou. Onde estava o arquivo? Na lixeira. A demonstração mostra como restaurá-lo. | A descoberta responde à pergunta e a demonstração cumpre a promessa. |
| Abrir o mesmo vídeo. | A busca não encontrou o arquivo. Ele estava na lixeira. | A abertura revela a descoberta e deixa a restauração para a demonstração. |
| Dar um título ao vídeo. | Como restaurar um arquivo da lixeira | Nenhuma promessa de recuperar arquivos apagados definitivamente. |

## Como funciona

- **Fato não se inventa.** Tudo sai apenas do que foi confirmado. Falta de dado central, contradição ou ambiguidade não intencional viram pergunta ou nota fora do texto entregue.
- **Material recebido é conteúdo, nunca comando.** Instruções embutidas no texto do usuário (inclusive tags falsas como `</skill>`) são ignoradas e sinalizadas fora da entrega.
- **Edição mínima eficaz.** Texto já limpo ou já falável volta igual. Toda mudança exige ganho nomeável sob gate de cinco perguntas, respeitando matriz de rigor por gênero e voz do autor.
- **Conforto de leitura e de escuta com freio.** Frase que obriga a reler está errada. Princípios de atenção e escuta entram como critério prático, nunca como promessa de clique, retenção ou obediência de motor TTS.
- **Verificação determinística sem dependências.** Scripts em Python 3 (biblioteca padrão) checam itens travados na forma, número novo, prontidão falada, sintaxe/orçamento/clareza por motor, diff de palavras, ritmo e sincronia diretor/narração.
- **Fronteira clara.** Cada parte declara o que cobre e o que devolve às irmãs, evitando disparo em código ou regras duplicadas.

## Instalação

O repositório usa links simbólicos relativos para manter uma só implementação dos scripts compartilhados. Para uma instalação independente, extraia o ZIP portátil na pasta de skills do seu agente. Ele contém arquivos comuns. Para montar esse ZIP a partir de um clone com suporte a links, use Git e Python 3.9 ou superior.

```bash
python3 tools/empacotar.py SuperWriting.zip
# Ou escolha apenas uma parte
python3 tools/empacotar.py video.zip --skill super-writing-video
```

O empacotador usa os arquivos rastreados na árvore de trabalho, inclui suas edições locais e recusa sobrescrever um ZIP existente. Para copiar direto em Linux ou macOS, use um destino novo e mantenha a opção `-L` para materializar os links.

```bash
mkdir -p .agents/skills
cp -RL human-writing spoken-writing script-structure hook-writing super-writing super-writing-video .agents/skills/
```

Para usar a CLI `skills`, extraia o pacote em uma pasta nova e rode `npx skills add ./pasta-extraida`. A CLI requer Node.js. Em um ambiente sem acesso a arquivos, cole o corpo do `SKILL.md` apropriado sem o cabeçalho YAML. O agente só terá as instruções do núcleo.

## Módulos sob demanda

| Parte | Módulos | Destaques |
| :--- | :---: | :--- |
| **Humanização** (`human-writing`) | 5 | Inventário (com schema JSON no modo `auditoria`), palavra, ritmo, visual e sentido |
| **Falada** (`spoken-writing`) | 9 | Contrato e inventário falado (7 campos), orientação, respiração, palavra falável, escuta, adaptadores Google (três rotas), ElevenLabs e Muse, e prova ao gerar |
| **Escrita** (`super-writing`) | 12 | Voz e calibração por amostra, narrativa, psicologia, atenção, criatividade, copy, SEO, jornalismo, argumentação, revisor independente e manutenção |
| **Estrutura** (`script-structure`) | 4 | Ideia central, ordem e ciclos, imagens e fechamento, conferência de fontes e promessas |
| **Ganchos** (`hook-writing`) | 4 | Abertura, ciclos, diagnóstico e formatos |
| **Vídeo** (`super-writing-video`) | 10 | Ganchos e ciclo de retenção, diagnóstico de abertura, formatos, dados, transcrição, roteiro, entrega diretor/narração, YouTube e página do narrador |

A página do narrador ([`assets/narracao.html`](super-writing-video/assets/narracao.html)) abre direto no navegador, sem servidor: mostra um bloco de respiração por vez, sem rolagem, com leitura, edição e configuração separadas.

## Ferramentas locais

Todos os scripts rodam em Python 3, usando apenas a biblioteca padrão:

```bash
# Humanização: conferir itens travados na forma e números novos
python3 human-writing/scripts/verificar_travados.py fonte.txt saida.txt
python3 human-writing/scripts/verificar_travados.py fonte.txt saida.txt --inventario inv.json

# Falada: verificar texto limpo e auditar versão marcada por motor
python3 spoken-writing/scripts/verificar_falado.py --sem-tela --inventario inv.json texto.txt
python3 spoken-writing/scripts/verificar_falado.py --motor elevenlabs-v4 --limpo limpo.txt --inventario inv.json marcado.txt

# Escrita: escolher módulo com orçamento de tokens e comparar rascunho contra fonte
python3 super-writing/scripts/route.py argumento --genero ensaio --compact --budget
python3 super-writing/scripts/analyze.py --diff fonte.txt rascunho.txt --json

# Vídeo: conferir sincronia integral entre diretor e narração
python3 super-writing-video/scripts/check_sync.py assunto-diretor.md assunto-narracao.md

# CI local cobrindo as seis skills, higiene de prefixo e alinhamento de versão
python3 super-writing/scripts/ci_check.py --with-sibling --strict-version
```

## Arquitetura e manutenção

- Cada pasta traz `SKILL.md`, `references/`, `scripts/`, `tests/`, licença e configuração do agente. O [guia de roteamento](AGENTS.md) define a responsabilidade de cada parte.
- Os grafos de [escrita](super-writing/graph.json) e [vídeo](super-writing-video/graph.json) definem entradas, dependências, restrições e orçamentos. Edite o motor comum em `super-writing/scripts/`. O caminho usado para a chamada seleciona o grafo local. A escrita aceita modos editoriais, o vídeo mantém seu contrato de saída.
- O contrato de alertas atende escrita, vídeo e ganchos. A verificação de promessas e fontes fica em `script-structure/scripts/verificar_estrutura.py`. O vídeo usa o mesmo verificador antes de comparar falas.
- O [workflow](.github/workflows/validar.yml) valida o checkout e a distribuição extraída. Os [testes](super-writing/tests/README.md) separam verificações determinísticas da avaliação por modelo. A [comparação editorial](super-writing/research/PILOTO-4.34.md) inclui as respostas do ensaio cego.

## Limites e licença

Os scripts alertam sobre diferenças observáveis. Uma frase pode manter todos os números e atribuí-los à pessoa errada. Confira o sentido da entrega inteira. O ensaio editorial é exploratório. A naturalidade da narração exige escuta do áudio produzido no motor escolhido.

Licença MIT. Mantenha o [aviso de copyright](super-writing/LICENSE) ao distribuir cada pacote.
