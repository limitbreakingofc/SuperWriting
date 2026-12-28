#!/usr/bin/env python3
"""Resolve rotas de módulos da SuperWriting a partir de graph.json.

Uso: route.py ENTRADA [ENTRADA...] [--condicao NOME]...
              [--compact|--explain|--json] [--secoes] [--budget]
Sinais simples, sem texto privado: a entrada nomeia a operação e cada
condição marca um fato do pedido (narrado, comparar_formatos...).
Correção pontual é ajuste_local e não abre referência, mesmo que o
material se chame gancho. Manifesto ausente ou inválido: erro claro;
quem escreve usa o índice curto do SKILL.md e sinaliza a falha.

--secoes devolve, por módulo da rota, o índice de seções endereçáveis
(cabeçalho ## ou ###, slug, faixa de linhas, tokens estimados e "use
quando"), para ler só a faixa necessária em vez do arquivo inteiro.
Módulo ou seção com leitura integral marcada no graph.json
("leitura_integral": true no módulo, "secoes_integrais": [slug] para
seções) é onde a nuance manda e a leitura parcial não vale. Cada
módulo traz uma linha de contexto (título e consultar quando) para a
seção lida isolada não perder a pré-condição.

Prefixo estável: nenhuma saída carrega data, versão ou caminho
absoluto, e a ordem é determinística (rota na ordem de resolução,
seções na ordem do arquivo, desempate alfabético onde couber), para o
prefixo SKILL.md + arquivos da rota ser reutilizável em cache.
hash_prefixo resume esse prefixo em SHA-256 curto.
"""
import argparse, hashlib, json, pathlib, re, sys, unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[1]
TIPOS = {"requer", "ativa_se", "ver_tambem", "impede", "valida"}
CHARS_POR_TOKEN = 3.8

def carregar(caminho=None):
    caminho = pathlib.Path(caminho) if caminho else ROOT / "graph.json"
    return json.loads(caminho.read_text(encoding="utf-8"))

def resolver(grafo, entradas, condicoes=()):
    condicoes = set(condicoes)
    desconhecidas = condicoes - set(grafo.get("condicoes", []))
    if desconhecidas:
        raise ValueError(f"condição desconhecida: {sorted(desconhecidas)}")
    modulos, motivos, bloqueios, verificacoes = [], {}, [], []
    fila = []
    for entrada in entradas:
        if entrada not in grafo["entradas"]:
            raise ValueError(f"entrada desconhecida: {entrada}")
        for m in grafo["entradas"][entrada]:
            fila.append((m, f"entrada {entrada}"))
    ligacoes = grafo.get("ligacoes", [])
    while fila:
        modulo, motivo = fila.pop(0)
        if modulo in motivos:
            continue
        if modulo not in grafo["modulos"]:
            raise ValueError(f"módulo desconhecido: {modulo}")
        motivos[modulo] = motivo
        modulos.append(modulo)
        for lig in ligacoes:
            if lig["origem"] != modulo:
                continue
            tipo, destino = lig["tipo"], lig["destino"]
            cond = lig.get("condicao")
            if tipo == "requer":
                fila.append((destino, f"requerido por {modulo}"))
            elif tipo == "ativa_se" and cond in condicoes:
                fila.append((destino, f"condição {cond} a partir de {modulo}"))
            elif tipo == "impede" and (cond is None or cond in condicoes):
                if destino not in bloqueios:
                    bloqueios.append(destino)
            elif tipo == "valida":
                if destino not in verificacoes:
                    verificacoes.append(destino)
            # ver_tambem é navegação informativa, nunca leitura automática.
    excluidos = {m: "sem condição ativa nem dependência obrigatória"
                 for m in grafo["modulos"] if m not in motivos}
    return {"entradas": list(entradas), "condicoes": sorted(condicoes),
            "modulos": modulos,
            "arquivos": [grafo["modulos"][m]["caminho"] for m in modulos],
            "motivos": motivos, "excluidos": excluidos,
            "bloqueios": bloqueios, "verificacoes": verificacoes}

