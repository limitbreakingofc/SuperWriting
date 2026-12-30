#!/usr/bin/env python3
"""Resolve rotas de módulos da SuperWriting a partir de graph.json.

Uso: route.py ENTRADA [ENTRADA...] [--condicao NOME]...
              [--modo precisao|autoral] [--genero NOME]
              [--compact|--explain|--json] [--secoes] [--budget]

Modo editorial é parâmetro, não cópia de regra: precisao e autoral
modulam as mesmas regras do núcleo. A trava de fato é dura nos dois;
o que muda é a trava de forma e o peso da voz. Escolha, nesta ordem:
--modo explícito, --genero (modo_por_genero do graph.json), padrão
da entrada (modo_por_entrada). Entradas com padrões opostos geram
modo misto: fato e ressalva em precisao, voz e posição em autoral.
Sinais simples, sem texto privado: a entrada nomeia a operação e cada
condição marca um fato do pedido (narrado, comparar_formatos...).
Correção pontual é ajuste_local e não abre referência, mesmo que o
material se chame gancho. Manifesto ausente ou inválido: erro claro;
quem escreve usa o índice curto do SKILL.md e sinaliza a falha.

--secoes decide, por módulo da rota, entre leitura direta do arquivo
e índice de seções endereçáveis (cabeçalho ## ou ###, slug, faixa de
linhas, tokens estimados e "use quando"). Leitura direta, com motivo
e sem índice, quando o módulo tem leitura integral marcada no
graph.json ("leitura_integral": true), quando não há seção
endereçável além do início, ou quando índice mais seção de
referência custa o arquivo ou mais: nesses casos o índice é custo
sem economia. Seção com leitura integral marcada
("secoes_integrais": [slug]) entra no orçamento pelos tokens reais
dela, nunca pela estimativa de seção mediana. Cada módulo em modo
seções traz uma linha de contexto (título e consultar quando) para a
seção lida isolada não perder a pré-condição.

--budget mede a rota contra os tetos declarados no graph.json
("orcamento": teto de rota simples, teto de rota completa e
justificativa medida) e avisa quando a rota estoura o teto da
classe dela ou quando rota completa passa do teto simples. Também
lista o custo fora da rota dos destinos ver_tambem alcançáveis a
partir dos módulos da rota: link em prosa não é leitura automática,
e abrir destino fora da rota soma o arquivo dele ao orçamento.

Prefixo estável: nenhuma saída carrega data, versão ou caminho
absoluto, e a ordem é determinística (rota na ordem de resolução,
seções na ordem do arquivo, desempate alfabético onde couber), para o
prefixo SKILL.md + arquivos da rota ser reutilizável em cache.
hash_prefixo resume esse prefixo em SHA-256 curto.
"""
from collections import defaultdict, deque
import argparse, hashlib, json, pathlib, re, sys, unicodedata

ROOT = pathlib.Path(__file__).absolute().parents[1]
TIPOS = {"requer", "ativa_se", "ver_tambem", "impede", "valida"}
MODOS_EDITORIAIS = ("precisao", "autoral")
CHARS_POR_TOKEN = 3.8

def carregar(caminho=None):
    caminho = pathlib.Path(caminho) if caminho else ROOT / "graph.json"
    return json.loads(caminho.read_text(encoding="utf-8"))

def _normalizar_genero(genero):
    sem = unicodedata.normalize("NFKD", str(genero or ""))
    sem = sem.encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "_", sem).strip("_")

