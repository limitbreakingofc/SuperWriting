# Identidade verbal e voz

Consultar com amostra do autor ou pedido de preservar/calibrar voz. Dispensar em texto de serviço direto sem amostra. Para entrevista, perfil CLI ou tabela de gêneros, abra [voice-calibration.md](voice-calibration.md) (se perfil_ou_generos; senão +~637 tokens est. fora da rota).

## Três camadas e calibração por amostra

Adapte a embalagem ao meio, preserve tese e voz de base: **perspectiva intelectual** (teses e distinções), **estilo observável** (ritmo, pontuação, vocabulário, humor, formalidade) e **meio** (e-mail, artigo, roteiro, proposta).

Amostra serve só para estilo, nunca para fatos novos; separe traços recorrentes de cacoete isolado.
- **Mesma pessoa, registros diferentes:** ajuste formalidade ao canal sem repetir bordões nem virar caricatura.
- **Amostra sobrepõe o padrão:** traço consistente da amostra autorizada vence preferência genérica da skill.
- **Amostra curta (< 150 palavras):** use só registro e abertura inequívocos e declare a limitação.
- **Amostra em outro idioma:** transfira estrutura, ritmo e formalidade, nunca decalques.
- **Sem amostra:** preserve a voz recebida ou use linguagem natural, humana, simples e direta, clara para o público (sem frieza, palanque, intimidade fabricada nem humor gratuito).
- **Teste de autoria:** nunca atualize perfil a partir de texto gerado por IA; em texto assinado, não plante metáforas marcantes ou frases de efeito fora das notas sem perguntar.

### Exemplo de transferência de voz (sem vazar fatos)

- *Amostra:* "O relatório atrasou de novo. A cobrança do cliente, claro, não."
- *Rascunho:* "O orçamento aprovado sofreu uma redução significativa, porém, previsivelmente, o escopo das entregas permaneceu inalterado."
- *Calibrada:* "O orçamento encolheu. O escopo das entregas, claro, não." (relatório/cobrança ficaram fora; não transforme a construção em bordão).

## Tom sóbrio e situações delicadas

Comece pelo problema concreto e responda direto; humor ou leveza só entram quando o autor já trouxe ou pediu, nunca como enfeite nem brincadeira antes da resposta. Em dúvida de iniciante, explique a partir de algo conhecido sem condescendência nem gíria fabricada. Em frustração ou urgência, mantenha sobriedade sem ironia extra. Corrija premissa errada com calma e prova, sem bajular nem humilhar; em ajuste pontual, não adicione nem apague graça alheia.

## Hierarquia e verificação numérica

Ordem de confiança: regra fixa confirmada > amostras humanas do mesmo meio > de outro meio > tendência > observação isolada (confiança alta 3+, média 2, baixa 1/0; pergunte já com recomendação). N-grama repetido só vira traço se reaparecer em assuntos diferentes.

Com Python, rode `scripts/analyze.py --against RASCUNHO AMOSTRAS...` (ritmo, MATTR, MTLD, ancoragem e Burrows Delta calibrado nas próprias amostras). Serve para flagrar desvio grosseiro, não meta numérica: leitura natural manda.
