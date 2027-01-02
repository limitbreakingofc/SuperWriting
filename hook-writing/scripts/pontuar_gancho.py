#!/usr/bin/env python3
"""Pontua um gancho em português por painel de critérios, pelo elo mais fraco.

Uso:
  pontuar_gancho.py TEXTO [--incluir CRITERIO] [--nao-aplica CRITERIO] [--nota-manual CRITERIO=NOTA] [--json]
  pontuar_gancho.py TEXTO --registrar ARQUIVO --resultado VALOR
                     --janela DIAS [--video VIDEO] [--data AAAA-MM-DD]
  pontuar_gancho.py --calibrar ARQUIVO [--janela DIAS]
  pontuar_gancho.py TEXTO --conciso [--max-chars N] [--max-linhas N]
                     [--hash-anterior HASH]  (só critérios abaixo de 2, com teto)

A nota é o menor valor aplicável entre sujeito, ação, especificidade e
clareza. Estado final, contraste e previsão são observações opcionais.
Use --incluir para exigir cada uma delas ou --nota-manual para corrigir
a leitura mecânica. Uma possível isca vaga sempre pede revisão de
clareza e previsão, salvo exclusão explícita com --nao-aplica.

Calibração: registre gancho, nota e resultado medido do próprio canal aos
7 e aos 28 dias (a métrica é do usuário: visualizações, retenção, razão
para a mediana do canal). --calibrar confere se a nota separa acerto de
erro nesse registro; se não separar, declara e recomenda aposentar a nota
e ficar só com o diagnóstico por critério. Nada aqui promete viralidade,
CTR ou retenção.
"""
import argparse, datetime, json, math, pathlib, re, sys, unicodedata
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from contrato_saida import (MAX_CHARS_PADRAO, MAX_LINHAS_PADRAO, adicionar_argumentos_contrato,
                           formatar_violacoes, hash_curto, violacao)

CRITERIOS = ["sujeito", "acao", "estado_final", "contraste", "previsao", "especificidade", "clareza"]
OPCIONAIS = ("estado_final", "contraste", "previsao")
ROTULOS = {
    "sujeito": "sujeito claro",
    "acao": "ação",
    "estado_final": "estado final concreto",
    "contraste": "contraste",
    "previsao": "pergunta ou previsão formulável",
    "especificidade": "especificidade ou âncora",
    "clareza": "clareza sem confusão",
}
CONSERTOS = {
    "sujeito": "nomear quem age ou está em jogo logo na abertura",
    "acao": "verificar se a ação ou a situação ficou clara para quem ouve",
    "estado_final": "conferir qual resultado a fonte comprova e em que condições",
    "contraste": "verificar se a comparação tem base comum e respaldo na fonte",
    "previsao": "mostrar o fato que importa e entregar a resposta assim que houver base",
    "especificidade": "conferir se há um detalhe útil no material, sem inventar números",
    "clareza": "explicitar o assunto e retirar o que atrapalha a primeira escuta",
}
CLICKBAIT = [
    "voce nao vai acreditar", "nao vai acreditar", "vai te chocar", "chocante",
    "muda tudo", "mudou tudo", "segredo que", "o que aconteceu depois",
    "ninguem te conta", "voce precisa ver", "impossivel acreditar",
]
VAGOS = {"isso", "aquilo", "coisa", "coisas", "tudo", "nada", "algo", "segredo",
         "verdade", "negocio", "treco", "parada", "historia", "jeito", "forma"}
