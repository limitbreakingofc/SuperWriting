#!/usr/bin/env python3
"""Valida graph.json, spec Agent Skills, orçamento do SKILL.md, links e índice.

Uso: validate_graph.py [--write-index] [--budget] [--ci]
                       [--check-external-links] [--timeout SEGUNDOS]
Sem --write-index, falha se o índice estiver desatualizado.
Sem --check-external-links, nenhuma rede é acessada (padrão offline).
--ci imprime anotações no formato do GitHub Actions e mantém o código
de saída (0 válido, 1 inválido) para uso em pipeline.

Orçamento de rota: o graph.json declara teto de rota simples (uma
entrada, sem condição), teto de rota completa (uma entrada, maior
combinação realizável de condições, respeitando
condicoes_exclusivas) e justificativa medida. Rota canônica acima
do teto da classe reprova; teto folgado demais sobre a maior rota
medida da classe também reprova, para teto arbitrário não virar
enfeite.

Links em prosa: link para módulo que a rota de quem linka não garante
(fora do fecho de requer) precisa de marcador de custo no ponto do
link, "(+~N tokens est. fora da rota)", ou, havendo condição do
grafo, "(se CONDICAO; senão +~N tokens est. fora da rota)" com as
condições exatas da ligação ativa_se. Menção a módulo da skill irmã
precisa de "(fora da rota: +~N tokens est.)" com núcleo da irmã mais
módulo. Número do marcador fora da tolerância sobre o medido
reprova. Link garantido por requer dispensa marcador: já está na
rota orçada. maintenance.md fica fora desta regra por ser material
de manutenção, fora do uso diário.
"""
import pathlib, re, sys, urllib.error, urllib.request
import importlib.util

# A mesma implementação serve grafos distintos. Não reutilizar o "route"
# de outra skill já carregada no mesmo processo nem mudar sys.path.
ROOT = pathlib.Path(__file__).absolute().parents[1]
_spec = importlib.util.spec_from_file_location("route_local", ROOT / "scripts" / "route.py")
route = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(route)
MAX_SKILL_LINES = 500
MAX_SKILL_EST_TOKENS = 5000
MAX_DESC_CHARS = 1024
MAX_COMPAT_CHARS = 500
# Lista fechada de campos de topo da spec Agent Skills. Qualquer outro
# campo de topo reprova; dados livres vão dentro de metadata.
CAMPOS_FRONTMATTER = {"name", "description", "license", "compatibility",
                      "metadata", "allowed-tools"}
# Folga máxima do teto sobre a maior rota medida da classe: margem
# para edição pequena, sem deixar o teto virar número arbitrário.
FOLGA_TETO_MAX = 0.15
# Tolerância do número no marcador de custo sobre o tokens medido.
TOLERANCIA_MARCADOR = 0.15
IRMAS = {"super-writing": "super-writing-video",
         "super-writing-video": "super-writing"}
MARCADOR_CUSTO = re.compile(
    r"\s*\((?:se ([a-z0-9_]+(?: ou [a-z0-9_]+)*); senão )?"
    r"\+~(\d+) tokens est\. fora da rota\)")
MENCAO_CRUZADA = re.compile(
    r"`([a-z0-9-]+)` \(`(super-writing(?:-video)?)`"
    r"(?:, fora da rota: \+~(\d+) tokens est\.)?\)")

def _extrair_frontmatter(texto):
    m = re.match(r"^---\n(.*?)\n---\n", texto, re.S)
    if not m:
        return None
    campos = {}
    for linha in m.group(1).splitlines():
        if re.match(r"^[a-zA-Z0-9_-]+:", linha):
            k, _, v = linha.partition(":")
            campos[k.strip()] = v.strip().strip('"').strip("'")
    return campos

