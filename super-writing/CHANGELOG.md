# Changelog

## 2.2
- Voz padrão no núcleo: pessoa inteligente sem familiaridade presumida,
  tom próximo, atento e direto ao criar do zero; voz autoral e pedido
  pontual preservados; decisão por busca (informação, explicação,
  história, análise); sem intimidade fabricada.
- Cotas de formato e conectivo obrigatório removidos: "depois" temporal
  real fica, "por isso" só com causa, repetição esclarecedora preservada.
- voice.md resolve claro e neutro versus voz própria; journalism, spoken,
  storytelling e humanization ganham exemplos e decisões em português.
- Casos de compreensão ED-13 a ED-18 com material novo; referências de
  desenvolvimento registradas em research/SOURCES.md com limitação.

## 2.1.1
- Analisador: total, média e maior frase das mesmas unidades; e-mail, URL com
  parâmetros, valor e versão protegidos sem perder a pontuação do texto.
  Título sem ponto separado por linha em branco conta como unidade de leitura.
- Interface: velocidade zero/negativa rejeitada sem traceback; UTF-8 inválido
  com erro limpo e arquivo intacto; durações seguem com duas casas.
- Casos [auto] viraram verificação executável (tests/casos.py), com materiais
  concretos em CASOS.md e mapa de numeração do kit anterior.
- Fontes: DOI de Dyson e Haselgrove e de Rello corrigidos; Oppenheimer
  restrito ao julgamento do autor. Checklist proporcional ao modo, link
  inaplicável/inacessível explicitado. README de instalação na pasta.

## 2.1
- Modos rápido, padrão e avançado pelo risco e pela complexidade (ED-01, ED-02, ED-11).
- Cota de três a cinco técnicas de atenção removida do núcleo e de psychology.md: menor intervenção adequada, inclusive nenhuma.
- Analisador corrigido (SEG-04): ponto de abreviação, número, sigla e URL não quebra frase; --json, --wpm-leitura, --wpm-narracao; erro de arquivo sem traceback; repetidas filtradas antes do corte.
- Testes executáveis em tests/test_analyze.py e casos editoriais fixos em tests/CASOS.md.
- references/maintenance.md: aperfeiçoamento contínuo com registro, sem inflar o núcleo.
- voice.md com modelo de perfil editável; youtube.md e attention.md com transcrição, gancho fiel e retenção como hipótese (ED-05).
- research/SOURCES.md com tabela de alegações e pendências declaradas.

## 2.0
- Fonte oficial única em super-writing/SKILL.md; duplicata da raiz removida do repositório.
- Núcleo enxuto; psicologia detalhada movida para references/psychology.md.
- Novos módulos sob demanda: humanization, voice, psychology, attention, argumentation, creativity, seo, youtube. Copywriting e storytelling aprofundados.
- Julgamento editorial explícito: texto já excelente fica como está.
- Script local scripts/analyze.py, testes em tests/, fontes em research/SOURCES.md.
- Exemplos universais, sem canal específico.