PRONOMES = {"voce", "eu", "ele", "ela", "nos", "a gente", "eles", "elas"}
VERBOS_ACAO = {
    "perdeu", "ganhou", "voltou", "sumiu", "quebrou", "apagou", "salvou", "comprou",
    "vendeu", "parou", "comecou", "caiu", "subiu", "morreu", "nasceu", "fugiu",
    "entrou", "saiu", "chegou", "descobriu", "escondeu", "roubou", "queimou",
    "virou", "ficou", "deixou", "levou", "trouxe", "abriu", "fechou", "cortou",
    "pagou", "cobrou", "gastou", "economizou", "aprendeu", "ensinou", "testou",
    "trocou", "montou", "desmontou", "consertou", "estragou", "venceu", "empatou",
    "abre", "fecha", "volta", "comeca", "termina", "suspende", "interdita", "muda",
    "entra", "sai", "encerra", "retoma", "atende", "passa", "reabre", "chega",
}
COPULAS = {"e", "esta", "estava", "foi", "era", "tem", "tinha", "parece", "fica"}
RESULTADOS = {
    "vazia", "vazio", "zerado", "zerada", "quebrado", "quebrada", "apagado", "apagada",
    "perdido", "perdida", "morto", "morta", "preso", "presa", "sozinho", "sozinha",
    "rico", "rica", "pobre", "limpo", "limpa", "pronto", "pronta", "de volta",
    "sem nada", "no zero", "do zero", "pela metade", "o dobro", "metade",
}
CONTRASTE_MARCAS = ["mas", "so que", "apesar", "antes", "depois", "agora", "enquanto",
                    "porem", "ainda assim", "mesmo assim", "achando que", "em vez de"]
MEDIDAS = {"meses", "anos", "dias", "horas", "minutos", "segundos", "reais", "kg",
           "km", "metros", "vezes", "por cento", "%"}

def _norm(texto):
    t = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in t if not unicodedata.combining(c))

def _palavras(texto):
    return re.findall(r"[\wÀ-ÿ]+(?:[-'][\wÀ-ÿ]+)*|\d+(?:[.,]\d+)*", texto.lower())

def _nome_proprio(texto):
    # Capitalizada fora do início de frase: nome de pessoa, obra ou lugar.
    for m in re.finditer(r"[A-ZÀ-Ý][a-zà-ÿ]{2,}", texto):
        antes = texto[: m.start()].rstrip()
        if antes and antes[-1] not in ".!?":
            return m.group(0)
    return None

def _expressao(termos):
    return re.compile(r"\b(?:" + "|".join(map(re.escape, sorted(termos, key=len, reverse=True))) + r")\b")


ISCA = _expressao(CLICKBAIT)
RESULTADO = _expressao(RESULTADOS)
CONTRASTE = _expressao(CONTRASTE_MARCAS)
MEDIDA_UNITARIA = _expressao(("um dia", "uma hora", "um ano", "um mes", "um minuto",
                              "um segundo", "um real", "um metro", "um km", "um kg"))