def compacto(resultado):
    """Saída de produção: arquivos, bloqueios e verificações, sem motivos."""
    linhas = list(resultado["arquivos"]) or ["(só o núcleo)"]
    linhas.append("bloqueios: " + (", ".join(resultado["bloqueios"]) or "nenhum"))
    linhas.append("verificações: " + (", ".join(resultado["verificacoes"]) or "nenhuma"))
    return "\n".join(linhas)

def _tokens_est(texto):
    return round(len(texto) / CHARS_POR_TOKEN)

def slugificar(titulo):
    """Slug estável de cabeçalho: sem acento, minúsculo, hífen entre palavras."""
    sem_acento = unicodedata.normalize("NFKD", titulo)
    ascii_txt = sem_acento.encode("ascii", "ignore").decode("ascii").lower()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_txt).strip("-")
    return slug or "secao"

def _use_quando(linhas, inicio, fim):
    """Primeira linha útil da seção, curta, como dica de quando usá-la."""
    txt = ""
    for linha in linhas[inicio - 1:fim]:
        candidata = linha.strip()
        if candidata and not candidata.startswith("#"):
            txt = candidata
            break
    if not txt:
        return ""
    txt = re.sub(r"^(?:[-*+]|\d+\.)\s+", "", txt)
    txt = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", txt).replace("**", "").replace("`", "")
    if len(txt) > 84:
        txt = txt[:84].rsplit(" ", 1)[0].rstrip(",;:") + "..."
    return txt

def secoes_de_texto(texto, arquivo=""):
    """Seções endereçáveis de um módulo: início (título e consultar
    quando) mais cada cabeçalho ## ou ### fora de bloco de código.

    As faixas são 1-based, inclusivas e particionam o arquivo sem
    sobreposição: a faixa seguinte começa logo depois da anterior.
    Slug repetido ganha sufixo -2, -3 na ordem do arquivo.
    """
    linhas = texto.splitlines()
    titulo_h1 = ""
    cabecalhos = []  # (linha, nivel, titulo)
    em_codigo = False
    for i, linha in enumerate(linhas, 1):
        if re.match(r"^\s*(```|~~~)", linha):
            em_codigo = not em_codigo
            continue
        if em_codigo:
            continue
        m1 = re.match(r"^#\s+(.*?)\s*#*\s*$", linha)
        if m1 and not titulo_h1:
            titulo_h1 = m1.group(1)
            continue
        m = re.match(r"^(#{2,3})\s+(.*?)\s*#*\s*$", linha)
        if m:
            cabecalhos.append((i, len(m.group(1)), m.group(2)))
    marcos = [(1, 1, titulo_h1 or "Início")] + cabecalhos
    secoes, vistos = [], {}
    for pos, (inicio, nivel, titulo) in enumerate(marcos):
        fim = marcos[pos + 1][0] - 1 if pos + 1 < len(marcos) else len(linhas)
        if fim < inicio:
            continue
        if nivel == 1 and not any(l.strip() for l in linhas[inicio - 1:fim]):
            continue
        base = "inicio" if nivel == 1 else slugificar(titulo)
        vistos[base] = vistos.get(base, 0) + 1
        slug = base if vistos[base] == 1 else f"{base}-{vistos[base]}"
        secoes.append({
            "arquivo": arquivo,
            "slug": slug,
            "titulo": titulo,
            "nivel": nivel,
            "linha_inicio": inicio,
            "linha_fim": fim,
            "tokens_est": _tokens_est("\n".join(linhas[inicio - 1:fim])),
            # Início não repete a dica: a linha de contexto do módulo já
            # traz título e consultar quando no índice.
            "use_quando": ("" if nivel == 1 else
                           _use_quando(linhas, inicio + 1, fim)),
            "leitura_integral": False,
        })
    return secoes