def _validar_frontmatter(texto, pasta=None):
    """Regras da spec Agent Skills sobre o frontmatter do SKILL.md."""
    pasta = pasta if pasta is not None else ROOT.name
    m = re.match(r"^---\n(.*?)\n---\n", texto, re.S)
    if not m:
        return ["SKILL.md sem frontmatter YAML válido"]
    erros = []
    vistos = []
    for linha in m.group(1).splitlines():
        if re.match(r"^[a-zA-Z0-9_-]+:", linha):
            vistos.append(linha.partition(":")[0].strip())
    for campo in vistos:
        if campo not in CAMPOS_FRONTMATTER:
            erros.append(f"SKILL.md campo de frontmatter fora da spec Agent Skills: {campo!r} "
                         f"(permitidos: {', '.join(sorted(CAMPOS_FRONTMATTER))})")
        if vistos.count(campo) > 1:
            erros.append(f"SKILL.md campo de frontmatter duplicado: {campo!r}")
    fm = _extrair_frontmatter(texto) or {}
    nome = fm.get("name", "")
    desc = fm.get("description", "")
    if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?", nome):
        erros.append(f"SKILL.md name fora da spec Agent Skills: {nome!r}")
    if "--" in nome:
        erros.append(f"SKILL.md name com hífen consecutivo: {nome!r}")
    if nome and nome != pasta:
        erros.append(f"SKILL.md name {nome!r} diferente do nome da pasta {pasta!r}")
    if not desc or len(desc) > MAX_DESC_CHARS:
        erros.append(f"SKILL.md description ausente ou acima de {MAX_DESC_CHARS} chars ({len(desc)})")
    if "license" in fm:
        if not fm["license"]:
            erros.append("SKILL.md license vazio")
        elif not (ROOT / "LICENSE").exists():
            erros.append("SKILL.md declara license mas falta o arquivo LICENSE na skill")
    if len(fm.get("compatibility", "")) > MAX_COMPAT_CHARS:
        erros.append(f"SKILL.md compatibility acima de {MAX_COMPAT_CHARS} chars")
    return erros

def _checar_link_externo(url, timeout=10):
    """None se o link responde; mensagem de erro caso contrário.

    HEAD primeiro; servidor que recusa HEAD (405/501) recebe GET.
    Só é chamado com --check-external-links: o padrão não usa rede.
    """
    cabecalhos = {"User-Agent": "superwriting-validate-graph/1.0"}
    for metodo in ("HEAD", "GET"):
        pedido = urllib.request.Request(url, method=metodo, headers=cabecalhos)
        try:
            with urllib.request.urlopen(pedido, timeout=timeout) as resposta:
                if resposta.status >= 400:
                    return f"HTTP {resposta.status}"
                return None
        except urllib.error.HTTPError as e:
            if metodo == "HEAD" and e.code in (405, 501):
                continue
            return f"HTTP {e.code}"
        except Exception as e:  # DNS, timeout, TLS: link não confirmado
            return f"sem resposta ({type(e).__name__}: {e})"
    return "sem resposta"

def _tokens_texto(texto):
    return round(len(texto) / route.CHARS_POR_TOKEN)

def _condicoes_de_maior_carga(grafo):
    """Cobrir a carga máxima sem enumerar subconjuntos independentes.

    Cada ativa_se só acrescenta módulos. Impede bloqueia ações, sem tirar
    arquivos da rota. Basta ligar todas as condições livres e ramificar
    onde há conflito. Cada solução válida fica contida em alguma candidata,
    inclusive com grupos exclusivos sobrepostos.
    """
    candidatas = {frozenset(grafo.get("condicoes", []))}
    for grupo in grafo.get("condicoes_exclusivas", []):
        if not isinstance(grupo, list):
            continue
        proximas = set()
        for ativas in candidatas:
            conflito = ativas.intersection(grupo)
            if len(conflito) < 2:
                proximas.add(ativas)
            else:
                proximas.update((ativas - conflito) | {c} for c in conflito)
        candidatas = proximas
    return sorted(sorted(c) for c in candidatas)