def pontuar(texto, nao_aplica=(), notas_manuais=None, *, incluir=()):
    """Devolve painel por critério e nota pelo elo mais fraco aplicável."""
    notas_manuais = notas_manuais or {}
    norm = " ".join(_norm(texto).split())
    norm_palavras = _palavras(norm)
    conjunto = set(norm_palavras)
    numero = bool(re.search(r"\d", texto) or MEDIDA_UNITARIA.search(norm)) or bool(conjunto & {
        "dois", "duas", "tres", "quatro", "cinco", "seis", "sete",
        "oito", "nove", "dez", "cem", "mil", "primeiro", "primeira", "dobro", "metade"})
    nome = _nome_proprio(texto)
    clickbait = ISCA.search(norm)
    vagos = conjunto & VAGOS
    painel = {}

    # Sujeito
    if conjunto & PRONOMES or "a gente" in norm:
        painel["sujeito"] = (2, "pronome ou pessoa nomeada na abertura")
    elif nome:
        painel["sujeito"] = (2, f"nome próprio presente: {nome}")
    elif norm_palavras and norm_palavras[0] in ("isso", "aquilo"):
        painel["sujeito"] = (0, "abre com demonstrativo sem antecedente")
    elif re.match(r"^[A-ZÀ-Ý][a-zà-ÿ]{2,}\s+\w+(ou|eu|iu|ava|ia)\b", texto):
        painel["sujeito"] = (2, "abre com nome próprio seguido de verbo")
    elif norm_palavras and norm_palavras[0] in ("o", "a", "os", "as", "um", "uma") and len(norm_palavras) > 2:
        painel["sujeito"] = (2, "abre com artigo e substantivo nomeando o sujeito")
    elif norm_palavras and norm_palavras[0] in ("esse", "essa", "este", "esta"):
        painel["sujeito"] = (0, "abre com demonstrativo vago, sem dizer de quem ou do que se trata")
    else:
        painel["sujeito"] = (1, "sujeito não detectado por marca de texto; conferir a olho")

    # Ação
    acoes = conjunto & VERBOS_ACAO
    if acoes:
        painel["acao"] = (2, f"verbo de ação presente: {sorted(acoes)[0]}")
    elif conjunto & COPULAS:
        painel["acao"] = (1, "verbo de estado ou ligação detectado, conferir no contexto")
    elif any(p.endswith(("ou", "eu", "iu", "ando", "endo", "indo")) and len(p) > 4 for p in norm_palavras):
        painel["acao"] = (1, "forma verbal possível detectada; conferir se é ação de verdade")
    else:
        painel["acao"] = (0, "o vocabulário limitado do painel não reconheceu a ação")

    # Estado final concreto
    resultados = RESULTADO.findall(norm)
    if resultados:
        painel["estado_final"] = (2, f"resultado concreto nomeado: {sorted(resultados)[0]}")
    elif re.search(r"\bnao (foi|era|comprou|vendeu|voltou|funcionou|deu|passou)\b", norm):
        painel["estado_final"] = (2, "resultado negado concreto fecha o estado final")
    elif numero and (conjunto & MEDIDAS or re.search(r"\d", texto)):
        painel["estado_final"] = (1, "há número ou medida, mas o estado final não está nomeado")
    elif vagos:
        painel["estado_final"] = (0, f"desfecho vago: {sorted(vagos)[0]} não é estado imaginável")
    else:
        painel["estado_final"] = (1, "estado final não detectado por marca; conferir se dá para imaginar o resultado")

    # Contraste
    marcas = CONTRASTE.findall(norm)
    negacao_concreta = bool(re.search(r"\bnao (foi|era|comprou|vendeu|voltou|funcionou|deu|passou)\b", norm))
    if marcas and (acoes or resultados or numero):
        painel["contraste"] = (2, f"possível comparação ou sequência temporal com '{marcas[0].strip()}'")
    elif negacao_concreta and (resultados or acoes):
        painel["contraste"] = (2, "negação ligada a um fato, conferir se há comparação")
    elif marcas or negacao_concreta:
        painel["contraste"] = (1, "há negação ou marca temporal, mas os dois polos não estão declarados")
    else:
        painel["contraste"] = (0, "sem marca de contraste")

    # Pergunta ou previsão formulável
    if clickbait:
        painel["previsao"] = (0, f"possível isca vaga ('{clickbait[0]}'), conferir se há informação útil")
    elif "?" in texto and not vagos and (nome or numero or acoes):
        painel["previsao"] = (2, "pergunta ligada a uma ação, nome ou medida")
    elif re.search(r"\b(por que|porque|como|sera que|o que)\b", norm) and (nome or numero or acoes):
        painel["previsao"] = (2, "lacuna causal ou de mecanismo sobre fato concreto: dá para prever")
    elif re.search(r"\bnao (foi|era)\b", norm) and acoes:
        painel["previsao"] = (2, "nega a causa óbvia e deixa a causa real em aberto")
    elif acoes and (resultados or numero):
        painel["previsao"] = (1, "há um fato concreto, a dúvida pode estar implícita")
    else:
        painel["previsao"] = (0, "sem pergunta nem lacuna formulável detectada")

    # Especificidade ou âncora
    if numero or nome:
        painel["especificidade"] = (2, "âncora concreta: " + (f"nome {nome}" if nome else "número ou medida"))
    elif conjunto & MEDIDAS:
        painel["especificidade"] = (1, "medida citada sem número que a fixe")
    elif vagos and len(vagos) >= 2:
        painel["especificidade"] = (0, "só termos vagos, nenhuma âncora")
    elif len([p for p in norm_palavras if len(p) > 3]) >= 4:
        painel["especificidade"] = (1, "sem número nem nome; âncora só verbal, conferir se o tema tem material")
    else:
        painel["especificidade"] = (0, "nenhuma âncora detectada")

    # Clareza sem confusão
    problemas = []
    if clickbait:
        problemas.append("isca vaga no lugar do assunto")
    if norm_palavras and norm_palavras[0] in ("isso", "aquilo"):
        problemas.append("abre com referente sem antecedente")
    frases = [f for f in re.split(r"[.!?]", texto) if f.strip()]
    if frases and max(len(f.split()) for f in frases) > 30:
        problemas.append("frase longa, verificar se as relações ficam claras na primeira escuta")
    if len(vagos) >= 2:
        problemas.append("termos vagos repetidos")
    if not problemas:
        painel["clareza"] = (2, "nenhuma marca de confusão detectada")
    elif len(problemas) == 1:
        painel["clareza"] = (1, problemas[0])
    else:
        painel["clareza"] = (0, "; ".join(problemas))

    # Conserve as indicações do painel completo sem punir uma resposta direta.
    ativos = (set(CRITERIOS) - set(OPCIONAIS)) | set(incluir) | set(notas_manuais)
    # Compare apenas notas produzidas pela mesma configuração. O alerta
    # automático de isca depende do texto e não altera a rubrica configurada.
    rubrica = "4.43/" + ",".join(c for c in CRITERIOS if c in ativos and c not in nao_aplica)
    if clickbait:
        ativos.add("previsao")
    ativos.difference_update(nao_aplica)
    criterios = {}
    for c in CRITERIOS:
        nota, evidencia = painel[c]
        origem = "mecânica"
        if c in notas_manuais:
            nota, origem = notas_manuais[c], "manual"
            evidencia += " (nota corrigida por quem escreve)"
        criterios[c] = {
            "rotulo": ROTULOS[c],
            "nota": None if c in nao_aplica else nota,
            "conta_na_nota": c in ativos,
            "evidencia": evidencia,
            "origem": origem,
            "conserto": CONSERTOS[c] if c in ativos and nota < 2 else None,
        }
    aplicaveis = [v["nota"] for v in criterios.values() if v["conta_na_nota"]]
    nota_final = min(aplicaveis) if aplicaveis else None
    elo = [ROTULOS[c] for c in CRITERIOS if c in ativos and criterios[c]["nota"] == nota_final]
    return {
        "gancho": texto,
        "rubrica": rubrica,
        "criterios": criterios,
        "nota": nota_final,
        "elo_mais_fraco": elo,
        "leitura": {0: "conferir o trecho", 1: "conferir o contexto", 2: "sem alerta nos critérios ativos"}.get(nota_final),
        "aviso": "triagem mecânica por marcas de texto, calibrável no próprio canal; não prevê viralidade, CTR nem retenção",
    }