def escolher_modo(grafo, entradas, modo=None, genero=None):
    """Modo editorial e origem da escolha, sem duplicar regra.

    Precedência: modo explícito > gênero conhecido > padrão da
    entrada. Gênero desconhecido não inventa modo: cai no padrão da
    entrada e a origem declara isso. Padrões opostos entre entradas
    viram "misto", com modulação combinada (fato de precisao, forma
    de autoral onde houver voz ou posição).
    """
    modos = grafo.get("modos_editoriais", {})
    if modo is not None:
        if modo not in MODOS_EDITORIAIS:
            raise ValueError(f"modo editorial desconhecido: {modo!r} "
                             f"(precisao ou autoral)")
        escolhido, origem = modo, "explícito"
    elif genero and _normalizar_genero(genero) in grafo.get("modo_por_genero", {}):
        escolhido = grafo["modo_por_genero"][_normalizar_genero(genero)]
        origem = f"gênero {_normalizar_genero(genero)}"
    else:
        padroes = {grafo.get("modo_por_entrada", {}).get(e) for e in entradas}
        padroes.discard(None)
        if len(padroes) == 1:
            escolhido = padroes.pop()
            origem = "padrão da rota" + (" (gênero sem mapa)" if genero else "")
        elif len(padroes) > 1:
            escolhido, origem = "misto", "rotas com padrões opostos"
        else:
            escolhido, origem = "precisao", "sem mapa no grafo; fato manda"
    if escolhido == "misto":
        p, a = modos.get("precisao", {}), modos.get("autoral", {})
        modulacao = {
            "trava_fato": "dura",
            "trava_forma": "precisao em dado, ressalva e instrução; "
                           "autoral em voz, ritmo e posição",
            "voz": a.get("voz", ""),
            "correcao_estilo": a.get("correcao_estilo", ""),
            "verificacao": p.get("verificacao", "") + "; " + a.get("verificacao", ""),
        }
    else:
        modulacao = dict(modos.get(escolhido, {}))
    return {"modo_editorial": escolhido, "modo_origem": origem,
            "genero": _normalizar_genero(genero) or None,
            "modulacao": modulacao}

def resolver(grafo, entradas, condicoes=(), modo=None, genero=None):
    entradas = list(entradas)
    condicoes = set(condicoes)
    if "modos_editoriais" not in grafo and (modo is not None or genero is not None):
        raise ValueError("este grafo não oferece modos editoriais")
    desconhecidas = condicoes - set(grafo.get("condicoes", []))
    if desconhecidas:
        raise ValueError(f"condição desconhecida: {sorted(desconhecidas)}")
    # Condições mutuamente exclusivas (texto_ptbr x texto_en) não
    # coexistem num pedido: juntas são erro de rota, não carga maior.
    for grupo in grafo.get("condicoes_exclusivas", []):
        presentes = [c for c in grupo if c in condicoes]
        if len(presentes) > 1:
            raise ValueError(
                f"condições mutuamente exclusivas juntas: {presentes}")
    modulos, motivos, bloqueios, verificacoes = [], {}, [], []
    fila = deque()
    for entrada in entradas:
        if entrada not in grafo["entradas"]:
            raise ValueError(f"entrada desconhecida: {entrada}")
        for m in grafo["entradas"][entrada]:
            fila.append((m, f"entrada {entrada}"))
    por_origem = defaultdict(list)
    for lig in grafo.get("ligacoes", []):
        por_origem[lig["origem"]].append(lig)
    while fila:
        modulo, motivo = fila.popleft()
        if modulo in motivos:
            continue
        if modulo not in grafo["modulos"]:
            raise ValueError(f"módulo desconhecido: {modulo}")
        motivos[modulo] = motivo
        modulos.append(modulo)
        for lig in por_origem[modulo]:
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
            **(escolher_modo(grafo, entradas, modo=modo, genero=genero)
               if "modos_editoriais" in grafo else {}),
            "modulos": modulos,
            "arquivos": [grafo["modulos"][m]["caminho"] for m in modulos],
            "motivos": motivos, "excluidos": excluidos,
            "bloqueios": bloqueios, "verificacoes": verificacoes}

def compacto(resultado):
    """Saída de produção: arquivos, bloqueios e verificações, sem motivos."""
    linhas = list(resultado["arquivos"]) or ["(só o núcleo)"]
    linhas.append("bloqueios: " + (", ".join(resultado["bloqueios"]) or "nenhum"))
    linhas.append("verificações: " + (", ".join(resultado["verificacoes"]) or "nenhuma"))
    if resultado.get("modo_editorial"):
        linhas.append(f"modo editorial: {resultado['modo_editorial']} "
                      f"({resultado.get('modo_origem', '')})")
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

