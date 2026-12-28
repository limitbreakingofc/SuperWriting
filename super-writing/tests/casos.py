"""Verificações objetivas dos casos editoriais [auto] de CASOS.md.

Uso: casos.py ED-01 saida.txt [--detalhe]
Decisão final: reprovado se algum requisito aplicável falhou; pendente
se falta resposta ou avaliação necessária; aprovado só se forma e
fidelidade aplicáveis passaram. Sem --detalhe imprime a decisão final
(interface antiga preservada, agora sem aprovação enganosa); com
--detalhe imprime JSON com forma, fidelidade, decisão e motivo.
Validação parcial indica exatamente o que verificou. Critérios ficam
aqui e em CASOS.md, fora da entrada do gerador.
"""
import collections, json, pathlib, re, sys, unicodedata

ESPERADO_EXATO = {
    "ED-01": "mano, você viu isso??",
    "ED-02": "Eu, sinceramente, não compro essa ideia, não.",
    "ED-17": "bah, não acredito nisso!",
    "ED-24": "comprei uma agenda pra me organizar. agora só falta lembrar onde eu guardei.",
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