def _pearson(xs, ys):
    n = len(xs)
    if n < 2:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den if den else None

def _postos(valores):
    ordem = sorted(range(len(valores)), key=lambda i: valores[i])
    postos = [0.0] * len(valores)
    i = 0
    while i < len(ordem):
        j = i
        while j + 1 < len(ordem) and valores[ordem[j + 1]] == valores[ordem[i]]:
            j += 1
        media = (i + j) / 2 + 1
        for k in range(i, j + 1):
            postos[ordem[k]] = media
        i = j + 1
    return postos

def _validar_rubrica(registros):
    if len({str(r.get("rubrica")) for r in registros}) > 1:
        raise ValueError("rubricas diferentes na mesma janela, separe os registros por versão e critérios")


def calibrar(registros, janela=None):
    """Confere se a nota separa resultado no registro do próprio canal."""
    if any(not isinstance(r, dict) for r in registros):
        raise ValueError("cada registro deve ser um objeto JSON")
    if janela is None and len({str(r.get("janela_dias")) for r in registros}) > 1:
        raise ValueError("janelas diferentes no registro, escolha --janela 7 ou --janela 28")
    if janela is not None:
        registros = [r for r in registros if r.get("janela_dias") == janela]
    _validar_rubrica(registros)
    pares = [(r["nota"], r["resultado"]) for r in registros
             if type(r.get("nota")) in (int, float) and r["nota"] in (0, 1, 2)
             and type(r.get("resultado")) in (int, float) and math.isfinite(r["resultado"])]
    n = len(pares)
    base = {"registros": n, "janela_dias": janela}
    if n < 8:
        return {**base, "veredito": "amostra insuficiente",
                "detalhe": f"{n} registro(s) com nota e resultado; abaixo de 8 não dá para concluir nada, continue registrando"}
    notas = [p[0] for p in pares]
    resultados = [p[1] for p in pares]
    if len(set(notas)) < 2 or len(set(resultados)) < 2:
        return {**base, "veredito": "não separa",
                "detalhe": "sem variação de nota ou de resultado no registro: a nota não está separando nada; aposente a nota e fique com o diagnóstico por critério"}
    rho = _pearson(_postos(notas), _postos(resultados))
    r = _pearson(notas, resultados)
    base.update({"spearman": round(rho, 3), "pearson": round(r, 3)})
    if rho is None or rho < 0.2:
        return {**base, "veredito": "não separa",
                "detalhe": "neste canal e nesta amostra a nota não separa acerto de erro; aposente a nota como número e use só o diagnóstico por critério, ou recalibre os critérios com os dados reais"}
    return {**base, "veredito": "separa nesta amostra",
            "detalhe": "a nota acompanha o resultado registrado até aqui; continue conferindo a cada leva, sem transformar isso em promessa para o próximo vídeo"}

