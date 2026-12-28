#!/usr/bin/env python3
"""Cartão persistente, editável e econômico de voz autoral (Python 3 stdlib).

Combina as três camadas de identidade autoral (perspectiva, estilo observável
e meio), níveis de confirmação (observação -> tendência -> regra fixa) e o
baseline quantitativo de scripts/analyze.py, exportando um resumo compacto
(~150-250 tokens) reutilizável entre sessões sem reenviar amostras longas.

Uso:
  voice_profile.py criar --nome "Autor" [--amostras a1.txt a2.txt] -o perfil.json
  voice_profile.py atualizar perfil.json --regra-fixa "..." --evitar "..."
  voice_profile.py promover perfil.json --texto "..." --para regra_fixa
  voice_profile.py prompt perfil.json [--meio email]
  voice_profile.py comparar perfil.json rascunho.txt [--json]

Regra de segurança editorial: nunca alimente --amostras com textos gerados
pela própria IA; use apenas amostras humanas autorizadas pelo autor.
"""
import argparse, datetime, json, pathlib, sys

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import analyze

NIVEIS = ("observacoes", "tendencias", "regras_fixas")
MAPA_DESTINO = {"tendencia": "tendencias", "regra_fixa": "regras_fixas"}

def _agora_iso():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def _adicionar_unico(lista, itens):
    for item in itens or []:
        limpo = item.strip()
        if limpo and limpo not in lista:
            lista.append(limpo)

def criar_perfil(nome, idioma="pt-BR", registro="", publico="", textos_amostras=None, nomes_amostras=None):
    baseline = None
    if textos_amostras:
        baseline = analyze.construir_baseline(textos_amostras, nomes=nomes_amostras)
    return {
        "versao": 1,
        "nome": nome.strip(),
        "idioma": idioma.strip() or "pt-BR",
        "origem_amostras": "humano_confirmado",
        "atualizado_em": _agora_iso(),
        "perspectiva": {
            "teses": [],
            "distincoes": [],
            "limites": [],
        },
        "estilo": {
            "registro": registro.strip(),
            "publico": publico.strip(),
            "ritmo": "",
            "humor": "",
            "vocabulario": "",
            "aberturas_fechamentos": "",
            "evitar": [],
        },
        "meios": {},
        "evolucao": {
            "regras_fixas": [],
            "tendencias": [],
            "observacoes": [],
        },
        "baseline": baseline,
    }

def promover_traco(perfil, texto, destino):
    alvo = MAPA_DESTINO.get(destino)
    if not alvo:
        raise ValueError(f"destino inválido: {destino!r} (use 'tendencia' ou 'regra_fixa')")
    limpo = texto.strip()
    if not limpo:
        raise ValueError("texto do traço não pode ser vazio")
    evo = perfil.setdefault("evolucao", {k: [] for k in NIVEIS})
    encontrado = False
    for nivel in NIVEIS:
        lista = evo.setdefault(nivel, [])
        if limpo in lista and nivel != alvo:
            lista.remove(limpo)
            encontrado = True
        elif limpo in lista and nivel == alvo:
            encontrado = True
    if not encontrado:
        raise KeyError(f"traço não encontrado em observacoes/tendencias: {limpo!r}")
    if limpo not in evo[alvo]:
        evo[alvo].append(limpo)
    perfil["atualizado_em"] = _agora_iso()
    return perfil

