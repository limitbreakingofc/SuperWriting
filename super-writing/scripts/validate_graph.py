#!/usr/bin/env python3
"""Valida graph.json, spec Agent Skills, orçamento do SKILL.md, links e índice.

Uso: validate_graph.py [--write-index]
Sem --write-index, falha se o índice estiver desatualizado.
"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import route

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAX_SKILL_LINES = 500
MAX_SKILL_EST_TOKENS = 5000
MAX_DESC_CHARS = 1024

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

def validar(grafo=None):
    grafo = grafo if grafo is not None else route.carregar()
    erros = []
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

    # Links locais, ausência de travessões, paridade links <-> graph.json e duplicatas exatas.
    instrucoes_vistas = {}
    for arquivo in [ROOT / "SKILL.md"] + sorted((ROOT / "references").glob("*.md")):
        texto = arquivo.read_text(encoding="utf-8")
        if "—" in texto:
            erros.append(f"{arquivo.name}: contém travessão (—), evitando priming de sinal de IA")
        for linha in texto.splitlines():
            m_inst = re.match(r"^\s*(?:[-*+]|\d+\.)\s+(.+)$", linha)
            if m_inst:
                norm = re.sub(r"\s+", " ", m_inst.group(1).strip().lower())
                if len(norm) >= 75:
                    if norm in instrucoes_vistas and instrucoes_vistas[norm] != arquivo.name:
                        erros.append(
                            f"instrução duplicada entre {instrucoes_vistas[norm]} e {arquivo.name}: {norm[:60]}..."
                        )
                    else:
                        instrucoes_vistas[norm] = arquivo.name
        for alvo in re.findall(r"\]\(([^)]+)\)", texto):
            if alvo.startswith(("http://", "https://", "#", "mailto:")):
                continue
            alvo_limpo = alvo.split("#")[0]
            if alvo_limpo and not (arquivo.parent / alvo_limpo).resolve().exists():
                erros.append(f"{arquivo.name}: link quebrado {alvo_limpo}")
            if arquivo.parent.name == "references" and re.fullmatch(r"[a-z0-9-]+\.md", alvo_limpo):
                destino_id = alvo_limpo[:-3]
                if destino_id in modulos and destino_id != arquivo.stem:
                    if (arquivo.stem, destino_id) not in ligacoes_mod:
                        erros.append(f"{arquivo.name}: link para {destino_id}.md não registrado em graph.json")

    # Validações específicas do SKILL.md (spec Agent Skills, orçamento, seções e índice).
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    fm = _extrair_frontmatter(skill)
    if not fm:
        erros.append("SKILL.md sem frontmatter YAML válido")
    else:
        nome = fm.get("name", "")
        desc = fm.get("description", "")
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", nome):
            erros.append(f"SKILL.md name fora da spec Agent Skills: {nome!r}")
        if not desc or len(desc) > MAX_DESC_CHARS:
            erros.append(f"SKILL.md description ausente ou acima de {MAX_DESC_CHARS} chars ({len(desc)})")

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
        skill = re.sub(r"<!-- rotas:inicio.*?<!-- rotas:fim -->", bloco, skill, flags=re.S)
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

def main():
    if "--write-index" in sys.argv:
        escrever_indice()
    if "--budget" in sys.argv:
        imprimir_orcamento()
    try:
        erros = validar()
    except Exception as e:  # manifesto ilegível: mensagem clara, sem traceback
        print(f"erro: manifesto inválido ({e})", file=sys.stderr)
        return 1
    if erros:
        for erro in erros:
            print("erro:", erro, file=sys.stderr)
        return 1
    print("grafo e arquitetura válidos: spec, orçamento, módulos, duplicatas, ligações, links e índice conferem")
    return 0

if __name__ == "__main__":
    sys.exit(main())