def indice_secoes(resultado, grafo=None, root=None):
    """Índice de seções dos módulos da rota, na ordem da rota.

    Leitura integral vem do graph.json: "leitura_integral": true marca
    o módulo inteiro; "secoes_integrais": [slug, ...] marca seções de
    um módulo que, no resto, admite leitura parcial.
    """
    root = pathlib.Path(root) if root else ROOT
    grafo = grafo if grafo is not None else carregar(root / "graph.json")
    modulos = []
    for mid in resultado["modulos"]:
        dados = grafo["modulos"][mid]
        caminho = dados["caminho"]
        texto = (root / caminho).read_text(encoding="utf-8")
        secoes = secoes_de_texto(texto, caminho)
        integral_modulo = bool(dados.get("leitura_integral"))
        integrais = set(dados.get("secoes_integrais", []))
        for secao in secoes:
            secao["leitura_integral"] = integral_modulo or secao["slug"] in integrais
        titulo = secoes[0]["titulo"] if secoes else dados.get("finalidade", mid)
        modulos.append({
            "modulo": mid,
            "arquivo": caminho,
            "contexto": f"{titulo} | consultar quando: {dados.get('quando', '')}",
            "leitura_integral": integral_modulo,
            "tokens_arquivo_est": _tokens_est(texto),
            "secoes": secoes,
        })
    return {"modulos": modulos,
            "bloqueios": list(resultado["bloqueios"]),
            "verificacoes": list(resultado["verificacoes"])}

def _bloco_modulo_texto(modulo):
    linhas = [f"{modulo['arquivo']} | {modulo['contexto']}"
              + (" | leitura integral: ler o arquivo inteiro"
                 if modulo["leitura_integral"] else "")]
    if modulo["leitura_integral"]:
        # Integral dispensa dica por seção; slug e faixa bastam para
        # navegar depois da leitura, sem inflar o índice.
        navegacao = ", ".join(
            f"{s['slug']} linhas {s['linha_inicio']}-{s['linha_fim']}"
            for s in modulo["secoes"])
        linhas.append(f"  seções: {navegacao}")
        return "\n".join(linhas)
    for secao in modulo["secoes"]:
        marca = (" [leitura integral]"
                 if secao["leitura_integral"] and not modulo["leitura_integral"]
                 else "")
        uso = f" use quando: {secao['use_quando']}" if secao["use_quando"] else ""
        linhas.append(
            f"  - {secao['slug']} (linhas {secao['linha_inicio']}-{secao['linha_fim']}, "
            f"~{secao['tokens_est']} tokens est.){uso}{marca}")
    return "\n".join(linhas)

def secoes_texto(indice):
    """Índice de seções em texto, sem nada volátil: só caminhos relativos."""
    linhas = [_bloco_modulo_texto(m) for m in indice["modulos"]] or ["(só o núcleo)"]
    linhas.append("bloqueios: " + (", ".join(indice["bloqueios"]) or "nenhum"))
    linhas.append("verificações: " + (", ".join(indice["verificacoes"]) or "nenhuma"))
    return "\n".join(linhas)

def _regras_modulo(grafo, mid, excluir_destinos=()):
    """Formata ligações diretas (requer, ativa_se agrupadas, impede, valida) de um módulo."""
    extras = []
    conds_por_dest = {}
    ordem_dest = []
    for lig in grafo.get("ligacoes", []):
        if lig["origem"] != mid:
            continue
        tipo, dest = lig["tipo"], lig["destino"]
        if tipo == "requer":
            if dest in excluir_destinos:
                continue
            caminho = grafo["modulos"][dest]["caminho"]
            item = f"requer [{caminho}]({caminho})"
            if item not in extras:
                extras.append(item)
        elif tipo == "ativa_se":
            if dest in excluir_destinos:
                continue
            if dest not in conds_por_dest:
                conds_por_dest[dest] = []
                ordem_dest.append(dest)
            if lig["condicao"] not in conds_por_dest[dest]:
                conds_por_dest[dest].append(lig["condicao"])
        elif tipo == "impede":
            cond = f" se {lig['condicao']}" if lig.get("condicao") else ""
            item = f"bloqueio{cond}: {dest}"
            if item not in extras:
                extras.append(item)
        elif tipo == "valida":
            item = f"verificação: {dest}"
            if item not in extras:
                extras.append(item)
    for dest in ordem_dest:
        caminho = grafo["modulos"][dest]["caminho"]
        cond_txt = " ou ".join(conds_por_dest[dest])
        extras.append(f"se {cond_txt}: [{caminho}]({caminho})")
    return extras