def _secao_mediana(secoes):
    """Seção mediana entre as endereçáveis (nível >= 2), ou None."""
    candidatas = [s for s in secoes if s["nivel"] >= 2]
    if not candidatas:
        return None
    ordenadas = sorted(candidatas,
                       key=lambda s: (s["tokens_est"],
                                      s["linha_inicio"], s["slug"]))
    return ordenadas[(len(ordenadas) - 1) // 2]

def _bloco_indice_texto(modulo):
    """Índice completo de seções do módulo, como o modo seções pagaria."""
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

def _bloco_modulo_texto(modulo):
    """Bloco emitido para o módulo: índice, ou linha de leitura direta.

    Leitura direta não emite índice: só arquivo, motivo e custo do
    arquivo inteiro. É a linha que desliga o modo seções onde ele
    perde, em vez de cobrar o índice para depois mandar ler tudo.
    """
    if modulo.get("modo_leitura") == "direto":
        return (f"{modulo['arquivo']} | leitura direta ({modulo['motivo_modo']}): "
                f"arquivo inteiro ~{modulo['tokens_arquivo_est']} tokens est.")
    return _bloco_indice_texto(modulo)

def indice_secoes(resultado, grafo=None, root=None):
    """Decisão de leitura por módulo da rota, na ordem da rota.

    Leitura integral vem do graph.json: "leitura_integral": true marca
    o módulo inteiro; "secoes_integrais": [slug, ...] marca seções de
    um módulo que, no resto, admite leitura parcial.

    Modo por módulo ("modo_leitura", com "motivo_modo"): "direto"
    quando o módulo é integral, quando não há seção endereçável além
    do início, ou quando índice mais seção de referência custa o
    arquivo ou mais; "secoes" nos demais casos. A seção de referência
    é a maior entre a mediana endereçável e a soma real das seções
    integrais marcadas, para seção integral nunca ser orçada como
    mediana. "tokens_indice_est" é o índice hipotético completo;
    "tokens_bloco_est" é o bloco realmente emitido.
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
        tokens_arquivo = _tokens_est(texto)
        slugs_integrais = [s["slug"] for s in secoes
                           if s["slug"] in integrais]
        tokens_integrais = sum(s["tokens_est"] for s in secoes
                               if s["slug"] in integrais)
        mediana = _secao_mediana(secoes)
        tokens_mediana = mediana["tokens_est"] if mediana else 0
        referencia = max(tokens_mediana, tokens_integrais)
        modulo = {
            "modulo": mid,
            "arquivo": caminho,
            "contexto": f"{titulo} | consultar quando: {dados.get('quando', '')}",
            "leitura_integral": integral_modulo,
            "tokens_arquivo_est": tokens_arquivo,
            "secoes": secoes,
            "secoes_integrais": slugs_integrais,
            "tokens_secoes_integrais_est": tokens_integrais,
            "slug_secao_mediana": mediana["slug"] if mediana else None,
            "tokens_secao_mediana_est": tokens_mediana,
            "tokens_secao_referencia_est": referencia,
        }
        tokens_indice = _tokens_est(_bloco_indice_texto(modulo))
        modulo["tokens_indice_est"] = tokens_indice
        if integral_modulo:
            modulo["modo_leitura"] = "direto"
            modulo["motivo_modo"] = "leitura integral marcada; índice não economiza"
        elif mediana is None:
            modulo["modo_leitura"] = "direto"
            modulo["motivo_modo"] = "sem seção endereçável além do início"
        elif tokens_indice + referencia >= tokens_arquivo:
            modulo["modo_leitura"] = "direto"
            modulo["motivo_modo"] = (
                f"índice+referência (~{tokens_indice + referencia}) "
                f">= arquivo (~{tokens_arquivo})")
        else:
            modulo["modo_leitura"] = "secoes"
            modulo["motivo_modo"] = (
                f"índice+referência (~{tokens_indice + referencia}) "
                f"< arquivo (~{tokens_arquivo})")
        modulo["tokens_bloco_est"] = _tokens_est(_bloco_modulo_texto(modulo))
        modulos.append(modulo)
    return {"modulos": modulos,
            "rota_toda_direta": bool(modulos) and all(
                m["modo_leitura"] == "direto" for m in modulos),
            "bloqueios": list(resultado["bloqueios"]),
            "verificacoes": list(resultado["verificacoes"])}

def secoes_texto(indice):
    """Decisão de leitura em texto, sem nada volátil: só caminhos relativos."""
    linhas = []
    if indice.get("rota_toda_direta"):
        linhas.append("rota toda em leitura direta: ler os arquivos, "
                      "sem índice de seções")
    linhas.extend(_bloco_modulo_texto(m) for m in indice["modulos"])
    if not indice["modulos"]:
        linhas.append("(só o núcleo)")
    linhas.append("bloqueios: " + (", ".join(indice["bloqueios"]) or "nenhum"))
    linhas.append("verificações: " + (", ".join(indice["verificacoes"]) or "nenhuma"))
    return "\n".join(linhas)

def _link_modulo(grafo, mid):
    """Link do índice de rotas, com marca de leitura direta quando o
    grafo declara o módulo integral ou direto: quem lê o SKILL.md já
    sabe que ali não se roda --secoes nem se pede índice."""
    caminho = grafo["modulos"][mid]["caminho"]
    dados = grafo["modulos"][mid]
    marca = (" (leitura direta)"
             if dados.get("leitura_integral") or dados.get("leitura_direta")
             else "")
    return f"[{caminho}]({caminho}){marca}"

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
            item = f"requer {_link_modulo(grafo, dest)}"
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
        cond_txt = " ou ".join(conds_por_dest[dest])
        extras.append(f"se {cond_txt}: {_link_modulo(grafo, dest)}")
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
        links = " + ".join(_link_modulo(grafo, m) for m in mods)
        extras = []
        for m in mods:
            for item in _regras_modulo(grafo, m, excluir_destinos=set(mods)):
                if item not in extras:
                    extras.append(item)
        linhas.append(f"- `{entrada}`: {links}" + ("; " + "; ".join(extras) if extras else "") + ".")

    por_modo = {}
    for entrada in grafo["entradas"]:
        padrao = grafo.get("modo_por_entrada", {}).get(entrada)
        if padrao:
            por_modo.setdefault(padrao, []).append(entrada)
    if por_modo:
        partes = "; ".join(f"{m} em {', '.join(por_modo[m])}"
                           for m in MODOS_EDITORIAIS if m in por_modo)
        linhas.append(f"Modo editorial padrão: {partes}. Gênero conhecido "
                      "e pedido explícito sobrescrevem o padrão; rotas de "
                      "padrões opostos combinam fato em precisao com voz "
                      "em autoral.")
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

def tetos_do_grafo(grafo):
    """Tetos declarados no graph.json, ou (None, None) se ausentes.

    "orcamento": {"teto_rota_simples_tokens_est": int,
    "teto_rota_completa_tokens_est": int, "justificativa": str}.
    Quem valida presença, folga e justificativa é validate_graph.py;
    aqui o teto só vira aviso de orçamento, nunca bloqueio de leitura.
    """
    orc = grafo.get("orcamento") or {}
    simples = orc.get("teto_rota_simples_tokens_est")
    completa = orc.get("teto_rota_completa_tokens_est")
    return (simples if isinstance(simples, int) else None,
            completa if isinstance(completa, int) else None)

def classe_rota(resultado):
    """simples: uma entrada sem condição; completa: uma entrada com
    condições; combinada: mais de uma entrada."""
    if len(resultado.get("entradas", [])) > 1:
        return "combinada"
    return "completa" if resultado.get("condicoes") else "simples"

def orcamento_rota(resultado, grafo=None, root=None):
    """Mede tokens estimados (chars/3.8) carregados por uma rota vs biblioteca completa.

    Inclui o teto da classe da rota com aviso quando estoura, e o
    custo fora da rota dos destinos ver_tambem dos módulos carregados:
    navegação em prosa que, se seguida, soma o arquivo do destino sem
    passar pelo resolvedor.
    """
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
    tokens_modulo = {mid: _medir(d["caminho"])["tokens_est"]
                     for mid, d in grafo["modulos"].items()}
    total_bib = nucleo["tokens_est"] + sum(tokens_modulo.values())
    economia_pct = round((1 - total_carregado / total_bib) * 100, 1) if total_bib else 0.0
    teto_simples, teto_completa = tetos_do_grafo(grafo)
    classe = classe_rota(resultado)
    teto_aplicavel = teto_simples if classe == "simples" else teto_completa
    acima_simples = teto_simples is not None and total_carregado > teto_simples
    acima_teto = teto_aplicavel is not None and total_carregado > teto_aplicavel
    aviso = None
    if acima_teto:
        aviso = (f"AVISO: rota {classe} de ~{total_carregado} tokens est. acima do "
                 f"teto de {teto_aplicavel}; reduza entradas, condições ou módulos "
                 f"antes de ler, ou justifique a carga")
    elif classe != "simples" and acima_simples:
        aviso = (f"rota {classe} de ~{total_carregado} tokens est. acima do teto de "
                 f"rota simples ({teto_simples}), dentro do teto próprio "
                 f"({teto_completa}); confirme que cada entrada e condição é real")
    na_rota = set(resultado["modulos"])
    fora = {}
    for lig in grafo.get("ligacoes", []):
        if (lig["tipo"] == "ver_tambem" and lig["origem"] in na_rota
                and lig["destino"] not in na_rota
                and lig["destino"] in grafo["modulos"]):
            item = fora.setdefault(lig["destino"], {
                "destino": lig["destino"],
                "arquivo": grafo["modulos"][lig["destino"]]["caminho"],
                "tokens_est": tokens_modulo[lig["destino"]],
                "origens": [],
            })
            if lig["origem"] not in item["origens"]:
                item["origens"].append(lig["origem"])
    return {
        "nucleo": nucleo,
        "modulos_carregados": carregados,
        "tokens_carregados_est": total_carregado,
        "tokens_biblioteca_est": total_bib,
        "economia_pct": economia_pct,
        "classe_rota": classe,
        "teto_rota_simples_tokens_est": teto_simples,
        "teto_rota_completa_tokens_est": teto_completa,
        "teto_aplicavel_tokens_est": teto_aplicavel,
        "acima_do_teto_simples": acima_simples,
        "acima_do_teto": acima_teto,
        "aviso_teto": aviso,
        "fora_da_rota": [fora[d] for d in sorted(fora)],
    }

def orcamento_secoes(resultado, grafo=None, root=None, selecao=None):
    """Compara, na mesma rota, arquivo inteiro contra a leitura decidida.

    Por módulo, a decisão de indice_secoes manda: modo seções paga o
    índice mais a seção de referência (a maior entre a mediana
    endereçável e a soma real das seções integrais marcadas); leitura
    direta paga só a linha de decisão mais o arquivo inteiro, sem
    índice e sem ganho fingido. selecao: {modulo: [slug, ...]} mede
    exatamente as seções pedidas; seleção cujo índice mais seções
    alcança o arquivo vira leitura direta efetiva, com aviso, e
    seleção parcial em módulo de leitura direta é medida como pedida,
    também com aviso.
    """
    root = pathlib.Path(root) if root else ROOT
    grafo = grafo if grafo is not None else carregar(root / "graph.json")
    indice = indice_secoes(resultado, grafo, root)
    nucleo = _tokens_est((root / "SKILL.md").read_text(encoding="utf-8"))
    selecao = selecao or {}
    detalhes = []
    for modulo in indice["modulos"]:
        mid = modulo["modulo"]
        tokens_arquivo = modulo["tokens_arquivo_est"]
        aviso = ""
        if mid in selecao:
            pedidas = set(selecao[mid])
            escolhidas = [s for s in modulo["secoes"] if s["slug"] in pedidas]
            faltam = sorted(pedidas - {s["slug"] for s in escolhidas})
            if faltam:
                raise ValueError(f"seção desconhecida em {mid}: {faltam}")
            slugs = [s["slug"] for s in escolhidas]
            tokens_secoes = sum(s["tokens_est"] for s in escolhidas)
            tokens_bloco = modulo["tokens_indice_est"]
            modo_efetivo = "secoes"
            if modulo["modo_leitura"] == "direto":
                aviso = (f"seleção parcial em módulo de leitura direta "
                         f"({modulo['motivo_modo']}); medida como pedida, "
                         f"sem a garantia da leitura integral")
            if tokens_bloco + tokens_secoes >= tokens_arquivo:
                # Pedir seção até custar o arquivo é ler o arquivo:
                # a decisão efetiva desliga o índice também aqui.
                modo_efetivo = "direto"
                tokens_bloco = modulo["tokens_bloco_est"] \
                    if modulo["modo_leitura"] == "direto" else _tokens_est(
                        _bloco_modulo_texto({**modulo, "modo_leitura": "direto",
                                             "motivo_modo":
                                             "seleção pedida alcança o arquivo"}))
                tokens_secoes = tokens_arquivo
                slugs = ["(arquivo inteiro)"]
                aviso = ("seleção pedida com índice alcançaria o arquivo; "
                         "leitura direta efetiva")
        elif modulo["modo_leitura"] == "direto":
            modo_efetivo = "direto"
            tokens_bloco = modulo["tokens_bloco_est"]
            slugs = ["(arquivo inteiro)"]
            tokens_secoes = tokens_arquivo
        else:
            modo_efetivo = "secoes"
            tokens_bloco = modulo["tokens_bloco_est"]
            if (modulo["tokens_secoes_integrais_est"]
                    >= modulo["tokens_secao_mediana_est"]
                    and modulo["secoes_integrais"]):
                slugs = list(modulo["secoes_integrais"])
            else:
                slugs = [modulo["slug_secao_mediana"]]
            tokens_secoes = modulo["tokens_secao_referencia_est"]
        tokens_modo = tokens_bloco + tokens_secoes
        detalhes.append({
            "modulo": mid,
            "arquivo": modulo["arquivo"],
            "leitura_integral": modulo["leitura_integral"],
            "modo_leitura": modulo["modo_leitura"],
            "modo_efetivo": modo_efetivo,
            "motivo_modo": modulo["motivo_modo"],
            "aviso": aviso,
            "tokens_arquivo_est": tokens_arquivo,
            "tokens_indice_est": modulo["tokens_indice_est"],
            "tokens_bloco_est": tokens_bloco,
            "secoes_integrais": modulo["secoes_integrais"],
            "tokens_secoes_integrais_est":
                modulo["tokens_secoes_integrais_est"],
            "tokens_secao_mediana_est": modulo["tokens_secao_mediana_est"],
            "secoes_escolhidas": slugs,
            "tokens_secoes_est": tokens_secoes,
            "tokens_modo_secoes_est": tokens_modo,
            "ganho_modulo_est": tokens_arquivo - tokens_modo,
        })
    total_arquivo = nucleo + sum(d["tokens_arquivo_est"] for d in detalhes)
    total_secoes = nucleo + sum(d["tokens_modo_secoes_est"] for d in detalhes)
    ganho = total_arquivo - total_secoes
    return {
        "nucleo_tokens_est": nucleo,
        "modulos": detalhes,
        "rota_toda_direta": indice["rota_toda_direta"],
        "tokens_arquivo_inteiro_est": total_arquivo,
        "tokens_modo_secoes_est": total_secoes,
        "ganho_tokens_est": ganho,
        "ganho_pct": round(ganho / total_arquivo * 100, 1) if total_arquivo else 0.0,
        "premissa": ("seleção explícita de seções" if selecao else
                     "por módulo: modo seções paga índice + seção de "
                     "referência (maior entre mediana endereçável e soma "
                     "real das seções integrais); leitura direta paga a "
                     "linha de decisão + arquivo inteiro, sem índice"),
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
    ap.add_argument("--modo", choices=MODOS_EDITORIAIS,
                    help="só na escrita geral, modo explícito prevalece sobre gênero e rota")
    ap.add_argument("--genero",
                    help="só na escrita geral, gênero para escolher o modo pelo graph.json")
    ap.add_argument("--explain", action="store_true")
    ap.add_argument("--compact", action="store_true",
                    help="arquivos, bloqueios e verificações, sem motivos nem excluídos")
    ap.add_argument("--budget", action="store_true",
                    help="mostra orçamento estimado de tokens da rota, teto "
                         "da classe com aviso e custo fora da rota")
    ap.add_argument("--secoes", action="store_true",
                    help="decisão por módulo: leitura direta com motivo, ou "
                         "índice de seções (slug, linhas, tokens, use "
                         "quando); com --budget, compara arquivo inteiro "
                         "contra a leitura decidida")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        grafo = carregar()
        resultado = resolver(grafo, a.entradas, a.condicao,
                             modo=a.modo, genero=a.genero)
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
    if a.json:
        print(json.dumps({**resultado, **extras}, ensure_ascii=False, indent=2))
        return 0
    if a.compact:
        print(compacto(resultado))
    elif a.explain:
        detalhes = ["tarefa: " + ", ".join(resultado["entradas"]),
                    "condições: " + (", ".join(resultado["condicoes"]) or "nenhuma")]
        if "modo_editorial" in resultado:
            detalhes.append(f"modo editorial: {resultado['modo_editorial']} "
                            f"({resultado['modo_origem']})")
        print(" | ".join(detalhes))
        for m in resultado["modulos"]:
            print(f"  ler {m}: {resultado['motivos'][m]}")
        for m, motivo in resultado["excluidos"].items():
            print(f"  não ler {m}: {motivo}")
        print("bloqueios:", ", ".join(resultado["bloqueios"]) or "nenhum")
        print("verificações:", ", ".join(resultado["verificacoes"]) or "nenhuma")
    elif a.secoes and not a.budget:
        print(secoes_texto(extras["secoes"]))
    elif not a.budget:
        print("\n".join(resultado["arquivos"]) or "(só o núcleo)")
    if a.budget:
        orc = extras["orcamento"]
        if a.compact or a.explain:
            print(f"orçamento: ~{orc['tokens_carregados_est']} / ~{orc['tokens_biblioteca_est']} tokens est. "
                  f"(economia de {orc['economia_pct']}%)")
            if orc["aviso_teto"]:
                print(orc["aviso_teto"])
            print(f"hash do prefixo: {extras['hash_prefixo']}")
        else:
            print(f"núcleo: {orc['nucleo']['tokens_est']} tokens est. ({orc['nucleo']['linhas']} linhas)")
            for item in orc["modulos_carregados"]:
                print(f"  + {item['arquivo']}: {item['tokens_est']} tokens est.")
            print(f"total carregado: ~{orc['tokens_carregados_est']} / ~{orc['tokens_biblioteca_est']} tokens est. "
                  f"(economia de {orc['economia_pct']}%)")
            if orc["teto_aplicavel_tokens_est"] is not None:
                print(f"teto da rota {orc['classe_rota']}: "
                      f"{orc['teto_aplicavel_tokens_est']} tokens est. "
                      f"(simples {orc['teto_rota_simples_tokens_est']}, "
                      f"completa {orc['teto_rota_completa_tokens_est']})")
            if orc["aviso_teto"]:
                print(orc["aviso_teto"])
            for item in orc["fora_da_rota"]:
                print(f"  fora da rota (ver_tambem de "
                      f"{', '.join(item['origens'])}): {item['arquivo']} "
                      f"+~{item['tokens_est']} tokens est. se abrir")
            if a.secoes:
                orc_sec = extras["orcamento_secoes"]
                for d in orc_sec["modulos"]:
                    marca = " [leitura integral]" if d["leitura_integral"] else ""
                    print(f"  {d['modo_efetivo']} {d['arquivo']}: arquivo "
                          f"~{d['tokens_arquivo_est']}, bloco "
                          f"~{d['tokens_bloco_est']} + "
                          f"{', '.join(d['secoes_escolhidas'])} "
                          f"~{d['tokens_secoes_est']} tokens est.{marca} "
                          f"({d['motivo_modo']})")
                    if d["aviso"]:
                        print(f"    aviso: {d['aviso']}")
                print(f"modo seções: ~{orc_sec['tokens_modo_secoes_est']} tokens est. "
                      f"(arquivo inteiro: ~{orc_sec['tokens_arquivo_inteiro_est']}; "
                      f"ganho de {orc_sec['ganho_tokens_est']}, {orc_sec['ganho_pct']}%)")
                print(f"premissa: {orc_sec['premissa']}")
            print(f"hash do prefixo: {extras['hash_prefixo']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