def _erros_orcamento(grafo, tokens_modulo, tokens_nucleo):
    """Teto de rota declarado, medido e sem folga arbitrária."""
    orc = grafo.get("orcamento") or {}
    teto_simples = orc.get("teto_rota_simples_tokens_est")
    teto_completa = orc.get("teto_rota_completa_tokens_est")
    justificativa = orc.get("justificativa")
    if not (isinstance(teto_simples, int) and teto_simples > 0
            and isinstance(teto_completa, int) and teto_completa > 0
            and isinstance(justificativa, str) and len(justificativa) >= 20):
        return ["graph.json sem teto de rota válido: declare orcamento com "
                "teto_rota_simples_tokens_est, teto_rota_completa_tokens_est "
                "e justificativa medida"]
    erros = []
    if teto_completa < teto_simples:
        erros.append(f"teto de rota completa ({teto_completa}) menor que o de "
                     f"rota simples ({teto_simples})")
    combinacoes = _condicoes_de_maior_carga(grafo)
    maiores = {"simples": (0, None), "completa": (0, None)}
    for entrada in grafo.get("entradas", {}):
        for classe, lista_conds in (("simples", [[]]),
                                    ("completa", combinacoes)):
            for conds in lista_conds:
                try:
                    resultado = route.resolver(grafo, [entrada], conds)
                except ValueError:
                    continue  # grafo quebrado já reprova nas outras regras
                total = tokens_nucleo + sum(
                    tokens_modulo.get(m, 0) for m in resultado["modulos"])
                if total > maiores[classe][0]:
                    maiores[classe] = (total, entrada)
                teto = teto_simples if classe == "simples" else teto_completa
                if total > teto:
                    erros.append(
                        f"rota {classe} {entrada} {sorted(conds)} ~{total} "
                        f"tokens est. acima do teto de rota {classe} "
                        f"({teto}); reduza a carga ou recalibre o teto com "
                        f"nova medição e justificativa")
                    break
    for classe, teto in (("simples", teto_simples),
                         ("completa", teto_completa)):
        maior, entrada = maiores[classe]
        if maior and teto > maior * (1 + FOLGA_TETO_MAX):
            erros.append(
                f"teto de rota {classe} ({teto}) folgado demais sobre a "
                f"maior rota {classe} medida (~{maior}, {entrada}); teto "
                f"sem medição não barra nada, recalibre para no máximo "
                f"{round(FOLGA_TETO_MAX * 100)}% acima do medido")
    return erros

def _erros_modo_direto(grafo, root=None):
    root = root if root is not None else ROOT
    """Declaração de leitura direta confere com a decisão calculada.

    O índice do SKILL.md marca "(leitura direta)" a partir da
    declaração no grafo; a decisão de route.indice_secoes é calculada
    dos arquivos. Divergência reprova nos dois sentidos, para a marca
    não envelhecer quando módulo cresce ou encolhe.
    """
    erros = []
    for mid, dados in grafo.get("modulos", {}).items():
        try:
            modulo = route.indice_secoes(
                {"modulos": [mid], "bloqueios": [], "verificacoes": []},
                grafo, root=root)["modulos"][0]
        except (OSError, KeyError):
            continue  # arquivo ausente já reprova nas outras regras
        declarado = bool(dados.get("leitura_integral")
                         or dados.get("leitura_direta"))
        calculado = modulo["modo_leitura"] == "direto"
        if calculado and not declarado:
            erros.append(
                f"{mid}: decisão calculada é leitura direta "
                f"({modulo['motivo_modo']}) mas graph.json não declara "
                f"leitura_direta; declare para o índice do SKILL.md marcar")
        elif declarado and not calculado:
            erros.append(
                f"{mid}: graph.json declara leitura direta/integral mas a "
                f"medição diz modo seções ({modulo['motivo_modo']}); remova "
                f"a declaração ou marque leitura_integral com motivo real")
    return erros

def _fecho_requer(grafo, origem):
    fecho, fila = set(), [origem]
    while fila:
        atual = fila.pop()
        for lig in grafo.get("ligacoes", []):
            if lig.get("origem") == atual and lig.get("tipo") == "requer":
                destino = lig.get("destino")
                if destino not in fecho:
                    fecho.add(destino)
                    fila.append(destino)
    return fecho

def _numero_marcador_ok(numero, medido):
    return abs(numero - medido) <= max(25, TOLERANCIA_MARCADOR * medido)