def indice_texto(grafo):
    """Índice fatorado e compacto de rotas para o SKILL.md, gerado do manifesto.

    Cada entrada lista seus módulos diretos, dependências e regras; módulos que
    também expandem ao serem abertos por outra rota aparecem uma única vez em
    'Expansões ao abrir módulo', evitando repetir as mesmas cláusulas em várias
    entradas sem perder o fecho transitivo.
    """
    linhas = [
        "<!-- rotas:inicio (gerado de graph.json; não editar à mão) -->",
        "Rotas (obrigatório primeiro; complemento só com a condição; reaplicar condições pelas expansões ao abrir cada módulo, sem repetir; bloqueio e verificação de módulo aberto valem):",
    ]
    destinos_indiretos = set()
    for lig in grafo.get("ligacoes", []):
        if lig["tipo"] in ("requer", "ativa_se"):
            destinos_indiretos.add(lig["destino"])

    for entrada, mods in grafo["entradas"].items():
        if not mods:
            linhas.append(f"- `{entrada}`: só o núcleo, nenhuma referência.")
            continue
        links = " + ".join(
            f"[{grafo['modulos'][m]['caminho']}]({grafo['modulos'][m]['caminho']})"
            for m in mods
        )
        extras = []
        for m in mods:
            for item in _regras_modulo(grafo, m, excluir_destinos=set(mods)):
                if item not in extras:
                    extras.append(item)
        linhas.append(f"- `{entrada}`: {links}" + ("; " + "; ".join(extras) if extras else "") + ".")

    expansoes = []
    for mid in grafo["modulos"]:
        if mid not in destinos_indiretos:
            continue
        regras = _regras_modulo(grafo, mid)
        if regras:
            expansoes.append(f"- ao abrir `{mid}`: " + "; ".join(regras) + ".")
    if expansoes:
        linhas.append("Expansões ao abrir módulo (reaplicar condições sem repetir):")
        linhas.extend(expansoes)

    linhas.append("<!-- rotas:fim -->")
    return "\n".join(linhas)

def orcamento_rota(resultado, grafo=None, root=None):
    """Mede tokens estimados (chars/3.8) carregados por uma rota vs biblioteca completa."""
    root = pathlib.Path(root) if root else ROOT
    grafo = grafo if grafo is not None else carregar(root / "graph.json")
    def _medir(caminho):
        txt = (root / caminho).read_text(encoding="utf-8")
        return {"arquivo": caminho, "linhas": len(txt.splitlines()),
                "palavras": len(txt.split()),
                "tokens_est": round(len(txt) / CHARS_POR_TOKEN)}
    nucleo = _medir("SKILL.md")
    carregados = [_medir(c) for c in resultado["arquivos"]]
    total_carregado = nucleo["tokens_est"] + sum(x["tokens_est"] for x in carregados)
    total_bib = nucleo["tokens_est"] + sum(
        _medir(d["caminho"])["tokens_est"] for d in grafo["modulos"].values()
    )
    economia_pct = round((1 - total_carregado / total_bib) * 100, 1) if total_bib else 0.0
    return {
        "nucleo": nucleo,
        "modulos_carregados": carregados,
        "tokens_carregados_est": total_carregado,
        "tokens_biblioteca_est": total_bib,
        "economia_pct": economia_pct,
    }