def renderizar_cartao(perfil, meio=None):
    """Exporta cartão compacto (~150-250 tokens) pronto para colar no prompt."""
    linhas = [f"# Cartão de Voz: {perfil['nome']} ({perfil.get('idioma', 'pt-BR')})"]
    linhas.append("Uso exclusivo para estilo e enquadramento; nunca extrair fatos novos deste cartão.")

    est = perfil.get("estilo", {})
    cab = []
    if est.get("registro"):
        cab.append(f"registro: {est['registro']}")
    if est.get("publico"):
        cab.append(f"público: {est['publico']}")
    if est.get("ritmo"):
        cab.append(f"ritmo: {est['ritmo']}")
    if est.get("humor"):
        cab.append(f"humor: {est['humor']}")
    if est.get("vocabulario"):
        cab.append(f"vocabulário: {est['vocabulario']}")
    if est.get("aberturas_fechamentos"):
        cab.append(f"aberturas/fechamentos: {est['aberturas_fechamentos']}")
    if cab:
        linhas.append("- Estilo: " + " | ".join(cab))

    persp = perfil.get("perspectiva", {})
    if persp.get("teses"):
        linhas.append("- Perspectiva (teses): " + "; ".join(persp["teses"]))
    if persp.get("distincoes"):
        linhas.append("- Distinções próprias: " + "; ".join(persp["distincoes"]))
    if persp.get("limites"):
        linhas.append("- Limites assumidos: " + "; ".join(persp["limites"]))

    evo = perfil.get("evolucao", {})
    if evo.get("regras_fixas"):
        linhas.append("- Regras fixas (confirmadas): " + "; ".join(evo["regras_fixas"]))
    if evo.get("tendencias"):
        linhas.append("- Tendências (2+ amostras): " + "; ".join(evo["tendencias"]))
    if est.get("evitar"):
        linhas.append("- Evitar: " + "; ".join(est["evitar"]))

    if meio:
        nota_meio = (perfil.get("meios") or {}).get(meio)
        if nota_meio:
            linhas.append(f"- Ajuste para {meio}: {nota_meio}")

    base = perfil.get("baseline")
    if isinstance(base, dict) and base.get("metricas"):
        m = base["metricas"]
        aviso = " [amostra curta <150p: sinal fraco]" if base.get("aviso_amostra_curta") else ""
        linhas.append(
            f"- Baseline descritivo ({base.get('amostras', 0)} amostra(s), {base.get('palavras_totais', 0)}p{aviso}): "
            f"frase média {m['media_palavras_frase']}p, cv={m['cv_frases']}, "
            f"mattr50={m['mattr_50']}, ancoragem={m['taxa_ancoragem']}."
        )
    return "\n".join(linhas)

def _ler_json(caminho):
    return json.loads(pathlib.Path(caminho).read_text(encoding="utf-8"))

def _salvar_json(caminho, obj):
    pathlib.Path(caminho).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def _ler_textos(caminhos):
    textos = []
    for c in caminhos:
        t = analyze._ler_arquivo(c)
        if t is None:
            return None
        textos.append(t)
    return textos

