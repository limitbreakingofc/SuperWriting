#!/usr/bin/env python3
"""Valida graph.json, links locais e o índice gerado no SKILL.md.

Uso: validate_graph.py [--write-index]
Sem --write-index, falha se o índice estiver desatualizado.
"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import route

ROOT = pathlib.Path(__file__).resolve().parents[1]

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
    for lig in grafo.get("ligacoes", []):
        origem, tipo, destino = lig.get("origem"), lig.get("tipo"), lig.get("destino")
        if origem not in modulos:
            erros.append(f"ligação com origem desconhecida: {origem}")
        if tipo not in route.TIPOS:
            erros.append(f"tipo desconhecido: {tipo}")
        if lig.get("condicao") and lig["condicao"] not in condicoes:
            erros.append(f"condição desconhecida: {lig['condicao']}")
        if tipo in ("requer", "ativa_se", "ver_tambem") and destino not in modulos:
            erros.append(f"destino de módulo desconhecido: {destino}")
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
    # Links locais do núcleo e das referências.
    for arquivo in [ROOT / "SKILL.md"] + sorted((ROOT / "references").glob("*.md")):
        texto = arquivo.read_text(encoding="utf-8")
        for alvo in re.findall(r"\]\(([^)]+)\)", texto):
            if alvo.startswith(("http://", "https://", "#", "mailto:")):
                continue
            alvo = alvo.split("#")[0]
            if alvo and not (arquivo.parent / alvo).resolve().exists():
                erros.append(f"{arquivo.name}: link quebrado {alvo}")
    # Índice gerado equivale ao manifesto.
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    m = re.search(r"<!-- rotas:inicio.*?<!-- rotas:fim -->", skill, re.S)
    if not m:
        erros.append("SKILL.md sem bloco de rotas gerado")
    elif m.group(0) != route.indice_texto(grafo):
        erros.append("índice de rotas desatualizado; rode validate_graph.py --write-index")
    # Seções numeradas de nível 2 no SKILL.md precisam ser contínuas (1, 2, 3...).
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

def main():
    if "--write-index" in sys.argv:
        escrever_indice()
    try:
        erros = validar()
    except Exception as e:  # manifesto ilegível: mensagem clara, sem traceback
        print(f"erro: manifesto inválido ({e})", file=sys.stderr)
        return 1
    if erros:
        for erro in erros:
            print("erro:", erro, file=sys.stderr)
        return 1
    print("grafo válido: módulos, ligações, links e índice conferem")
    return 0

if __name__ == "__main__":
    sys.exit(main())