def _erros_mencoes_cruzadas(texto, onde, nome_skill, irma):
    """Menção a módulo da skill irmã sem custo explícito reprova."""
    erros = []
    for m in MENCAO_CRUZADA.finditer(texto):
        modulo, skill, numero = m.group(1), m.group(2), m.group(3)
        if skill == nome_skill:
            continue
        if numero is None:
            erros.append(
                f"{onde}: menção a `{modulo}` (`{skill}`) fora da rota sem "
                f"aviso de custo; acrescente (fora da rota: +~N tokens est.) "
                f"com núcleo da outra skill mais o módulo")
            continue
        if irma and skill == irma.get("nome"):
            if modulo not in irma.get("tokens_modulo", {}):
                erros.append(
                    f"{onde}: menção a módulo inexistente na skill irmã: "
                    f"`{modulo}` (`{skill}`)")
            else:
                medido = (irma["tokens_nucleo"]
                          + irma["tokens_modulo"][modulo])
                if not _numero_marcador_ok(int(numero), medido):
                    erros.append(
                        f"{onde}: custo de `{modulo}` (`{skill}`) desatualizado: "
                        f"marcador +~{numero}, medido ~{medido} tokens est. "
                        f"(núcleo da irmã + módulo)")
    return erros

def _corpo_skill(texto):
    """SKILL.md sem frontmatter e sem o bloco gerado de rotas."""
    corpo = re.sub(r"^---\n.*?\n---\n", "", texto, count=1, flags=re.S)
    return re.sub(r"<!-- rotas:inicio.*?<!-- rotas:fim -->", "", corpo,
                  flags=re.S)

def _erros_custo_links(textos_refs, skill_texto, grafo, tokens_modulo,
                       nome_skill, irma=None):
    """Link em prosa para módulo fora da rota exige aviso de custo.

    textos_refs: {modulo: texto} das referências a conferir (quem
    chama exclui maintenance.md). Link garantido pelo fecho de requer
    de quem linka dispensa marcador; os demais precisam do marcador
    com as condições exatas da ligação ativa_se, quando houver, e
    número dentro da tolerância do medido. No corpo do SKILL.md,
    link para módulo e menção à skill irmã seguem a mesma regra.
    """
    erros = []
    modulos = grafo.get("modulos", {})
    conds_ativa = {}
    for lig in grafo.get("ligacoes", []):
        if lig.get("tipo") == "ativa_se":
            conds_ativa.setdefault((lig["origem"], lig["destino"]),
                                   set()).add(lig.get("condicao"))
    for origem, texto in textos_refs.items():
        garantidos = _fecho_requer(grafo, origem)
        for m in re.finditer(r"\]\(([a-z0-9-]+)\.md\)", texto):
            destino = m.group(1)
            if destino not in modulos or destino == origem:
                continue
            if destino in garantidos:
                continue
            marcador = MARCADOR_CUSTO.match(texto, m.end())
            if not marcador:
                erros.append(
                    f"{origem}.md: link em prosa para {destino}.md fora da "
                    f"rota sem aviso de custo; acrescente marcador "
                    f"(+~N tokens est. fora da rota) ou a condição do grafo")
                continue
            conds_marcador = (set(marcador.group(1).split(" ou "))
                              if marcador.group(1) else set())
            conds_esperadas = conds_ativa.get((origem, destino), set())
            if conds_marcador != conds_esperadas:
                erros.append(
                    f"{origem}.md: marcador do link para {destino}.md com "
                    f"condições {sorted(conds_marcador)} diferentes das do "
                    f"grafo {sorted(conds_esperadas)}")
            medido = tokens_modulo.get(destino, 0)
            if not _numero_marcador_ok(int(marcador.group(2)), medido):
                erros.append(
                    f"{origem}.md: custo do link para {destino}.md "
                    f"desatualizado: marcador +~{marcador.group(2)}, "
                    f"medido ~{medido} tokens est.")
        erros.extend(_erros_mencoes_cruzadas(
            texto, f"{origem}.md", nome_skill, irma))
    corpo = _corpo_skill(skill_texto)
    for m in re.finditer(r"\]\(references/([a-z0-9-]+)\.md\)", corpo):
        destino = m.group(1)
        if destino not in modulos:
            continue
        marcador = MARCADOR_CUSTO.match(corpo, m.end())
        if not marcador or marcador.group(1):
            erros.append(
                f"SKILL.md: link em prosa para references/{destino}.md fora "
                f"da rota sem aviso de custo; cite o módulo pelo id ou "
                f"acrescente marcador (+~N tokens est. fora da rota)")
        elif not _numero_marcador_ok(int(marcador.group(2)),
                                      tokens_modulo.get(destino, 0)):
            erros.append(
                f"SKILL.md: custo do link para references/{destino}.md "
                f"desatualizado: marcador +~{marcador.group(2)}, medido "
                f"~{tokens_modulo.get(destino, 0)} tokens est.")
    erros.extend(_erros_mencoes_cruzadas(corpo, "SKILL.md", nome_skill, irma))
    nome_irma = IRMAS.get(nome_skill)
    if nome_irma:
        for linha in corpo.splitlines():
            if nome_irma in linha and "fora da rota" not in linha:
                erros.append(
                    f"SKILL.md: menção à skill irmã {nome_irma} sem aviso de "
                    f"custo fora da rota na mesma linha: {linha.strip()[:80]}")
    return erros

