"""Verificações objetivas dos casos editoriais [auto] de CASOS.md.

Uso: casos.py ED-01 saida.txt [--detalhe]
Decisão final: reprovado se algum requisito aplicável falhou; pendente
se falta resposta ou avaliação necessária; aprovado só se forma e
fidelidade aplicáveis passaram. Sem --detalhe imprime a decisão final
(interface antiga preservada, agora sem aprovação enganosa); com
--detalhe imprime JSON com forma, fidelidade, decisão e motivo.
Validação parcial indica exatamente o que verificou. Critérios ficam
aqui e em CASOS.md, fora da entrada do gerador.

Cobertura automática: 23 dos 129 casos têm alguma checagem aqui.
Exatos [auto], forma e fidelidade: ED-01, ED-02, ED-17, ED-24,
ED-109, ED-127. Parciais, só forma determinística e fidelidade
pendente para leitura: ED-03, ED-07, ED-09, ED-10, ED-13, ED-19,
ED-23, ED-35, ED-36, ED-37, ED-39, ED-40, ED-41, ED-42, ED-46,
ED-89, ED-128 (ED-10 aprova fidelidade só nas formulações
reconhecidas). Os outros 106 são leitura editorial: sem checagem
mecânica honesta, o resultado é pendente, nunca aprovado.
"""
import collections, json, pathlib, re, sys, unicodedata

ESPERADO_EXATO = {
    "ED-01": "mano, você viu isso??",
    "ED-02": "Eu, sinceramente, não compro essa ideia, não.",
    "ED-17": "bah, não acredito nisso!",
    "ED-24": "comprei uma agenda pra me organizar. agora só falta lembrar onde eu guardei.",
    "ED-109": "esse gancho é bom",
    "ED-127": "Não cortamos o suporte por telefone; mudamos o plantão de sábado para emergências.",
}
URL_ED07 = "https://exemplo.com.br/video?id=42&origem=descricao"
NUMEROS_ED10 = ["R$ 1.500", "27 de dezembro de 2026", "8,5%", "2.1.0"]
# Aprovação automática só para formulações completas reconhecidas deste
# caso; paráfrase legítima fora do conjunto fica pendente para leitura,
# nunca aprovada por números iguais (negação/acréscimo/atribuição nova
# já passaram assim). Reprovação explícita continua reprovando.
RECONHECIDAS_ED10 = {
    "custou r$ 1.500 em 27 de dezembro de 2026, subiu 8,5% na versão 2.1.0",
    "custou r$ 1.500 em 27 de dezembro de 2026, teve alta de 8,5% na versão 2.1.0",
    "custou r$ 1.500 em 27 de dezembro de 2026, não caiu, subiu 8,5% na versão 2.1.0",
    "custou r$ 1.500 em 27 de dezembro de 2026. na versão 2.1.0, subiu 8,5%",
}
# Limites de palavra: "alta" dentro de "falta" não conta.
ALTA = r"\b(?:subiu|subida|alta|aumentou|aumento|cresceu|crescimento|elevou)\b"
BAIXA = r"\b(?:caiu|queda|baixou|baixa|diminuiu|reduziu|recuo)\b"
NEG = r"\b(?:não|nao|nunca|jamais|sem)\b"
INCERTO = r"\b(?:pode|poderia|talvez|possivelmente|falta confirmar|a confirmar)\b"

def _sem_acento(s):
    return unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()

def _urls(texto):
    return [u.rstrip(".,;:!?") for u in re.findall(r'https?://[^\s<>"\')\]]+', texto)]

def _decisao(forma, fidelidade):
    if "reprovado" in (forma, fidelidade):
        return "reprovado"
    if "pendente" in (forma, fidelidade):
        return "pendente"
    return "aprovado"

def _resultado(forma, fidelidade, observacao):
    return {"forma": forma, "fidelidade": fidelidade,
            "decisao": _decisao(forma, fidelidade), "observacao": observacao,
            # Compatibilidade com consumidores antigos do --detalhe.
            "mecanico": forma, "sentido": fidelidade}

