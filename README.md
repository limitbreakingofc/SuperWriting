![SuperWriting · Seis skills para escrita, roteiro e narração](.github/assets/superwriting.svg)

<div align="center">

[![Versão 4.42 em revisão](https://img.shields.io/badge/vers%C3%A3o-4.42%20em%20revis%C3%A3o-17665e?style=flat-square)](super-writing/CHANGELOG.md)
[![Validação](https://github.com/limitbreakingofc/SuperWriting/actions/workflows/validar.yml/badge.svg?branch=main)](https://github.com/limitbreakingofc/SuperWriting/actions/workflows/validar.yml)
[![Agent Skills](https://img.shields.io/badge/formato-Agent%20Skills-17665e?style=flat-square)](https://agentskills.io/)
[![MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-17665e?style=flat-square)](super-writing/LICENSE)

[Instalar](#instalação) · [Escolher uma skill](#qual-skill-usar) · [Histórico](super-writing/CHANGELOG.md)

</div>

O **SuperWriting** ajuda agentes de IA a escrever e revisar textos, estruturar roteiros e preparar falas para narração. Cada skill trabalha com o material do autor e preserva fatos, ressalvas e voz. Você pode combinar as seis. Seja qual for o caminho, todo texto escrito, postado ou entregue — inclusive recado curto e ajuste pontual — passa sempre pela `human-writing` antes da entrega, mesmo quando parece limpo. Nenhum texto sai sem essa passagem.

## Instalação

1. Use o ZIP portátil da revisão **4.42**. Para gerá-lo, execute [`tools/empacotar.py`](tools/empacotar.py) com Python na raiz do clone e passe o caminho de um arquivo ZIP novo. O pacote inclui os scripts compartilhados como arquivos comuns.
2. Extraia as seis pastas diretamente no diretório de skills do seu agente. Para atualizar uma instalação, guarde uma cópia das pastas antigas e substitua apenas as do SuperWriting.
3. Abra uma nova sessão para carregar as skills instaladas.

| Onde usar | Diretório de destino |
| --- | --- |
| Codex, todos os projetos do usuário | `~/.agents/skills/` |
| Codex, só no projeto atual | `.agents/skills/` na raiz do projeto |
| Claude Code, todos os projetos do usuário | `~/.claude/skills/` |

Cada pasta de skill deve conter seu próprio `SKILL.md`. A leitura das instruções dispensa Python. Os verificadores usam a biblioteca padrão do Python 3.9 ou superior.

<details>
<summary>Instalar pela CLI e escolher as skills do pacote</summary>

Com Node.js, use a CLI `skills add` e indique a pasta extraída. No empacotador, a opção `--skill` limita o pacote às skills escolhidas. Para testar o pacote completo, use `--validar`. Os testes rodam em uma pasta temporária.

O empacotador inclui as edições locais de arquivos rastreados. O botão **Code → Download ZIP** do GitHub entrega o código-fonte e pode preservar links como texto. Prefira o pacote portátil para instalar.

Se o agente só aceita texto, cole o corpo do `SKILL.md` desejado sem o cabeçalho YAML. Ele terá acesso apenas ao núcleo da skill.

</details>

## Qual skill usar

| Tarefa | Skill |
| --- | --- |
| Escrita, revisão e resumo | [`super-writing`](super-writing/README.md) |
| Humanização, diagnóstico de estilo e organização visual | [`human-writing`](human-writing/README.md) |
| Estrutura e sequência de roteiro | [`script-structure`](script-structure/README.md) |
| Criação e avaliação de aberturas | [`hook-writing`](hook-writing/README.md) |
| Adaptação para narração humana ou TTS | [`spoken-writing`](spoken-writing/README.md) |
| YouTube, arquivos de direção e narração, teleprompter | [`super-writing-video`](super-writing-video/README.md) |

### Como combinar as etapas

Escolha as etapas conforme o pedido. A revisão final pela `human-writing` é obrigatória em todas as entregas. Para áudio, faça essa revisão antes da adaptação pela `spoken-writing`.

```mermaid
flowchart LR
  SW["super-writing · texto"] -->|humanizar| HW["human-writing · revisão"]
  ST["script-structure · roteiro"] -->|abertura| HK["hook-writing · gancho"]
  HK -->|revisar sempre| HW
  ST -->|revisar sempre| HW
  HW -->|narrar| SP["spoken-writing · fala"]
  SP -->|par de arquivos| VI["super-writing-video · produção"]
  VI -->|texto final sempre| HW
```

Passe adiante o pedido, a fonte original, as restrições e o texto atual. Na preparação para áudio, pule a organização visual e reaproveite o inventário.

## Como conferir a entrega

- **Fidelidade.** Confronte a versão final com a fonte original. Confira a atribuição de cada dado e o alcance de cada condição.
- **Voz.** Se o texto já funciona, preserve-o. Antes de cortar uma repetição, confira se ela expressa humor, ritmo ou ênfase.
- **Escopo.** Se o pedido for um diagnóstico, indique o problema e pare. Separe observações e dúvidas do texto pronto para copiar.
- **Narração.** Escute o áudio final para conferir a pronúncia, o ritmo e o sentido. O verificador identifica problemas de marcação, mas a resposta de cada motor pode variar.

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

Os scripts das seis skills usam a biblioteca padrão do Python. Consulte a opção `--help` de cada ferramenta para ver os argumentos.

| Ferramenta | Verificação |
| --- | --- |
| [Preservação de conteúdo](human-writing/scripts/verificar_travados.py) | Itens literais e números alterados |
| [Fala](spoken-writing/scripts/verificar_falado.py) | Clareza, marcação e compatibilidade com o motor |
| [Roteamento](super-writing/scripts/route.py) | Dependências e custo estimado de leitura |
| [Análise](super-writing/scripts/analyze.py) | Diferenças entre a fonte e a versão revista |
| [Abertura](hook-writing/scripts/pontuar_gancho.py) | Critérios de avaliação do gancho |
| [Estrutura](script-structure/scripts/verificar_estrutura.py) | Promessas, respostas e fontes |
| [Sincronia](super-writing-video/scripts/check_sync.py) | Correspondência das falas por cena |

## Arquitetura e manutenção

- Cada pasta instalada traz `SKILL.md`, referências, scripts, licença e configuração do agente. Testes, relatórios de pesquisa e histórico ficam no repositório, fora do pacote de uso. O [guia de roteamento](AGENTS.md) define a responsabilidade de cada parte.
- Os grafos de [escrita](super-writing/graph.json) e [vídeo](super-writing-video/graph.json) definem entradas, dependências, restrições e orçamentos. Edite o motor comum em `super-writing/scripts/`. O caminho usado para a chamada seleciona o grafo local. A escrita aceita modos editoriais, o vídeo mantém seu contrato de saída.
- O contrato de alertas atende escrita, vídeo e ganchos. A verificação de promessas e fontes fica em `script-structure/scripts/verificar_estrutura.py`. O vídeo usa o mesmo verificador antes de comparar falas.
- O [workflow](.github/workflows/validar.yml) valida o checkout e a distribuição extraída. Os [testes](super-writing/tests/README.md) separam verificações determinísticas da avaliação por modelo.

## Licença

Licença MIT. Mantenha o [aviso de copyright](super-writing/LICENSE) ao distribuir cada pacote.