def _info_irma():
    """Núcleo e módulos da skill irmã ao lado, ou None se ausente."""
    nome = IRMAS.get(ROOT.name)
    pasta = ROOT.parent / nome if nome else None
    if not pasta or not (pasta / "SKILL.md").exists() \
            or not (pasta / "graph.json").exists():
        return None
    try:
        grafo_irma = route.carregar(pasta / "graph.json")
        return {
            "nome": nome,
            "tokens_nucleo": _tokens_texto(
                (pasta / "SKILL.md").read_text(encoding="utf-8")),
            "tokens_modulo": {
                mid: _tokens_texto((pasta / d["caminho"]).read_text(
                    encoding="utf-8"))
                for mid, d in grafo_irma.get("modulos", {}).items()},
        }
    except (OSError, ValueError, KeyError):
        return None

def _erros_modos_editoriais(grafo):
    """Modos editoriais, quando declarados, íntegros e sem afrouxar fato.

    Skill sem modos declarados não reprova aqui (a irmã de vídeo não
    tem); declarando um, declara os dois, com trava de fato dura nos
    dois, padrão para toda entrada e gênero mapeado só para modo
    válido. Modo que afrouxa fato é o defeito que esta regra existe
    para pegar.
    """
    if "modos_editoriais" not in grafo:
        return []
    erros = []
    modos = grafo.get("modos_editoriais") or {}
    for nome in route.MODOS_EDITORIAIS:
        dados = modos.get(nome)
        if not isinstance(dados, dict):
            erros.append(f"modo editorial ausente: {nome}")
            continue
        if dados.get("trava_fato") != "dura":
            erros.append(f"modo {nome} sem trava_fato dura")
        for campo in ("trava_forma", "voz", "correcao_estilo", "verificacao"):
            if not dados.get(campo):
                erros.append(f"modo {nome} sem {campo}")
    for nome in modos:
        if nome not in route.MODOS_EDITORIAIS:
            erros.append(f"modo editorial desconhecido: {nome}")
    por_entrada = grafo.get("modo_por_entrada") or {}
    for entrada in grafo.get("entradas", {}):
        if por_entrada.get(entrada) not in route.MODOS_EDITORIAIS:
            erros.append(f"entrada {entrada} sem modo editorial padrão válido")
    for entrada in por_entrada:
        if entrada not in grafo.get("entradas", {}):
            erros.append(f"modo_por_entrada com entrada desconhecida: {entrada}")
    for genero, nome in (grafo.get("modo_por_genero") or {}).items():
        if nome not in route.MODOS_EDITORIAIS:
            erros.append(f"gênero {genero} mapeado para modo inválido: {nome}")
    return erros