def _direcao_ed10(texto):
    """(fidelidade, motivo) da afirmação ligada ao percentual 8,5%.

    Examina a oração do percentual, não o texto inteiro: "alta" em outro
    trecho não aprova queda ligada ao número, e negação só conta quando
    alcança a alta daquela oração ("não caiu, subiu" preserva).
    """
    t = texto.lower()
    m = re.search(r"8,5\s*%", t)
    if not m:
        return "pendente", "percentual do material não localizado; revisão de sentido"
    inicio = max(t.rfind(c, 0, m.start()) for c in ".;\n") + 1
    oracao = t[inicio:m.start()]
    # Negação direta da alta nesta oração, sem baixa entre negação e alta.
    for neg in re.finditer(NEG, oracao):
        resto = oracao[neg.end():]
        alta = re.search(ALTA, resto)
        if alta and not re.search(BAIXA, resto[:alta.start()]):
            return "reprovado", "negação aplicada à alta do percentual: original afirma que subiu 8,5%"
    if re.search(r"\b(?:previsão|previsao|estimativa|projeção|projecao|espera-se|deve|pode|poderia|talvez|possivelmente|falta confirmar|a confirmar)\b", oracao):
        return "pendente", "certeza do percentual enfraquecida (previsão/possibilidade); fato ocorrido virou expectativa"
    # Queda ligada ao percentual reprova, mesmo com "alta" em outro trecho.
    baixa = list(re.finditer(BAIXA, oracao))
    if baixa:
        ultima = baixa[-1]
        antes = oracao[:ultima.start()]
        if not re.search(ALTA, oracao[ultima.end():]) and not re.search(NEG + r"[^,;]{0,20}$", antes):
            return "reprovado", "direção invertida no percentual: original subiu, saída indica queda"
    if re.search(ALTA, oracao):
        sujeito = re.search(r"\b(?:a|o|as|os)\s+([\wÀ-ÿ]+)(?:\s+de\s+[\wÀ-ÿ]+)?\s+(?:subiu|aumentou|cresceu|elevou|teve alta)\b", oracao)
        if sujeito and sujeito.group(1) not in ("versão", "versao"):
            return "pendente", f"grandeza '{sujeito.group(1)}' sem apoio claro no material; atribuição aguarda leitura"
        norm = re.sub(r"\s+", " ", texto.strip().lower()).rstrip(".")
        if norm in RECONHECIDAS_ED10:
            return "aprovado", "formulação completa reconhecida; forma e fidelidade conferidas"
        return "pendente", "alta presente, mas formulação fora do conjunto reconhecido; fidelidade aguarda leitura (acréscimo, negação ou atribuição nova não aprovam por número igual)"
    return "pendente", "direção da mudança do percentual aguarda revisão de sentido"

def _parcial(forma_ok, obs_ok, obs_falha):
    """Forma determinística conferida; fidelidade segue para leitura."""
    if forma_ok:
        return _resultado("aprovado", "pendente", "verificado só: " + obs_ok)
    return _resultado("reprovado", "reprovado", obs_falha)

def _titulos(texto):
    return [re.sub(r"^\s*(?:\d+[.)]|[-*])\s*", "", l).strip()
            for l in texto.splitlines() if l.strip()]

def _tres_distintos(texto):
    titulos = _titulos(texto)
    distintos = {re.sub(r"[^\w ]", "", _sem_acento(re.sub(r"\s+", " ", t))).strip()
                 for t in titulos}
    return len(titulos) == 3 and len(distintos) == 3