def _ler_registro(caminho):
    p = pathlib.Path(caminho)
    if not p.exists() or not p.read_text(encoding="utf-8-sig").strip():
        return []
    try:
        dados = json.loads(p.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError:
        raise ValueError(f"{caminho} existe e não é JSON válido; nada foi gravado")
    if not isinstance(dados, list) or not all(isinstance(r, dict) for r in dados):
        raise ValueError(f"{caminho} não contém uma lista JSON de registros; nada foi gravado")
    return dados

def registrar(caminho, avaliacao, resultado, janela, video, data):
    if not math.isfinite(resultado):
        raise ValueError("resultado deve ser finito")
    dados = _ler_registro(caminho)
    dados.append({
        "data": data,
        "gancho": avaliacao["gancho"],
        "nota": avaliacao["nota"],
        "rubrica": avaliacao["rubrica"],
        "criterios": {c: v["nota"] for c, v in avaliacao["criterios"].items()},
        "resultado": resultado,
        "janela_dias": janela,
        "video": video,
    })
    _validar_rubrica(r for r in dados if r.get("janela_dias") == janela)
    pathlib.Path(caminho).write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def texto_painel(av):
    linhas = [f"Gancho: {av['gancho']}"]
    for c in CRITERIOS:
        v = av["criterios"][c]
        nota = "não se aplica" if v["nota"] is None else f"{v['nota']}/2"
        if v["nota"] is not None and not v["conta_na_nota"]:
            nota = "opcional, fora da nota"
        linhas.append(f"- {v['rotulo']}: {nota} ({v['evidencia']})")
        if v["conserto"]:
            linhas.append(f"  conserto: {v['conserto']}")
    if av["nota"] is None:
        linhas.append("Sem critérios aplicáveis.")
    else:
        linhas.append(f"Nota pelo elo mais fraco: {av['nota']}/2, {av['leitura']} (elo: {', '.join(av['elo_mais_fraco'])})")
    linhas.append(f"Aviso: {av['aviso']}.")
    return "\n".join(linhas)

def texto_conciso(av, max_chars=MAX_CHARS_PADRAO, max_linhas=MAX_LINHAS_PADRAO, conteudo=None, hash_anterior=None):
    """Contrato de saída: só critérios abaixo de 2 (aprovado fora), com teto."""
    violacoes = []
    for c in CRITERIOS:
        v = av["criterios"][c]
        if not v["conta_na_nota"] or v["nota"] >= 2:
            continue
        detalhe = v["evidencia"]
        if v["conserto"]:
            detalhe += f"; conserto: {v['conserto']}"
        violacoes.append(violacao(c, "gancho", detalhe, nivel=f"{v['nota']}/2"))
    nota = "-" if av["nota"] is None else f"{av['nota']}/2"
    cabecalho = f"nota={nota}"
    return formatar_violacoes(violacoes, max_chars=max_chars, max_linhas=max_linhas,
                              conteudo=conteudo if conteudo is not None else av["gancho"],
                              hash_anterior=hash_anterior, cabecalho=cabecalho)

def main():
    ap = argparse.ArgumentParser(description="Painel de gancho pelo elo mais fraco, com calibração no próprio canal.")
    ap.add_argument("gancho", nargs="?", help="texto do gancho entre aspas")
    ap.add_argument("--incluir", action="append", choices=OPCIONAIS, default=[],
                    help="considere na nota um critério opcional, repita para incluir outros")
    ap.add_argument("--nao-aplica", default="", help="critérios sem material no tema, separados por vírgula")
    ap.add_argument("--nota-manual", action="append", default=[], help="correção de quem escreve no formato CRITERIO=NOTA")
    ap.add_argument("--registrar", help="arquivo JSON de registro do canal (append)")
    ap.add_argument("--resultado", type=float, help="resultado medido do vídeo, na métrica do usuário")
    ap.add_argument("--janela", type=int, choices=(7, 28), help="janela do resultado em dias")
    ap.add_argument("--video", help="título ou id do vídeo, para o registro")
    ap.add_argument("--data", default=datetime.date.today().isoformat())
    ap.add_argument("--calibrar", help="arquivo JSON de registro para conferir se a nota separa")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--conciso", action="store_true",
                    help="contrato de saída: só critérios abaixo de 2, uma linha cada, com teto")
    adicionar_argumentos_contrato(ap)
    a = ap.parse_args()
    try:
        if a.calibrar:
            res = calibrar(_ler_registro(a.calibrar), janela=a.janela)
            print(json.dumps(res, ensure_ascii=False, indent=2) if a.json
                  else f"Calibração ({res['registros']} registros): {res['veredito']}. {res['detalhe']}")
            return 0
        if not a.gancho or not a.gancho.strip():
            ap.error("informe o texto do gancho ou use --calibrar")
        nao_aplica = [c.strip() for c in a.nao_aplica.split(",") if c.strip()]
        desconhecidos = [c for c in nao_aplica if c not in CRITERIOS]
        if desconhecidos:
            raise ValueError(f"critério desconhecido em --nao-aplica: {', '.join(desconhecidos)}; válidos: {', '.join(CRITERIOS)}")
        manuais = {}
        for item in a.nota_manual:
            nome, _, valor = item.partition("=")
            if nome.strip() not in CRITERIOS or valor.strip() not in ("0", "1", "2"):
                raise ValueError(f"--nota-manual inválida: {item!r}; formato criterio=0|1|2")
            manuais[nome.strip()] = int(valor)
        av = pontuar(a.gancho, nao_aplica=nao_aplica, notas_manuais=manuais, incluir=a.incluir)
        if a.registrar:
            if a.resultado is None or a.janela is None:
                raise ValueError("registrar pede --resultado e --janela 7 ou 28")
            registrar(a.registrar, av, a.resultado, a.janela, a.video, a.data)
        conteudo = json.dumps([a.gancho, av["rubrica"], sorted(nao_aplica), manuais], sort_keys=True)
        if a.hash_anterior and a.hash_anterior.strip().lower() == hash_curto(conteudo):
            print(f"sem mudança {hash_curto(conteudo)}")
        elif a.json:
            print(json.dumps(av, ensure_ascii=False, indent=2))
        elif a.conciso:
            print(texto_conciso(av, max_chars=a.max_chars, max_linhas=a.max_linhas,
                                conteudo=conteudo))
        else:
            print(texto_painel(av))
        if a.registrar and not a.conciso and not a.json:
            print(f"Registrado em {a.registrar} (resultado {a.resultado:g} aos {a.janela} dias).")
        return 0
    except (ValueError, OSError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