def validar(grafo=None, check_external_links=False, timeout=10):
    grafo = grafo if grafo is not None else route.carregar()
    erros = []
    erros.extend(_erros_modos_editoriais(grafo))
    modulos = grafo.get("modulos", {})
    for mid, dados in modulos.items():
        caminho = dados.get("caminho", "")
        if caminho != f"references/{mid}.md":
            erros.append(f"{mid}: caminho fora da convenção: {caminho}")
        if not (ROOT / caminho).exists():
            erros.append(f"{mid}: arquivo ausente: {caminho}")
        if not dados.get("finalidade") or not dados.get("quando"):
            erros.append(f"{mid}: finalidade/quando ausentes")
    em_disco = {p.stem for p in (ROOT / "references").glob("*.md")}
    for mid in sorted(em_disco - set(modulos)):
        erros.append(f"referência fora do grafo: {mid}")
    for entrada, mods in grafo.get("entradas", {}).items():
        for m in mods:
            if m not in modulos:
                erros.append(f"entrada {entrada}: módulo desconhecido {m}")
    condicoes = set(grafo.get("condicoes", []))
    requer = {}
    ligacoes_mod = set()
    for lig in grafo.get("ligacoes", []):
        origem, tipo, destino = lig.get("origem"), lig.get("tipo"), lig.get("destino")
        if origem not in modulos:
            erros.append(f"ligação com origem desconhecida: {origem}")
        if tipo not in route.TIPOS:
            erros.append(f"tipo desconhecido: {tipo}")
        if lig.get("condicao") and lig["condicao"] not in condicoes:
            erros.append(f"condição desconhecida: {lig['condicao']}")
        if tipo in ("requer", "ativa_se", "ver_tambem"):
            if destino not in modulos:
                erros.append(f"destino de módulo desconhecido: {destino}")
            else:
                ligacoes_mod.add((origem, destino))
        if tipo == "impede" and destino not in grafo.get("acoes", []):
            erros.append(f"ação impedida não cadastrada: {destino}")
        if tipo == "valida" and destino not in grafo.get("verificacoes", []):
            erros.append(f"verificação não cadastrada: {destino}")
        if tipo == "requer":
            requer.setdefault(origem, []).append(destino)

    # Ciclo entre dependências obrigatórias reprova; ida e volta em
    # ver_tambem/ativa_se é conhecimento, não dependência.
    estado = {}
    def visita(no, pilha):
        estado[no] = 1
        for prox in requer.get(no, []):
            if estado.get(prox) == 1:
                erros.append(f"ciclo de requer: {' -> '.join(pilha + [no, prox])}")
            elif estado.get(prox, 0) == 0:
                visita(prox, pilha + [no])
        estado[no] = 2
    for no in list(requer):
        if estado.get(no, 0) == 0:
            visita(no, [])

    # Detecção de módulos órfãos (inalcançáveis a partir das entradas via requer/ativa_se)
    # e condições declaradas sem nenhuma ligação ativa.
    alcancaveis = set()
    fila = [m for mods in grafo.get("entradas", {}).values() for m in mods if m in modulos]
    while fila:
        atual = fila.pop()
        if atual in alcancaveis:
            continue
        alcancaveis.add(atual)
        for lig in grafo.get("ligacoes", []):
            if lig.get("origem") == atual and lig.get("tipo") in ("requer", "ativa_se"):
                dest = lig.get("destino")
                if dest in modulos and dest not in alcancaveis:
                    fila.append(dest)
    for mid in sorted(set(modulos) - alcancaveis):
        erros.append(f"módulo órfão (inalcançável por entradas/requer/ativa_se): {mid}")

    condicoes_usadas = {lig["condicao"] for lig in grafo.get("ligacoes", []) if lig.get("condicao")}
    for cond in sorted(condicoes - condicoes_usadas):
        erros.append(f"condição declarada sem uso em ligações: {cond}")

    for grupo in grafo.get("condicoes_exclusivas", []):
        if not isinstance(grupo, list) or len(grupo) < 2:
            erros.append(f"grupo de condições exclusivas inválido: {grupo!r}")
            continue
        for cond in grupo:
            if cond not in condicoes:
                erros.append(
                    f"condição exclusiva desconhecida: {cond}")

    # Links locais, ausência de travessões, paridade links <-> graph.json e duplicatas exatas.
    instrucoes_vistas = {}
    links_externos = []
    for arquivo in [ROOT / "SKILL.md"] + sorted((ROOT / "references").glob("*.md")):
        texto = arquivo.read_text(encoding="utf-8")
        if "—" in texto:
            erros.append(f"{arquivo.name}: contém travessão (—); a prosa da skill não usa travessão")
        texto_sem_codigo = re.sub(
            r"```.*?```",
            lambda m: "\n" * m.group(0).count("\n"),
            texto,
            flags=re.S,
        )
        for linha in texto_sem_codigo.splitlines():
            m_inst = re.match(r"^\s*(?:[-*+]|\d+\.)\s+(.+)$", linha)
            if m_inst:
                norm = re.sub(r"\s+", " ", m_inst.group(1).strip().lower())
                if len(norm) >= 75:
                    if norm in instrucoes_vistas:
                        origem_dup = instrucoes_vistas[norm]
                        if origem_dup == arquivo.name:
                            erros.append(
                                f"instrução duplicada dentro de {arquivo.name}: {norm[:60]}..."
                            )
                        else:
                            erros.append(
                                f"instrução duplicada entre {origem_dup} e {arquivo.name}: {norm[:60]}..."
                            )
                    else:
                        instrucoes_vistas[norm] = arquivo.name
        for alvo in re.findall(r"\]\(([^)]+)\)", texto_sem_codigo):
            if alvo.startswith(("http://", "https://")):
                links_externos.append((arquivo.name, alvo.split()[0].strip("<>")))
                continue
            if alvo.startswith(("#", "mailto:")):
                continue
            alvo_limpo = alvo.split("#")[0]
            if alvo_limpo and not (arquivo.parent / alvo_limpo).resolve().exists():
                erros.append(f"{arquivo.name}: link quebrado {alvo_limpo}")
            if arquivo.parent.name == "references" and re.fullmatch(r"[a-z0-9-]+\.md", alvo_limpo):
                destino_id = alvo_limpo[:-3]
                if destino_id in modulos and destino_id != arquivo.stem:
                    if (arquivo.stem, destino_id) not in ligacoes_mod:
                        erros.append(f"{arquivo.name}: link para {destino_id}.md não registrado em graph.json")

    # Links externos só com flag explícita: validar sem rede é o padrão,
    # para CI comum e uso offline não dependerem de site de terceiro.
    if check_external_links:
        for arquivo_nome, url in links_externos:
            problema = _checar_link_externo(url, timeout=timeout)
            if problema:
                erros.append(f"{arquivo_nome}: link externo não confirmado {url} ({problema})")

    # Validações específicas do SKILL.md (spec Agent Skills, orçamento, seções e índice).
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    erros.extend(_validar_frontmatter(skill))

    # Teto de rota, declaração de leitura direta e custo de link em prosa.
    tokens_modulo = {}
    for mid, dados in modulos.items():
        caminho = ROOT / dados.get("caminho", "")
        if caminho.exists():
            tokens_modulo[mid] = _tokens_texto(
                caminho.read_text(encoding="utf-8"))
    erros.extend(_erros_orcamento(grafo, tokens_modulo, _tokens_texto(skill)))
    erros.extend(_erros_modo_direto(grafo))
    textos_refs = {p.stem: p.read_text(encoding="utf-8")
                   for p in sorted((ROOT / "references").glob("*.md"))
                   if p.name != "maintenance.md"}
    erros.extend(_erros_custo_links(textos_refs, skill, grafo, tokens_modulo,
                                    ROOT.name, irma=_info_irma()))

    linhas_skill = len(skill.splitlines())
    est_tokens = round(len(skill) / 3.8)
    if linhas_skill > MAX_SKILL_LINES:
        erros.append(f"SKILL.md excede teto de {MAX_SKILL_LINES} linhas ({linhas_skill})")
    if est_tokens > MAX_SKILL_EST_TOKENS:
        erros.append(f"SKILL.md excede orçamento recomendado de {MAX_SKILL_EST_TOKENS} tokens estimados (~{est_tokens})")

    m = re.search(r"<!-- rotas:inicio.*?<!-- rotas:fim -->", skill, re.S)
    if not m:
        erros.append("SKILL.md sem bloco de rotas gerado")
    elif m.group(0) != route.indice_texto(grafo):
        erros.append("índice de rotas desatualizado; rode validate_graph.py --write-index")

    secoes = [int(n) for n in re.findall(r"^## (\d+)\.", skill, re.M)]
    if secoes and secoes != list(range(1, len(secoes) + 1)):
        erros.append(f"SKILL.md com numeração de seções quebrada: {secoes}")
    return erros

