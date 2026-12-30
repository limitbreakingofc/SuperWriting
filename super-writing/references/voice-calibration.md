# Calibração ativa, perfil persistente e preservação por gênero

Consultar quando montar um perfil autoral do zero (entrevista rápida), gerenciar um cartão persistente reutilizável via CLI ou adaptar a mesma voz entre gêneros diferentes. Dispensar quando uma amostra simples já bastar.

## Entrevista rápida de calibração (opcional)

Use a entrevista quando o autor pedir calibração e faltar material. Consulte primeiro as amostras autorizadas. Escolha apenas as perguntas que podem mudar a escrita e agrupe as essenciais. Um ajuste pontual dispensa entrevista.

1. **Reação concreta**: apresente 2 ou 3 afirmações ou aberturas comuns da área do autor e pergunte o que soa falso, o que irrita e como ele diria de verdade.
2. **Decisões de posição**: qual confusão frequente do público ele mais corrige e que tipo de conselho genérico ele evita dar.
3. **Teste de substituição**: mostre duas versões curtas do mesmo fato (ex.: uma mais seca e outra mais conversada) e peça para escolher e dizer o que mudaria.

## Modelo de perfil editável e cartão persistente (CLI)

Separe traços confirmados de hipóteses. O perfil é opcional e seu uso exige o consentimento descrito na seção final.

`perspectiva | público | registro | vocabulário | humor | ritmo | aberturas e fechamentos | exemplos curtos | regras fixas (confirmadas) | tendências (2+ amostras reais) | observações (hipóteses) | escolhas a evitar`

- Várias amostras humanas independentes podem sustentar uma tendência. Só a confirmação explícita do autor cria uma regra fixa. Se ele usa abreviações no chat e escreve por extenso em propostas, registre o traço por canal.
- Com Python disponível, use `scripts/voice_profile.py` (`criar`, `atualizar`, `promover`, `prompt`, `comparar`) para gerar e versionar o perfil JSON com baseline descritivo de `scripts/analyze.py` e exportar um cartão compacto (~150 a 250 tokens) reutilizável entre sessões sem reenviar amostras longas.
- Para diagnóstico pontual sem arquivo de perfil, `scripts/analyze.py --against RASCUNHO AMOSTRAS...` compara ritmo, diversidade (`mattr_50`) e ancoragem contra amostras humanas do autor (sinal descritivo, nunca meta rígida).
- Ao testar a mesma voz em recado, descrição e proposta, confira que o registro varia sem deixar fatos da amostra migrarem para o assunto novo.

## Preservação por gênero (evitar achatamento)

| Gênero | O que preservar sempre | O que costuma estragar se mexer demais |
| :--- | :--- | :--- |
| E-mail / chat | Direto ao ponto, tom relacional e abreviações naturais | Formalizar demais ou impor estrutura de artigo |
| Relatório executivo | Conclusão primeiro, números exatos e recomendações | Diluir a síntese com narrativa longa |
| Documentação técnica / API | Precisão de parâmetros, termos exatos e ordem previsível | Trocar termo técnico por sinônimo "mais leve" |
| Revisão de código / PR | Foco no defeito, escopo objetivo e código intacto | Suavizar a ponto de esconder o erro real |
| Texto didático | Progressão do familiar ao técnico e exemplos concretos | Cortar etapas intermediárias achando redundante |
| Acadêmico / científico | Metodologia, limites, citações e cautela epistêmica | Transformar hipótese cautelosa em afirmação absoluta |
| Post / campanha | Ângulo claro, promessa fiel e ritmo de tela | Empilhar chavão motivacional ou *broetry* mecânica |
| Proposta comercial | Problema do cliente, escopo, preço e condição real | Inflar adjetivos no lugar de prova concreta |
| Ficção / literário | Subtexto, detalhe sensorial, pausa e ritmo da cena | Explicar emoções ou cortar atmosfera por concisão |
| Microcopy de UI / docstring | Consistência terminológica, brevidade e ação clara | Variar rótulos ou inventar humor em erro crítico |

## Consentimento, destino e completude do perfil

Perfil de voz é dado pessoal do autor e só existe com autorização explícita, com destino dito em voz alta: onde fica, quem lê, como altera e como apaga. O CLI (`scripts/voice_profile.py`) aplica o protocolo: escrever dentro de repositório git exige `--confirmar-destino`, porque o arquivo pode ser commitado e compartilhado sem perceber; sobrescrever perfil existente exige `--sobrescrever` e gera backup `.bak` antes; atualizar e promover também geram backup. Nunca sobrescreva em silêncio nem guarde perfil real dentro do pacote da skill.

- **Ausência contada**: o perfil registra em `completude` quantas fontes (amostras) o sustentam, quais campos estão vazios e a confiança derivada do nº de fontes (alta 3+, média 2, baixa 1 ou nenhuma). Campo vazio é ausência declarada, não traço neutro: não preencha por inferência nem trate perfil de baixa confiança como regra.
- **Frases-assinatura por n-gramas**: sequência repetida nas amostras entra no máximo como observação, com aviso de instabilidade quando há pouca amostra ou um assunto só; promoção segue a regra de confirmação acima.