def main(argv=None):
    ap = argparse.ArgumentParser(description="Cartão persistente e editável de voz autoral.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_cr = sub.add_parser("criar", help="cria perfil JSON a partir de metadados e amostras humanas")
    p_cr.add_argument("--nome", required=True)
    p_cr.add_argument("--idioma", default="pt-BR")
    p_cr.add_argument("--registro", default="")
    p_cr.add_argument("--publico", default="")
    p_cr.add_argument("--amostras", nargs="+", metavar="ARQ")
    p_cr.add_argument("-o", "--output", required=True, help="arquivo JSON de destino (fora do repositório)")

    p_at = sub.add_parser("atualizar", help="atualiza campos ou adiciona traços confirmados ao perfil")
    p_at.add_argument("perfil")
    p_at.add_argument("--registro")
    p_at.add_argument("--publico")
    p_at.add_argument("--ritmo")
    p_at.add_argument("--humor")
    p_at.add_argument("--vocabulario")
    p_at.add_argument("--aberturas")
    p_at.add_argument("--tese", action="append")
    p_at.add_argument("--distincao", action="append")
    p_at.add_argument("--limite", action="append")
    p_at.add_argument("--evitar", action="append")
    p_at.add_argument("--regra-fixa", action="append")
    p_at.add_argument("--tendencia", action="append")
    p_at.add_argument("--observacao", action="append")
    p_at.add_argument("--meio", nargs=2, action="append", metavar=("NOME", "AJUSTE"))
    p_at.add_argument("--recalcular-baseline", nargs="+", metavar="ARQ")

    p_pr = sub.add_parser("promover", help="promove observação ou tendência após confirmação do autor")
    p_pr.add_argument("perfil")
    p_pr.add_argument("--texto", required=True)
    p_pr.add_argument("--para", choices=("tendencia", "regra_fixa"), required=True)

    p_pm = sub.add_parser("prompt", help="exporta cartão compacto pronto para colar no prompt")
    p_pm.add_argument("perfil")
    p_pm.add_argument("--meio", help="inclui ajuste específico cadastrado para este meio")

    p_cp = sub.add_parser("comparar", help="compara rascunho contra o baseline salvo no perfil")
    p_cp.add_argument("perfil")
    p_cp.add_argument("rascunho")
    p_cp.add_argument("--json", action="store_true")

    a = ap.parse_args(argv)

    if a.cmd == "criar":
        textos = _ler_textos(a.amostras) if a.amostras else None
        if a.amostras and textos is None:
            return 1
        perfil = criar_perfil(
            a.nome,
            idioma=a.idioma,
            registro=a.registro,
            publico=a.publico,
            textos_amostras=textos,
            nomes_amostras=a.amostras,
        )
        _salvar_json(a.output, perfil)
        print(f"perfil salvo em {a.output}")
        return 0

    try:
        perfil = _ler_json(a.perfil)
    except (OSError, json.JSONDecodeError) as e:
        print(f"erro: não consegui ler perfil {a.perfil} ({e})", file=sys.stderr)
        return 1

    if a.cmd == "atualizar":
        est = perfil.setdefault("estilo", {})
        persp = perfil.setdefault("perspectiva", {})
        evo = perfil.setdefault("evolucao", {k: [] for k in NIVEIS})
        for campo, val in (
            ("registro", a.registro),
            ("publico", a.publico),
            ("ritmo", a.ritmo),
            ("humor", a.humor),
            ("vocabulario", a.vocabulario),
            ("aberturas_fechamentos", a.aberturas),
        ):
            if val is not None:
                est[campo] = val.strip()
        _adicionar_unico(persp.setdefault("teses", []), a.tese)
        _adicionar_unico(persp.setdefault("distincoes", []), a.distincao)
        _adicionar_unico(persp.setdefault("limites", []), a.limite)
        _adicionar_unico(est.setdefault("evitar", []), a.evitar)
        _adicionar_unico(evo.setdefault("regras_fixas", []), a.regra_fixa)
        _adicionar_unico(evo.setdefault("tendencias", []), a.tendencia)
        _adicionar_unico(evo.setdefault("observacoes", []), a.observacao)
        if a.meio:
            meios = perfil.setdefault("meios", {})
            for nome_meio, ajuste in a.meio:
                meios[nome_meio.strip()] = ajuste.strip()
        if a.recalcular_baseline:
            textos = _ler_textos(a.recalcular_baseline)
            if textos is None:
                return 1
            perfil["baseline"] = analyze.construir_baseline(textos, nomes=a.recalcular_baseline)
        perfil["atualizado_em"] = _agora_iso()
        _salvar_json(a.perfil, perfil)
        print(f"perfil atualizado: {a.perfil}")
        return 0

    if a.cmd == "promover":
        try:
            promover_traco(perfil, a.texto, a.para)
        except (ValueError, KeyError) as e:
            print(f"erro: {e}", file=sys.stderr)
            return 1
        _salvar_json(a.perfil, perfil)
        print(f"traço promovido para {MAPA_DESTINO[a.para]} em {a.perfil}")
        return 0

    if a.cmd == "prompt":
        print(renderizar_cartao(perfil, meio=a.meio))
        return 0

    if a.cmd == "comparar":
        base = perfil.get("baseline")
        if not isinstance(base, dict) or not base.get("metricas"):
            print("erro: perfil não possui baseline calculado (use --amostras ou --recalcular-baseline)", file=sys.stderr)
            return 1
        texto = analyze._ler_arquivo(a.rascunho)
        if texto is None:
            return 1
        comp = analyze.comparar_com_baseline(texto, base)
        if a.json:
            print(json.dumps(comp, ensure_ascii=False))
        else:
            if comp["aviso_amostra_curta"]:
                print("aviso: amostras do autor somam menos de 150 palavras; trate como sinal fraco")
            for k, vals in comp["comparacao"].items():
                print(f"{k}: rascunho={vals['rascunho']} baseline={vals['baseline']} delta={vals['delta']:+}")
        return 0

    return 1

if __name__ == "__main__":
    sys.exit(main())