def escrever_indice():
    grafo = route.carregar()
    caminho = ROOT / "SKILL.md"
    skill = caminho.read_text(encoding="utf-8")
    bloco = route.indice_texto(grafo)
    if re.search(r"<!-- rotas:inicio.*?<!-- rotas:fim -->", skill, re.S):
        skill = re.sub(r"<!-- rotas:inicio.*?<!-- rotas:fim -->", lambda _: bloco, skill, flags=re.S)
    else:
        skill = skill.rstrip() + "\n\n" + bloco + "\n"
    caminho.write_text(skill, encoding="utf-8")

def imprimir_orcamento():
    arquivos = [ROOT / "SKILL.md"] + sorted((ROOT / "references").glob("*.md"))
    total_tok = 0
    for arq in arquivos:
        txt = arq.read_text(encoding="utf-8")
        tok = round(len(txt) / 3.8)
        total_tok += tok
        rel = arq.relative_to(ROOT)
        print(f"{str(rel):34s} {len(txt.splitlines()):4d} linhas  {len(txt.split()):5d} palavras  ~{tok:5d} tokens")
    print(f"{'TOTAL':34s} {'':21s} ~{total_tok:5d} tokens")

def _anotacao_ci(nivel, mensagem):
    # Formato de anotação do GitHub Actions; % e quebras escapados.
    limpa = mensagem.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    return f"::{nivel} title=validate_graph ({ROOT.name})::{limpa}"

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    flags_validas = {"--ci", "--write-index", "--budget", "--check-external-links", "-h", "--help"}
    ci = False
    write_index = False
    budget = False
    check_ext = False
    timeout = 10.0
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg in ("-h", "--help"):
            print("Uso: validate_graph.py [--write-index] [--budget] [--ci] "
                  "[--check-external-links] [--timeout SEGUNDOS]\n"
                  "Valida grafo, rotas, tetos e índice da skill. "
                  "--write-index regenera o índice no SKILL.md; "
                  "--budget imprime o orçamento de tokens; --ci emite "
                  "anotações do GitHub Actions. Sem rede, exceto com "
                  "--check-external-links. Códigos de saída: 0 válido; "
                  "1 grafo reprovado; 2 argumento inválido. "
                  "Exemplo: python3 scripts/validate_graph.py --budget")
            return 0
        if arg == "--timeout":
            if i + 1 >= len(argv):
                print("erro: --timeout exige um número de segundos", file=sys.stderr)
                return 2
            try:
                timeout = float(argv[i + 1])
                if timeout <= 0:
                    raise ValueError("timeout <= 0")
            except ValueError:
                print("erro: --timeout exige um número positivo de segundos", file=sys.stderr)
                return 2
            i += 2
            continue
        if arg not in flags_validas:
            print(f"erro: argumento desconhecido: {arg}", file=sys.stderr)
            return 2
        if arg == "--ci":
            ci = True
        elif arg == "--write-index":
            write_index = True
        elif arg == "--budget":
            budget = True
        elif arg == "--check-external-links":
            check_ext = True
        i += 1
    if write_index:
        escrever_indice()
    if budget:
        imprimir_orcamento()
    try:
        erros = validar(check_external_links=check_ext, timeout=timeout)
    except Exception as e:  # manifesto ilegível: mensagem clara, sem traceback
        mensagem = f"manifesto inválido ({e})"
        print(_anotacao_ci("error", mensagem) if ci else f"erro: {mensagem}",
              file=sys.stderr)
        return 1
    if erros:
        for erro in erros:
            print(_anotacao_ci("error", erro) if ci else f"erro: {erro}",
                  file=sys.stderr)
        if ci:
            print(_anotacao_ci("error", f"{len(erros)} erro(s) em {ROOT.name}"))
        return 1
    ok = "grafo e arquitetura válidos: spec, teto de rota, leitura direta, módulos, duplicatas, ligações, custo de links e índice conferem"
    print(_anotacao_ci("notice", ok) if ci else ok)
    return 0

if __name__ == "__main__":
    sys.exit(main())