def orcamento_secoes(resultado, grafo=None, root=None, selecao=None):
    """Compara, na mesma rota, arquivo inteiro contra leitura por seção.

    Modo seções paga o índice do módulo (contexto + linhas de seção)
    mais as seções lidas. Sem seleção explícita, a premissa declarada
    é uma seção mediana por módulo sem leitura integral; módulo
    integral paga índice mais arquivo inteiro, sem ganho fingido.
    selecao: {modulo: [slug, ...]} mede exatamente as seções pedidas.
    """
    root = pathlib.Path(root) if root else ROOT
    grafo = grafo if grafo is not None else carregar(root / "graph.json")
    indice = indice_secoes(resultado, grafo, root)
    nucleo = _tokens_est((root / "SKILL.md").read_text(encoding="utf-8"))
    selecao = selecao or {}
    detalhes = []
    for modulo in indice["modulos"]:
        mid = modulo["modulo"]
        tokens_indice = _tokens_est(_bloco_modulo_texto(modulo))
        if mid in selecao:
            pedidas = set(selecao[mid])
            escolhidas = [s for s in modulo["secoes"] if s["slug"] in pedidas]
            faltam = sorted(pedidas - {s["slug"] for s in escolhidas})
            if faltam:
                raise ValueError(f"seção desconhecida em {mid}: {faltam}")
            slugs = [s["slug"] for s in escolhidas]
            tokens_secoes = sum(s["tokens_est"] for s in escolhidas)
        elif modulo["leitura_integral"]:
            slugs = ["(integral)"]
            tokens_secoes = modulo["tokens_arquivo_est"]
        else:
            candidatas = [s for s in modulo["secoes"] if s["nivel"] >= 2]
            if not candidatas:
                slugs = [s["slug"] for s in modulo["secoes"]]
                tokens_secoes = modulo["tokens_arquivo_est"]
            else:
                ordenadas = sorted(candidatas,
                                   key=lambda s: (s["tokens_est"],
                                                  s["linha_inicio"], s["slug"]))
                mediana = ordenadas[(len(ordenadas) - 1) // 2]
                slugs = [mediana["slug"]]
                tokens_secoes = mediana["tokens_est"]
        detalhes.append({
            "modulo": mid,
            "arquivo": modulo["arquivo"],
            "leitura_integral": modulo["leitura_integral"],
            "tokens_arquivo_est": modulo["tokens_arquivo_est"],
            "tokens_indice_est": tokens_indice,
            "secoes_escolhidas": slugs,
            "tokens_secoes_est": tokens_secoes,
            "tokens_modo_secoes_est": tokens_indice + tokens_secoes,
        })
    total_arquivo = nucleo + sum(d["tokens_arquivo_est"] for d in detalhes)
    total_secoes = nucleo + sum(d["tokens_modo_secoes_est"] for d in detalhes)
    ganho = total_arquivo - total_secoes
    return {
        "nucleo_tokens_est": nucleo,
        "modulos": detalhes,
        "tokens_arquivo_inteiro_est": total_arquivo,
        "tokens_modo_secoes_est": total_secoes,
        "ganho_tokens_est": ganho,
        "ganho_pct": round(ganho / total_arquivo * 100, 1) if total_arquivo else 0.0,
        "premissa": ("seleção explícita de seções" if selecao else
                     "índice do módulo + 1 seção mediana por módulo sem "
                     "leitura integral; módulo integral conta o arquivo inteiro"),
    }

def hash_prefixo(rota, root=None):
    """SHA-256 curto do prefixo da rota: SKILL.md + arquivos, em ordem.

    rota é o resultado de resolver() ou a lista de arquivos. Só muda
    se conteúdo ou ordem mudarem; caminho relativo entra no hash para
    dois arquivos de mesmo conteúdo não colidirem por troca de lugar.
    """
    root = pathlib.Path(root) if root else ROOT
    arquivos = rota["arquivos"] if isinstance(rota, dict) else list(rota)
    h = hashlib.sha256()
    for rel in ["SKILL.md", *arquivos]:
        h.update(rel.encode("utf-8"))
        h.update(b"\0")
        h.update((root / rel).read_bytes())
        h.update(b"\0")
    return h.hexdigest()[:16]

def main():
    ap = argparse.ArgumentParser(description="Resolve módulos da SuperWriting.")
    ap.add_argument("entradas", nargs="+")
    ap.add_argument("--condicao", action="append", default=[])
    ap.add_argument("--explain", action="store_true")
    ap.add_argument("--compact", action="store_true",
                    help="arquivos, bloqueios e verificações, sem motivos nem excluídos")
    ap.add_argument("--budget", action="store_true",
                    help="mostra orçamento estimado de tokens carregados pela rota")
    ap.add_argument("--secoes", action="store_true",
                    help="índice de seções por módulo (slug, linhas, tokens, "
                         "use quando); com --budget, compara arquivo inteiro "
                         "contra leitura por seção")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        grafo = carregar()
        resultado = resolver(grafo, a.entradas, a.condicao)
        extras = {}
        if a.json or a.budget or a.secoes:
            extras["hash_prefixo"] = hash_prefixo(resultado)
        if a.secoes:
            extras["secoes"] = indice_secoes(resultado, grafo)
        if a.budget:
            extras["orcamento"] = orcamento_rota(resultado, grafo)
            if a.secoes:
                extras["orcamento_secoes"] = orcamento_secoes(resultado, grafo)
    except (OSError, ValueError, KeyError) as e:
        print(f"erro: manifesto indisponível ou inválido ({e}); use o índice do SKILL.md",
              file=sys.stderr)
        return 1
    if a.budget:
        orc = extras["orcamento"]
        if a.json:
            print(json.dumps({**resultado, **extras},
                             ensure_ascii=False, indent=2))
        else:
            print(f"núcleo: {orc['nucleo']['tokens_est']} tokens est. ({orc['nucleo']['linhas']} linhas)")
            for item in orc["modulos_carregados"]:
                print(f"  + {item['arquivo']}: {item['tokens_est']} tokens est.")
            print(f"total carregado: ~{orc['tokens_carregados_est']} / ~{orc['tokens_biblioteca_est']} tokens est. "
                  f"(economia de {orc['economia_pct']}%)")
            if a.secoes:
                orc_sec = extras["orcamento_secoes"]
                for d in orc_sec["modulos"]:
                    marca = " [leitura integral]" if d["leitura_integral"] else ""
                    print(f"  seções {d['arquivo']}: arquivo ~{d['tokens_arquivo_est']}, "
                          f"índice ~{d['tokens_indice_est']} + "
                          f"{', '.join(d['secoes_escolhidas'])} "
                          f"~{d['tokens_secoes_est']} tokens est.{marca}")
                print(f"modo seções: ~{orc_sec['tokens_modo_secoes_est']} tokens est. "
                      f"(arquivo inteiro: ~{orc_sec['tokens_arquivo_inteiro_est']}; "
                      f"ganho de {orc_sec['ganho_tokens_est']}, {orc_sec['ganho_pct']}%)")
                print(f"premissa: {orc_sec['premissa']}")
            print(f"hash do prefixo: {extras['hash_prefixo']}")
    elif a.secoes:
        if a.json:
            print(json.dumps({**resultado, **extras},
                             ensure_ascii=False, indent=2))
        else:
            print(secoes_texto(extras["secoes"]))
    elif a.compact:
        print(compacto(resultado))
    elif a.json:
        print(json.dumps({**resultado, **extras}, ensure_ascii=False, indent=2))
    elif a.explain:
        print("tarefa:", ", ".join(resultado["entradas"]),
              "| condições:", ", ".join(resultado["condicoes"]) or "nenhuma")
        for m in resultado["modulos"]:
            print(f"  ler {m}: {resultado['motivos'][m]}")
        for m, motivo in resultado["excluidos"].items():
            print(f"  não ler {m}: {motivo}")
        print("bloqueios:", ", ".join(resultado["bloqueios"]) or "nenhum")
        print("verificações:", ", ".join(resultado["verificacoes"]) or "nenhuma")
    else:
        print("\n".join(resultado["arquivos"]) or "(só o núcleo)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
