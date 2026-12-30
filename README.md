<div align="center">

# SuperWriting

**Uma infraestrutura de escrita humana para agentes de IA, com partes especializadas dentro dela.**
*Por Limit Breaking*

[![Versão](https://img.shields.io/badge/versão-4.23-f59e0b?style=flat-square)](super-writing/CHANGELOG.md)
[![Formato](https://img.shields.io/badge/formato-Agent%20Skills-1f2937?style=flat-square)](super-writing/SKILL.md)
[![Licença](https://img.shields.io/badge/licença-MIT-10b981?style=flat-square)](super-writing/LICENSE)

</div>

A SuperWriting faz o agente escrever, reescrever e revisar texto sem cara de IA e sem inventar fato. É uma infraestrutura só, não quatro projetos separados: dentro dela, quatro partes especializadas dividem o trabalho, cada uma com uma responsabilidade e no formato aberto Agent Skills para a ferramenta descobrir e carregar só o que a tarefa pede. O núcleo de cada parte fica sempre; os módulos entram sob demanda.

| Parte da SuperWriting | Responsabilidade |
| :--- | :--- |
| [`human-writing`](human-writing/SKILL.md) | Parte construída do zero, pedacinho por pedacinho, com cinco peças aprovadas nesta ordem: inventário, escolha da palavra, ritmo da frase, organização visual e conferência do sentido. Antes de trocar uma palavra, separa o que está travado, travado na forma e livre; depois, só no livre, troca a palavra com característica de IA, acerta o desenho das frases e da página sem mudar sentido, relação, ordem nem ênfase; por último, relê o texto inteiro contra o inventário. Roteador enxuto no núcleo com três modos de inventário (curto, padrão e auditoria com JSON), gate global de cinco perguntas uma vez só, correção local no sentido sem reabrir etapa, exemplos contrastivos por peça e verificador determinístico opcional de item travado na forma. |
| [`super-writing`](super-writing/SKILL.md) | Texto em geral: mensagens, e-mails, artigos, copy, SEO e documentos, em português, inglês e outros idiomas. Preserva fato e voz de quem escreveu. |
| [`super-writing-video`](super-writing-video/SKILL.md) | Texto para assistir e ouvir: roteiro, gancho, título, miniatura, descrição, transcrição e página do narrador. |
| [`spoken-writing`](spoken-writing/SKILL.md) | Texto já revisado preparado para ser ouvido: contrato de escuta e inventário falado com risco sonoro, orientação para quem ouve uma vez, respiração, palavra falável e escuta final. Saída padrão é texto limpo pronto para ler; tags só entram com motor nomeado, nos adaptadores Google, ElevenLabs e Muse, traduzindo intenção declarada sem mudar palavra. |

> **Antes e depois**
>
> | | Texto típico de IA | Com a SuperWriting |
> | :--- | :--- | :--- |
> | Abertura de vídeo | *"Neste vídeo, mergulhamos na jornada fascinante de Tony Montana: o preço da ambição."* | *"Tony Montana conquistou Miami e perdeu todo mundo. É disso que o vídeo trata."* |
> | Aviso | *"Informamos que a oficina não deixará de ocorrer, porém às 10h, caso já inscrito."* | *"A oficina de sábado mudou das 14h para as 10h, e quem já se inscreveu continua inscrito."* |

## Como ela trabalha

- **Fato não se inventa.** O texto usa só o que foi confirmado. Se falta um dado central, a skill pergunta ou declara a lacuna, sem preencher com chute.
- **Dois modos editoriais.** Precisão trava fato e forma em texto jurídico, técnico e formal. Autoral trava o fato e deixa voz, ritmo e posição mandarem em ensaio e opinião.
- **Conforto de leitura e de fala.** Frase que obriga a reler está errada. A base de neurociência entra com limite declarado: nenhum princípio garante clique, retenção ou conforto de uma pessoa concreta.
- **Conferência antes de entregar.** Scripts locais comparam rascunho e fonte, medem ritmo e legibilidade e validam título, capítulos e descrição. Rodam em Python 3, só com a biblioteca padrão.
- **Fronteira clara.** Cada parte declara o que faz e o que não cobre, para não disparar em código nem na tarefa de outra parte da SuperWriting.

Limite honesto: vantagem sobre o modelo sem skill, disparo real das descrições e uso em cada plataforma ainda não têm medição completa. O que foi medido e o que falta estão no [changelog](super-writing/CHANGELOG.md).

## Instalação

Instale a SuperWriting inteira, com as quatro partes lado a lado. Só `human-writing/` funciona para humanizar um texto inteiro: inventário, palavra, ritmo, visual e conferência do sentido.

```bash
# Pela CLI skills (exige Node.js)
npx skills add limitbreakingofc/SuperWriting

# Manual, exemplo Claude Code
cp -r human-writing ~/.claude/skills/human-writing
cp -r super-writing ~/.claude/skills/super-writing
cp -r super-writing-video ~/.claude/skills/super-writing-video
cp -r spoken-writing ~/.claude/skills/spoken-writing

# No projeto atual
cp -r human-writing .agents/skills/human-writing
cp -r super-writing .agents/skills/super-writing
cp -r super-writing-video .agents/skills/super-writing-video
cp -r spoken-writing .agents/skills/spoken-writing
```

Sem acesso a arquivos, como num GPT personalizado ou Gem, cole o corpo de [`human-writing/SKILL.md`](human-writing/SKILL.md) sem o cabeçalho YAML para humanizar texto, o de [`super-writing/SKILL.md`](super-writing/SKILL.md) para texto em geral, o de [`super-writing-video/SKILL.md`](super-writing-video/SKILL.md) para vídeo e o de [`spoken-writing/SKILL.md`](spoken-writing/SKILL.md) para texto ouvido. Os módulos e scripts ficam de fora nesse caminho.

## Módulos

Os 37 módulos vivem em `references/`, um nível fundo, e só abrem quando a tarefa pede.

**Humanização (5):** inventário do que não pode mudar, escolha da palavra só no livre, ritmo da frase sem regularidade artificial, organização visual sem molde e conferência do sentido relendo o texto inteiro contra a fonte. São as cinco peças aprovadas da `human-writing`, construída do zero pedacinho por pedacinho; o conhecimento antigo ficou fora da skill e só entrou destilado, peça por peça, depois de revisão.

**Escrita (13):** voz e calibração por amostra, texto falado, narrativa, psicologia e atenção, criatividade, copy, SEO, jornalismo, argumentação, revisão independente e manutenção.

**Vídeo (10):** ganchos e ciclo de retenção, diagnóstico de abertura, formatos, dados, transcrição, roteiro e entrega em par diretor/narração, YouTube e página do narrador.

**Falada (9):** contrato e inventário falado, orientação, respiração, palavra falável, escuta, adaptadores Google, ElevenLabs e Muse e prova ao gerar. Recebe o texto revisado pelas outras partes e trabalha em cima dele.

A página do narrador ([`assets/narracao.html`](super-writing-video/assets/narracao.html)) abre direto no navegador, sem servidor. Mostra um bloco de respiração por vez, sem rolagem, com leitura, edição e configuração separadas.

## Ferramentas locais

```bash
# Qual módulo abrir para esta tarefa, e quanto custa em tokens
python3 super-writing/scripts/route.py argumento --genero ensaio --compact --budget

# O rascunho perdeu fato da fonte?
python3 super-writing/scripts/analyze.py --diff fonte.txt rascunho.txt --json

# Diretor e narração dizem a mesma fala?
python3 super-writing-video/scripts/check_sync.py assunto-diretor.md assunto-narracao.md

# Testes da SuperWriting
python3 super-writing/scripts/ci_check.py --with-sibling
```

A lista completa de comandos fica no README de cada parte: [humanização](human-writing/README.md), [escrita](super-writing/README.md), [vídeo](super-writing-video/README.md) e [falada](spoken-writing/README.md).

## Estrutura

```text
SuperWriting/
├── README.md                  # Esta página
├── AGENTS.md                  # Aponta agentes para cada parte da SuperWriting
├── human-writing/             # Humanização: inventário, palavra, ritmo, visual e sentido
│   ├── SKILL.md               # Núcleo
│   ├── references/            # 5 módulos aprovados, um por peça
│   ├── scripts/               # Verificador de travado na forma
│   └── tests/                 # Testes e eval
├── super-writing/             # Parte de escrita em geral
│   ├── SKILL.md               # Núcleo
│   ├── references/            # 13 módulos sob demanda
│   ├── scripts/               # Rota, análise, voz, validação
│   ├── tests/                 # Testes e benchmark
│   ├── research/              # Fontes, auditoria e medições
│   └── CHANGELOG.md           # O que cada versão mudou
├── super-writing-video/       # Parte de vídeo, YouTube e narração
│   ├── SKILL.md               # Núcleo
│   ├── references/            # 10 módulos sob demanda
│   ├── scripts/               # Sincronia, retenção, gancho, embalagem
│   ├── assets/narracao.html   # Página do narrador
│   └── tests/                 # Testes
└── spoken-writing/            # Parte falada: texto revisado para ser ouvido
    ├── SKILL.md               # Núcleo
    ├── references/            # 9 módulos: núcleo falado, adaptadores e prova
    ├── scripts/               # Verificador falado
    └── tests/                 # Testes e eval
```

Licença MIT. Use, copie e adapte mantendo o aviso de copyright.
