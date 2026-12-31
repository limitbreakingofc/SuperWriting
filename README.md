![SuperWriting · Seis skills para escrita, roteiro e narração](.github/assets/superwriting.svg)

<div align="center">

[![Versão 4.40](https://img.shields.io/badge/vers%C3%A3o-4.40-17665e?style=flat-square)](super-writing/CHANGELOG.md)
[![Validação](https://github.com/limitbreakingofc/SuperWriting/actions/workflows/validar.yml/badge.svg?branch=main)](https://github.com/limitbreakingofc/SuperWriting/actions/workflows/validar.yml)
[![Agent Skills](https://img.shields.io/badge/formato-Agent%20Skills-17665e?style=flat-square)](https://agentskills.io/)
[![MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-17665e?style=flat-square)](super-writing/LICENSE)

**[Baixar o pacote 4.40](https://github.com/limitbreakingofc/SuperWriting/releases/download/v4.40/SuperWriting-4.40.zip)** · [Instalar](#instalação) · [Escolher uma skill](#qual-skill-usar) · [Ver exemplos](#antes-e-depois) · [Histórico](super-writing/CHANGELOG.md)

</div>

O **SuperWriting** ajuda agentes de IA a escrever e revisar textos, estruturar roteiros e preparar falas para narração. Cada skill trabalha com o material do autor e preserva fatos, ressalvas e voz. Você pode combinar as seis. Seja qual for o caminho, todo texto escrito, postado ou entregue — inclusive recado curto e ajuste pontual — passa sempre pela `human-writing` antes da entrega, mesmo quando parece limpo. Nenhum texto sai sem essa passagem.

> **Experimente**<br>
> “Humanize este aviso sem mudar o grau de certeza da fonte.”<br>
> **Antes** · Vale ressaltar que, segundo a cooperativa, a nova rota viabiliza a entrega em até 2 horas, embora até 15% dos pedidos possam atrasar se chover, destacando nosso compromisso robusto com a pontualidade.<br>
> **Depois** · Segundo a cooperativa, a nova rota permite entregar em até 2 horas, mas até 15% dos pedidos podem atrasar se chover.

## Instalação

1. Baixe o [ZIP portátil da versão 4.40](https://github.com/limitbreakingofc/SuperWriting/releases/download/v4.40/SuperWriting-4.40.zip). Ele inclui os scripts compartilhados como arquivos comuns e funciona em sistemas sem links simbólicos.
2. Extraia as seis pastas diretamente no diretório de skills do seu agente. Para atualizar uma instalação, guarde uma cópia das pastas antigas e substitua apenas as do SuperWriting.
3. Abra uma nova sessão e experimente o pedido acima. No Codex, você também pode começar o pedido com `$human-writing`.

| Onde usar | Diretório de destino |
| --- | --- |
| Codex, todos os projetos do usuário | `~/.agents/skills/` |
| Codex, só no projeto atual | `.agents/skills/` na raiz do projeto |
| Claude Code, todos os projetos do usuário | `~/.claude/skills/` |

Confira a estrutura. No Codex, por exemplo, o arquivo principal da humanização deve ficar em `~/.agents/skills/human-writing/SKILL.md`. A leitura das instruções dispensa Python. Os verificadores usam a biblioteca padrão do Python 3.9 ou superior.

<details>
<summary>Instalar pela CLI ou montar o pacote a partir do código-fonte</summary>

Com Node.js, indique à CLI o diretório que contém as seis pastas extraídas.

```bash
npx skills add ./pasta-extraida
```

Para gerar o ZIP a partir de um clone, execute na raiz do repositório. Escolha um nome de arquivo novo.

```bash
python3 tools/empacotar.py SuperWriting.zip
python3 tools/empacotar.py video.zip --skill super-writing-video
```

O empacotador inclui as edições locais de arquivos rastreados. O botão **Code → Download ZIP** do GitHub entrega o código-fonte e pode preservar links como texto. Prefira o pacote portátil para instalar.

Se o agente só aceita texto, cole o corpo do `SKILL.md` desejado sem o cabeçalho YAML. Ele terá acesso apenas ao núcleo da skill.

</details>

## Qual skill usar

| Quero… | Skill | Exemplo de pedido |
| --- | --- | --- |
| Escrever, revisar ou resumir | [`super-writing`](super-writing/README.md) | “Resuma o comunicado em duas frases. Inclua o prazo e a exceção.” |
| Humanizar ou diagnosticar o texto | [`human-writing`](human-writing/README.md) | “Mostre onde o texto soa artificial, sem reescrever.” |
| Estruturar um roteiro | [`script-structure`](script-structure/README.md) | “Reordene as cenas e confira se o final responde à pergunta inicial.” |
| Criar ou avaliar uma abertura | [`hook-writing`](hook-writing/README.md) | “Escolha uma fala contínua desta entrevista para abrir o vídeo.” |
| Preparar narração humana ou TTS | [`spoken-writing`](spoken-writing/README.md) | “Adapte este aviso para rádio. Preserve as condições e leia os horários por extenso.” |
| Preparar arquivos de vídeo e YouTube | [`super-writing-video`](super-writing-video/README.md) | “Extraia a narração do roteiro do diretor e confira as falas por cena.” |

### Como combinar as etapas

O pedido determina o caminho, e o portão final é sempre o mesmo: `human-writing` antes de entregar. Uma correção de acento em um título usa a escrita geral e depois passa pela humanização de texto. Para um roteiro narrado, organize a história, escolha a abertura, humanize o texto e só então prepare a fala para ser ouvida.

```mermaid
flowchart LR
  SW["super-writing · texto"] -->|humanizar| HW["human-writing · revisão"]
  ST["script-structure · roteiro"] -->|abertura| HK["hook-writing · gancho"]
  HK -->|revisar sempre| HW
  ST -->|revisar sempre| HW
  HW -->|narrar| SP
  SP -->|par de arquivos| VI["super-writing-video · produção"]
  VI -->|texto final sempre| HW
```

As setas de tarefa variam com o pedido, mas a passagem final pela `human-writing` nunca é opcional: nenhum texto é postado ou entregue sem ela, nem recado curto, ajuste pontual ou diagnóstico. Na narração, essa mesma passagem vem antes da `spoken-writing`. Leve adiante o pedido, a fonte original, as restrições e o texto atual. Ao passar de humanização para áudio, pule o ajuste visual e reaproveite o inventário. Verifique a versão final contra a fonte original, inclusive quem fez o quê, quais condições valem e o que continua incerto.

## Antes e depois

Exemplos fictícios. A terceira coluna identifica o que merece conferência.

| Pedido e fonte | Saída | Conferência |
| --- | --- | --- |
| Humanizar o parágrafo. “No final do dia, a atualização viabiliza a redução do atraso no suporte, endereçando um gargalo crítico. Na prática? Simples assim.” | A atualização permite reduzir o atraso no suporte e enfrentar um gargalo crítico. | “Permite” preserva a possibilidade; saíram decalques e falsa naturalidade. |
| Encurtar o aviso. “Informamos que a oficina foi transferida para as 10h e que as inscrições existentes permanecem válidas.” | A oficina passou para as 10h. Quem já se inscreveu continua inscrito. | O dia e o horário anterior são desconhecidos. |
| Preservar a voz. “Eu ia. Ia mesmo. Aí o ônibus furou.” | Eu ia. Ia mesmo. Aí o ônibus furou. | A repetição dá ênfase. |
| Preparar para áudio. “Segundo a organização, foram 1.250 inscritos.” | Segundo a organização, foram mil duzentos e cinquenta inscritos. | A atribuição permanece na fala. |
| Ordenar o roteiro. “A fatura de nuvem dobrou em março. O tráfego ficou estável. A auditoria achou uma consulta sem índice.” | Em março, o tráfego ficou igual, mas a conta de nuvem dobrou. Qual serviço puxou a alta? A auditoria aponta uma única consulta sem índice no relatório diário. | A descoberta responde à pergunta sem atribuir negligência sem prova. |
| Abrir o mesmo vídeo. | Em março, o tráfego ficou igual, mas a conta de nuvem dobrou. A causa estava em uma única consulta no banco. | Assunto e fato concreto já na abertura; detalhes da auditoria ficam para o corpo. |
| Dar um título ao vídeo. | Por que uma consulta dobrou a conta de nuvem | Sem prometer corte de custos garantido em qualquer sistema. |

## Como conferir a entrega

- **Fidelidade.** Confronte a versão final com a fonte original. Uma frase pode preservar todos os números e atribuí-los à pessoa errada.
- **Voz.** Se o texto já funciona, preserve-o. Antes de cortar uma repetição, confira se ela expressa humor, ritmo ou ênfase.
- **Escopo.** Se o pedido for um diagnóstico, indique o problema e pare. Separe observações e dúvidas do texto pronto para copiar.
- **Narração.** Escute o áudio final para conferir a pronúncia, o ritmo e o sentido. O verificador identifica problemas de marcação, mas a resposta de cada motor pode variar.

## O que mudou na 4.40

O tom padrão das seis skills foi fixado como **sério, simples e direto** (barrando didatismo infantil, papo de apresentador, relato emocional forçado e intimidade gratuita) e todos os exemplos banais de roteiro, gancho, fala e voz (lanterna, multa de biblioteca, arquivo na lixeira, "Ele chegou. Ele viu a casa.", "café esfriou") foram substituídos por casos reais e sóbrios (auditoria de custo em nuvem, cláusula contratual, incidente de sistema, margem operacional e orçamento).

## Os 44 módulos de referência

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

Execute os comandos na raiz do projeto. Os nomes de arquivo são exemplos.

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

# Gancho e estrutura
python3 hook-writing/scripts/pontuar_gancho.py "Em março, o tráfego ficou igual, mas a conta de nuvem dobrou." --conciso
python3 script-structure/scripts/verificar_estrutura.py esqueleto.md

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

## Licença

Licença MIT. Mantenha o [aviso de copyright](super-writing/LICENSE) ao distribuir cada pacote.
