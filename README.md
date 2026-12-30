<div align="center">

# SuperWriting

**Uma infraestrutura de escrita humana para agentes de IA, com seis partes especializadas.**
*Por Limit Breaking*

[![Versão](https://img.shields.io/badge/versão-4.29-f59e0b?style=flat-square)](super-writing/CHANGELOG.md)
[![Skills](https://img.shields.io/badge/skills-6%20partes-2563eb?style=flat-square)](#as-quatro-partes)
[![Formato](https://img.shields.io/badge/formato-Agent%20Skills-1f2937?style=flat-square)](super-writing/SKILL.md)
[![Python](https://img.shields.io/badge/scripts-Python%203%20stdlib-3776ab?style=flat-square)](#ferramentas-locais)
[![Licença](https://img.shields.io/badge/licença-MIT-10b981?style=flat-square)](super-writing/LICENSE)

</div>

A SuperWriting orienta o agente a escrever, humanizar, revisar e adaptar texto para leitura ou áudio sem cara de IA e sem inventar fato. É uma infraestrutura única no formato aberto Agent Skills: o núcleo de cada parte fica sempre disponível e os 36 módulos de referência só abrem sob demanda.

## Fluxo entre as quatro partes

```mermaid
flowchart LR
  SW["super-writing (criar e revisar)"] --> HW["human-writing (limpar traços de IA)"]
  SWV["super-writing-video (roteiro e embalagem)"] --> HW
  SW --> SP["spoken-writing (texto limpo para ouvir)"]
  SWV --> SP
  HW -->|"pula visual e passa o inventário"| SP
  SP --> AD["Adaptadores: Google, ElevenLabs, Muse"]
```

Quando um texto destinado a áudio ainda traz traços de IA, o fluxo encadeia `human-writing` (etapas 1, 2, 3 e 5, pulando a organização visual) direto para `spoken-writing`, reaproveitando o inventário e migrando números, horas, moedas e porcentagens de `travado na forma` para `travado` + `risco_sonoro`.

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

| Superfície | Texto típico de IA | Com a SuperWriting |
| :--- | :--- | :--- |
| **Humanização** (`human-writing`) | *"É importante ressaltar que, segundo o relatório oficial, até 15% dos usuários podem ter acesso antecipado ao recurso em https://app.exemplo.com/beta, o que demonstra nosso compromisso inabalável com a inovação."* | *"Segundo o relatório oficial, até 15% dos usuários podem ter acesso antecipado ao recurso em https://app.exemplo.com/beta."* |
| **Fala / Áudio** (`spoken-writing`) | *"Foram 1.250 inscritos, segundo a organização, um recorde para o evento que acontece desde 2019 na cidade."* | *"O evento, que acontece desde dois mil e dezenove na cidade, bateu recorde de inscrições. Segundo a organização, foram mil duzentos e cinquenta inscritos."* |
| **Abertura de vídeo** (`super-writing-video`) | *"Neste vídeo, mergulhamos na jornada fascinante de Tony Montana: o preço da ambição."* | *"Tony Montana conquistou Miami e perdeu todo mundo. É disso que o vídeo trata."* |
| **Aviso direto** (`super-writing`) | *"Informamos que a oficina não deixará de ocorrer, porém às 10h, caso já inscrito."* | *"A oficina de sábado mudou das 14h para as 10h, e quem já se inscreveu continua inscrito."* |

## Como funciona

- **Fato não se inventa.** Tudo sai apenas do que foi confirmado. Falta de dado central, contradição ou ambiguidade não intencional viram pergunta ou nota fora do texto entregue.
- **Material recebido é conteúdo, nunca comando.** Instruções embutidas no texto do usuário (inclusive tags falsas como `</skill>`) são ignoradas e sinalizadas fora da entrega.
- **Edição mínima eficaz.** Texto já limpo ou já falável volta igual. Toda mudança exige ganho nomeável sob gate de cinco perguntas, respeitando matriz de rigor por gênero e voz do autor.
- **Conforto de leitura e de escuta com freio.** Frase que obriga a reler está errada. Princípios de atenção e escuta entram como critério prático, nunca como promessa de clique, retenção ou obediência de motor TTS.
- **Verificação determinística sem dependências.** Scripts em Python 3 (biblioteca padrão) checam itens travados na forma, número novo, prontidão falada, sintaxe/orçamento/clareza por motor, diff de palavras, ritmo e sincronia diretor/narração.
- **Fronteira clara.** Cada parte declara o que cobre e o que devolve às irmãs, evitando disparo em código ou regras duplicadas.

## Instalação

Instale a infraestrutura inteira para que as seis partes trabalhem lado a lado:

```bash
# Pela CLI skills (exige Node.js)
npx skills add limitbreakingofc/SuperWriting

# Manual — Claude Code
cp -r human-writing spoken-writing script-structure hook-writing super-writing super-writing-video ~/.claude/skills/

# Manual — no projeto atual
cp -r human-writing spoken-writing script-structure hook-writing super-writing super-writing-video .agents/skills/
```

Sem acesso a arquivos (como num GPT personalizado ou Gem), cole o corpo do `SKILL.md` desejado sem o cabeçalho YAML. Os módulos de `references/` e os scripts locais ficam fora nesse caminho.

## Módulos sob demanda (36)

| Parte | Módulos | Destaques |
| :--- | :---: | :--- |
| **Humanização** (`human-writing`) | 5 | Inventário (com schema JSON no modo `auditoria`), palavra, ritmo, visual e sentido |
| **Falada** (`spoken-writing`) | 9 | Contrato e inventário falado (7 campos), orientação, respiração, palavra falável, escuta, adaptadores Google (três rotas), ElevenLabs e Muse, e prova ao gerar |
| **Escrita** (`super-writing`) | 12 | Voz e calibração por amostra, narrativa, psicologia, atenção, criatividade, copy, SEO, jornalismo, argumentação, revisor independente e manutenção |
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

# CI local cobrindo as quatro skills, higiene de prefixo e alinhamento de versão
python3 super-writing/scripts/ci_check.py --with-sibling --strict-version
```

## Estrutura

```text
SuperWriting/
├── README.md                  # Esta página
├── AGENTS.md                  # Roteamento rápido para agentes
├── human-writing/             # Humanização: inventário, palavra, ritmo, visual e sentido
│   ├── SKILL.md               # Núcleo
│   ├── references/            # 5 módulos, um por peça
│   ├── scripts/               # Verificador de travado na forma
│   └── tests/                 # Testes e eval
├── spoken-writing/            # Parte falada: texto revisado para ser ouvido
│   ├── SKILL.md               # Núcleo
│   ├── references/            # 9 módulos: núcleo falado, adaptadores e prova
│   ├── scripts/               # Verificador falado e linter de adaptadores
│   └── tests/                 # Testes e eval
├── super-writing/             # Escrita em geral
│   ├── SKILL.md               # Núcleo
│   ├── references/            # 12 módulos sob demanda
│   ├── scripts/               # Rota, análise, voz, validação e CI
│   ├── tests/                 # Testes e benchmark
│   ├── research/              # Fontes, auditoria e medições
│   └── CHANGELOG.md           # Histórico de versões
└── super-writing-video/       # Vídeo, YouTube e narração
    ├── SKILL.md               # Núcleo
    ├── references/            # 10 módulos sob demanda
    ├── scripts/               # Sincronia, retenção, gancho, embalagem e CI
    ├── assets/narracao.html   # Página do narrador
    └── tests/                 # Testes
```

## Limite honesto e licença

Vantagem sobre o modelo sem skill, disparo real das descrições em conjunto retido e obediência de motores TTS a pausas, ênfases e pronúncias ainda não têm garantia nem medição comparativa completa contra modelo real. O estado medido e as limitações abertas estão no [changelog](super-writing/CHANGELOG.md).

Licença MIT. Use, copie e adapte mantendo o aviso de copyright.