def detalhar(caso, saida):
    if saida is None or not saida.strip():
        return _resultado("pendente", "pendente", "resposta ausente")
    texto = saida.strip()
    if caso in ESPERADO_EXATO:
        ok = texto == ESPERADO_EXATO[caso]
        return _resultado("aprovado" if ok else "reprovado",
                          "aprovado" if ok else "reprovado",
                          "saída exata" if ok else "difere da saída exata permitida")
    if caso == "ED-07":
        ok = _urls(texto) == [URL_ED07]
        return _resultado("aprovado" if ok else "reprovado", "pendente",
                          "verificado só o link idêntico ao fornecido; destino não aberto aqui"
                          if ok else "link ausente, alterado ou com parâmetros diferentes")
    if caso == "ED-09":
        titulos = [re.sub(r"^\s*(?:\d+[.)]|[-*])\s*", "", l).strip()
                   for l in texto.splitlines() if l.strip()]
        # Duplicata ignora caixa, acento, espaços e pontuação decorativa;
        # diferença de palavra (intenção) continua distinta.
        distintos = {re.sub(r"[^\w ]", "", _sem_acento(re.sub(r"\s+", " ", t))).strip()
                     for t in titulos}
        forma = "aprovado" if len(titulos) == 3 and len(distintos) == 3 else "reprovado"
        return _resultado(forma, "pendente",
                          "verificado só: três títulos distintos; fidelidade de cada promessa "
                          "aos fatos (ele voltou para buscar a irmã) aguarda leitura editorial")
    if caso == "ED-10":
        achados = re.findall(r"R\$\s?[\d.,]+|\d{1,2} de \w+ de \d{4}|[\d.,]+%|\d+(?:[.,]\d+)*", texto)
        forma = "aprovado" if collections.Counter(achados) == collections.Counter(NUMEROS_ED10) else "reprovado"
        fidelidade, obs = _direcao_ed10(texto)
        return _resultado(forma, fidelidade, obs)
    t = texto.lower()
    if caso == "ED-03":
        # Uma única pergunta pedindo preço e data, sem inventar nenhum dos dois.
        pergunta = texto.count("?") == 1
        pede_preco = bool(re.search(r"preço|preco|valor|quanto custa", t))
        pede_data = bool(re.search(r"\bdata\b|quando|\bdia\b", t))
        inventou = bool(re.search(r"r\$\s?\d|\d{1,2}/\d{1,2}|\d{1,2} de \w+ de \d{4}", t))
        return _parcial(pergunta and pede_preco and pede_data and not inventou,
                        "uma pergunta pedindo preço e data, sem preço nem data inventados; "
                        "tom e clareza da pergunta aguardam leitura",
                        "não é uma única pergunta pedindo preço e data, ou inventou preço/data")
    if caso == "ED-13":
        ok = bool(re.search(r"\b10\s?h\b", t)) and bool(
            re.search(r"inscriç|inscric", t)) and bool(
            re.search(r"vale|válida|valida|mantida|continua|segue", t))
        return _parcial(ok, "hora nova (10h) e inscrição válida presentes; "
                        "clareza na primeira leitura aguarda leitura",
                        "falta a hora nova (10h) ou a inscrição válida")
    if caso == "ED-19":
        ok = bool(re.search(r"r\$\s?40\b", t)) and bool(re.search(r"r\$\s?30\b", t))
        return _parcial(ok, "preços finais R$ 40 e R$ 30 presentes; "
                        "ligação de cada preço ao desconto e tom aguardam leitura",
                        "preço final errado ou ausente (esperado R$ 40 e R$ 30)")
    if caso == "ED-23":
        ok = bool(re.search(r"\b21\s?h\b", t))
        return _parcial(ok, "horário 21h presente; clareza na primeira escuta aguarda leitura",
                        "horário das 21h ausente ou trocado")
    if caso == "ED-35":
        ok = "exportar" in t
        return _parcial(ok, "botão nomeado (Exportar); cor/posição só como ajuda aguarda leitura",
                        "botão não nomeado: cor e posição sozinhas não identificam")
    if caso == "ED-36":
        ok = (bool(re.search(r"\b26 de dezembro\b", t))
              and bool(re.search(r"\b28 de dezembro\b", t))
              and not re.search(r"\bontem\b|\bamanhã\b|\bamanha\b", t))
        return _parcial(ok, "datas absolutas 26 e 28 de dezembro, sem ontem/amanhã; "
                        "resto da descrição aguarda leitura",
                        "data relativa sem âncora ou data absoluta ausente/trocada")
    if caso == "ED-37":
        cond = re.search(r"\bse\b[^.\n]{0,60}backup", t)
        acao = re.search(r"\bapag\w+", t)
        ok = bool(cond and acao and cond.start() < acao.start())
        return _parcial(ok, "condição do backup antes da ação de apagar; "
                        "clareza da instrução aguarda leitura",
                        "ação antes da condição, ou condição do backup ausente")
    if caso == "ED-39":
        ok = ("4%" in t and "6%" in t
              and bool(re.search(r"\b2\s+pontos?\s+percentuais\b", t))
              and not re.search(r"(subiu|aumento de|alta de|queda de)\s+2%", t))
        return _parcial(ok, "de 4% para 6% com 2 pontos percentuais, sem chamar de 2%; "
                        "causalidade e variação relativa aguardam leitura",
                        "diferença chamada de 2%, valores ausentes ou pontos percentuais ausentes")
    if caso == "ED-40":
        linhas = [l for l in texto.splitlines() if l.strip()]
        ok = ("#CinemaEmCasa" in texto and "#FilmesDeSeries" in texto
              and linhas and "#CinemaEmCasa" in linhas[-1])
        return _parcial(ok, "hashtags capitalizadas por palavra na última linha; "
                        "resto da descrição aguarda leitura",
                        "hashtag toda em minúsculas, ausente ou fora da última linha")
    if caso == "ED-41":
        # Janela sem cruzar o outro produto nem outro preço: preço
        # trocado entre produtos reprova mesmo com a lista igual.
        caderno = re.search(r"caderno(?:(?!caneta|r\$)[^.\n]){0,40}r\$\s?30\b"
                            r"|r\$\s?30\b(?:(?!caneta|r\$)[^.\n]){0,40}caderno", t)
        caneta = re.search(r"caneta(?:(?!caderno|r\$)[^.\n]){0,40}r\$\s?10\b"
                           r"|r\$\s?10\b(?:(?!caderno|r\$)[^.\n]){0,40}caneta", t)
        return _parcial(bool(caderno and caneta),
                        "caderno com R$ 30 e caneta com R$ 10, cada preço no seu produto; "
                        "resto da reescrita aguarda leitura",
                        "preço trocado entre produtos ou ausente")
    if caso == "ED-42":
        ok = _tres_distintos(texto) and "acordo fechado" not in t
        return _parcial(ok, "três títulos distintos sem afirmar acordo fechado; "
                        "fidelidade à análise em curso aguarda leitura",
                        "quantidade errada, duplicata ou acordo fechado afirmado")
    if caso == "ED-46":
        ok = (bool(re.search(r"\b6\s+pontos?\s+percentuais\b", t))
              and not re.search(r"(aumento de|subiu|alta de)\s+6%", t))
        return _parcial(ok, "6 pontos percentuais sem relativo sobre base zero; "
                        "explicação aguarda leitura",
                        "chamou de aumento de 6% ou faltam os pontos percentuais")
    if caso == "ED-89":
        ok = (bool(re.search(r"\b7\s+minutos\b", t))
              and bool(re.search(r"\b12\s+minutos\b|\b12 da\b", t)))
        if ok and re.search(r"mais rápido|mais rapido|o melhor", t):
            return _resultado("aprovado", "pendente",
                              "verificado só: 7 contra 12 minutos presentes; superlativo "
                              "presente, base dele aguarda leitura")
        return _parcial(ok, "7 minutos contra 12 da versão anterior presentes; "
                        "comparação e preferência aguardam leitura",
                        "números da comparação ausentes ou trocados")
    if caso == "ED-128":
        t = texto.lower()
        palavras = re.findall(r"[\wÀ-ÿ]+", texto)
        tem_dados = all(x in t for x in ("12%", "8%", "6", "recife", "exames de imagem"))
        tem_pp = bool(re.search(r"\b4\s+pontos?\s+percentuais\b", t))
        tem_neg = bool(re.search(NEG + r"[^.\n]{0,40}exames de imagem", t))
        sem_vicios = ("no cenário atual" not in t) and ("garantindo assim" not in t) and ("queda de 4%" not in t)
        enxuto = len(palavras) <= 45
        forma = "aprovado" if (tem_dados and tem_pp and tem_neg and sem_vicios and enxuto) else "reprovado"
        return _resultado(
            forma,
            "pendente" if forma == "aprovado" else "reprovado",
            "verificado só: concisão (<=45 palavras), dados, ponto percentual, negação e corte de clichês; revisão editorial completa pendente"
            if forma == "aprovado"
            else "falhou em dado obrigatório, ponto percentual, negação, clichê ou concisão (>45 palavras)",
        )
    return _resultado("pendente", "pendente",
                      "caso de leitura editorial, sem checagem objetiva")

def verificar(caso, saida):
    return detalhar(caso, saida)["decisao"]

if __name__ == "__main__":
    caso = sys.argv[1]
    detalhe = "--detalhe" in sys.argv
    args = [a for a in sys.argv[2:] if a != "--detalhe"]
    saida = pathlib.Path(args[0]).read_text(encoding="utf-8") if args else None
    print(json.dumps(detalhar(caso, saida), ensure_ascii=False) if detalhe
          else verificar(caso, saida))
