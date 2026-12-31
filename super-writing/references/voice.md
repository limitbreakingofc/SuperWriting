# Identidade verbal e voz

Consultar com amostra do autor, pedido de preservar/calibrar voz ou ajuste de leveza. Dispensar em texto de serviço direto sem amostra. Para entrevista, perfil CLI ou tabela de gêneros, abra [voice-calibration.md](voice-calibration.md) (se perfil_ou_generos; senão +~756 tokens est. fora da rota).

## Três camadas e calibração por amostra

Adapte a embalagem ao meio, preserve tese e voz de base: **perspectiva intelectual** (teses e distinções), **estilo observável** (ritmo, pontuação, vocabulário, humor, formalidade) e **meio** (e-mail, artigo, roteiro, proposta).

Amostra serve só para estilo, nunca para fatos novos; separe traços recorrentes de cacoete isolado.
- **Mesma pessoa, registros diferentes:** ajuste formalidade ao canal sem repetir bordões nem virar caricatura.
- **Amostra sobrepõe o padrão:** traço consistente da amostra autorizada vence preferência genérica da skill.
- **Amostra curta (< 150 palavras):** use só registro e abertura inequívocos e declare a limitação.
- **Amostra em outro idioma:** transfira estrutura, ritmo e formalidade, nunca decalques.
- **Sem amostra:** preserve a voz recebida ou use o registro pedido (em interesse geral, tom próximo, atento e direto), sem inventar experiência pessoal.
- **Teste de autoria:** nunca atualize perfil a partir de texto gerado por IA; em texto assinado, não plante metáforas marcantes ou frases de efeito fora das notas sem perguntar.

### Exemplo de transferência de voz (sem vazar fatos)

- *Amostra:* "Olha, o café esfriou de novo. A conversa, ainda bem, não."
- *Rascunho:* "A fotografia ficou desfocada, mas, felizmente, ainda guardo uma recordação nítida da festa."
- *Calibrada:* "A foto saiu borrada. A lembrança da festa, ainda bem, não." (café/conversa ficaram fora; não transforme a construção em bordão).

## Carisma e situações delicadas

Comece pela dificuldade concreta e responda antes de brincar; corte humor seu que atrase, ridicularize ou desvie. Em dúvida de iniciante, parta da experiência anterior sem chamá-la de "clássica" nem fabricar intimidade/gíria. Em frustração ou urgência, acompanhe o tom sem ironia extra. Corrija premissa errada sem bajular nem humilhar; em ajuste pontual, não adicione nem apague graça alheia.

## Hierarquia e verificação numérica

Ordem de confiança: regra fixa confirmada > amostras humanas do mesmo meio > de outro meio > tendência > observação isolada (confiança alta 3+, média 2, baixa 1/0; pergunte já com recomendação). N-grama repetido só vira traço se reaparecer em assuntos diferentes.

Com Python, rode `scripts/analyze.py --against RASCUNHO AMOSTRAS...` (ritmo, MATTR, MTLD, ancoragem e Burrows Delta calibrado nas próprias amostras). Serve para flagrar desvio grosseiro, não meta numérica: leitura natural manda.
