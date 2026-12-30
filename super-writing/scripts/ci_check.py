#!/usr/bin/env python3
"""CI mínimo da skill: validate_graph + bateria de testes + sincronia de versão.

Uso: ci_check.py [--ci] [--check-external-links] [--with-sibling]
                 [--strict-version]
Roda offline por padrão (link externo só com a flag). Código de saída
0 só se todas as etapas obrigatórias passarem; --ci emite anotações no
formato do GitHub Actions. O workflow de verdade vive na raiz do
repositório que distribui as skills, não dentro desta pasta; o modelo
está em references/maintenance.md da skill de escrita.

Versão: entre as seis skills presentes, divergência de versão gera
aviso, não reprovação: uma skill pode avançar sozinha num patch.
--strict-version transforma o aviso em erro, para conferência de
lançamento conjunto. Sem a irmã ao lado, a checagem é pulada e isso
fica dito na saída.

A etapa validate_graph reprova, entre outras regras, rota canônica
acima do teto declarado no graph.json, teto folgado sem medição,
declaração de leitura direta divergente da decisão calculada e link
em prosa para módulo fora da rota sem marcador de custo.

Prefixo estável: os .md, .py e .json da skill precisam de LF
consistente, sem BOM e sem espaço final, e o hash do prefixo de cada
rota (SKILL.md + arquivos, via route.hash_prefixo) e a saída de
seções precisam ser idênticos entre duas execuções, sem caminho
absoluto. É a higiene que mantém o prefixo reutilizável em cache de
prompt; material em research/ fica fora por não entrar no prefixo
carregado. Qualquer desvio reprova.
"""
import importlib.util, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).absolute().parents[1]
TODAS_IRMAS = ("super-writing", "super-writing-video",
               "human-writing", "spoken-writing",
               "script-structure", "hook-writing")
EXTENSOES_HIGIENE = {".md", ".py", ".json"}
PASTAS_FORA_DO_PREFIXO = {"__pycache__", "research"}

def versao_de(pasta):
    """metadata.version do SKILL.md da pasta, ou None se não houver."""
    skill = pathlib.Path(pasta) / "SKILL.md"
    if not skill.exists():
        return None
    m = re.match(r"^---\n(.*?)\n---\n", skill.read_text(encoding="utf-8"), re.S)
    if not m:
        return None
    v = re.search(r"^\s+version:\s*[\"']?([^\"'\n]+)", m.group(1), re.M)
    return v.group(1).strip() if v else None

def aviso_versao(raiz=ROOT):
    """(nivel, mensagem): nivel ok, aviso ou pulado, sem forçar igualdade."""
    raiz = pathlib.Path(raiz)
    presentes = [nome for nome in TODAS_IRMAS
                 if nome != raiz.name and (raiz.parent / nome / "SKILL.md").exists()]
    if not presentes:
        return "pulado", "skill irmã não está ao lado; sincronia de versão não conferida"
    versoes = {raiz.name: versao_de(raiz)}
    for nome in presentes:
        versoes[nome] = versao_de(raiz.parent / nome)
    ausentes = [k for k, v in versoes.items() if v is None]
    if ausentes:
        detalhe = ", ".join(f"{k}={v}" for k, v in versoes.items())
        return "aviso", f"versão ausente no frontmatter ({detalhe})"
    unicas = set(versoes.values())
    if len(unicas) > 1:
        detalhe = ", ".join(f"{k} {v}" for k, v in versoes.items())
        return "aviso", (f"versões divergem: {detalhe}; "
                         "patch pode avançar sozinho, lançamento conjunto pede alinhar")
    return "ok", f"versões alinhadas em {next(iter(unicas))}"

def higiene_prefixo(pasta):
    """Erros de LF, BOM e espaço final nos .md/.py/.json da skill.

    Caminhos relativos e ordem alfabética: a própria mensagem de erro
    também não carrega nada volátil.
    """
    pasta = pathlib.Path(pasta)
    erros = []
    arquivos = sorted(
        (p for p in pasta.rglob("*")
         if p.is_file() and p.suffix in EXTENSOES_HIGIENE
         and not PASTAS_FORA_DO_PREFIXO.intersection(p.relative_to(pasta).parts)
         and not any(parte.startswith(".")
                     for parte in p.relative_to(pasta).parts)),
        key=lambda p: p.relative_to(pasta).as_posix())
    for arquivo in arquivos:
        rel = arquivo.relative_to(pasta).as_posix()
        dados = arquivo.read_bytes()
        if dados.startswith(b"\xef\xbb\xbf"):
            erros.append(f"{rel}: BOM no início do arquivo")
        if b"\r" in dados:
            erros.append(f"{rel}: quebra de linha CR/CRLF; usar LF")
        com_espaco = [i for i, linha in enumerate(dados.split(b"\n"), 1)
                      if linha.rstrip(b" \t") != linha]
        if com_espaco:
            mostradas = ", ".join(str(i) for i in com_espaco[:5])
            resto = f" e mais {len(com_espaco) - 5}" if len(com_espaco) > 5 else ""
            erros.append(f"{rel}: espaço final nas linhas {mostradas}{resto}")
    return erros

def _importar_route(pasta):
    """route.py da pasta conferida; sem ele, o route.py ao lado daqui."""
    candidato = pathlib.Path(pasta) / "scripts" / "route.py"
    if not candidato.exists():
        candidato = ROOT / "scripts" / "route.py"
    nome = "route_prefixo_" + re.sub(r"\W", "_", pathlib.Path(pasta).name)
    spec = importlib.util.spec_from_file_location(nome, candidato)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo

def verificar_prefixo(pasta):
    """Higiene mais hash e saída de seções estáveis entre duas execuções.

    Para cada entrada do graph.json, resolve a rota duas vezes e exige
    hash_prefixo, índice de seções em texto e em JSON idênticos, sem o
    caminho absoluto da pasta vazando para a saída. Divergência é
    conteúdo volátil no prefixo e reprova.
    """
    pasta = pathlib.Path(pasta)
    erros = higiene_prefixo(pasta)
    if not (pasta / "graph.json").exists():
        return erros
    try:
        route = _importar_route(pasta)
        grafo = json.loads((pasta / "graph.json").read_text(encoding="utf-8"))
        for entrada in sorted(grafo.get("entradas", {})):
            saidas = []
            for _ in range(2):
                resultado = route.resolver(grafo, [entrada])
                indice = route.indice_secoes(resultado, grafo, root=pasta)
                saidas.append((
                    route.hash_prefixo(resultado, root=pasta),
                    route.secoes_texto(indice),
                    json.dumps(indice, ensure_ascii=False, sort_keys=True),
                ))
            if saidas[0] != saidas[1]:
                erros.append(f"rota {entrada}: hash ou saída de seções "
                             "mudou entre execuções (prefixo volátil)")
            if str(pasta.resolve()) in saidas[0][1] + saidas[0][2]:
                erros.append(f"rota {entrada}: caminho absoluto na saída "
                             "de seções (prefixo volátil)")
            for modulo in indice["modulos"]:
                if modulo.get("modo_leitura") == "direto":
                    bloco = route._bloco_modulo_texto(modulo)
                    if "\n" in bloco or "use quando" in bloco:
                        erros.append(
                            f"rota {entrada}: módulo {modulo['modulo']} em "
                            "leitura direta emitiu índice de seções")
    except (OSError, ValueError, KeyError) as e:
        erros.append(f"prefixo não verificável: {e}")
    return erros

def _rodar(rotulo, comando, ci):
    print(f"== {rotulo}: {' '.join(comando)}", flush=True)
    resultado = subprocess.run(comando)
    if resultado.returncode != 0:
        mensagem = f"{rotulo} falhou (código {resultado.returncode}) em {ROOT.name}"
        print(f"::error title=ci_check ({ROOT.name})::{mensagem}" if ci
              else f"erro: {mensagem}", file=sys.stderr)
        return False
    return True

def etapas_de(pasta, ci, check_external_links):
    """Comandos de validação e testes de uma pasta de skill."""
    pasta = pathlib.Path(pasta)
    etapas = []
    script_grafo = pasta / "scripts" / "validate_graph.py"
    if script_grafo.exists():
        validar = [sys.executable, str(script_grafo)]
        if ci:
            validar.append("--ci")
        if check_external_links:
            validar.append("--check-external-links")
        etapas.append((f"validate_graph {pasta.name}", validar))
    etapas.append((f"testes {pasta.name}",
                   [sys.executable, "-m", "unittest", "discover",
                    "-s", str(pasta / "tests"), "-p", "test_*.py"]))
    return etapas

USO = """Uso: ci_check.py [--ci] [--check-external-links] [--with-sibling]
                 [--strict-version]
Valida o grafo (quando existir), roda a bateria de testes e confere higiene do prefixo.
Com --with-sibling e --strict-version, exige as seis skills.
Sem rede externa por padrão. Links externos só com --check-external-links.
Códigos de saída: 0 tudo passou; 1 alguma etapa reprovou;
2 argumento desconhecido. Exemplo: python3 scripts/ci_check.py"""

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if any(a in ("-h", "--help") for a in argv):
        print(USO)
        return 0
    validas = {"--ci", "--check-external-links", "--with-sibling",
               "--strict-version"}
    desconhecidas = [a for a in argv if a not in validas]
    if desconhecidas:
        print(f"erro: argumento desconhecido: {desconhecidas[0]}; "
              "rode com --help para ver as opções", file=sys.stderr)
        return 2
    ci = "--ci" in argv
    pastas = [ROOT]
    if "--with-sibling" in argv:
        irmas_presentes = [ROOT.parent / nome for nome in TODAS_IRMAS
                           if nome != ROOT.name and (ROOT.parent / nome / "SKILL.md").exists()]
        if irmas_presentes:
            pastas.extend(irmas_presentes)
        else:
            print("aviso: --with-sibling pedido, mas nenhuma skill irmã está ao lado")
    ok = True
    if "--strict-version" in argv and "--with-sibling" in argv:
        ausentes = sorted(set(TODAS_IRMAS) - {p.name for p in pastas})
        if ausentes:
            print("erro: distribuição incompleta, faltam " + ", ".join(ausentes),
                  file=sys.stderr)
            ok = False
    for pasta in pastas:
        for rotulo, comando in etapas_de(pasta, ci, "--check-external-links" in argv):
            ok = _rodar(rotulo, comando, ci) and ok
        print(f"== prefixo {pasta.name}: higiene LF/BOM/espaço final "
              "e hash estável por rota", flush=True)
        erros_prefixo = verificar_prefixo(pasta)
        for erro in erros_prefixo:
            mensagem = f"prefixo {pasta.name}: {erro}"
            print(f"::error title=ci_check ({pasta.name})::{mensagem}" if ci
                  else f"erro: {mensagem}", file=sys.stderr)
        ok = not erros_prefixo and ok
    nivel, mensagem = aviso_versao()
    if nivel == "aviso" and "--strict-version" in argv:
        print(f"::error title=ci_check ({ROOT.name})::{mensagem}" if ci
              else f"erro: {mensagem}", file=sys.stderr)
        ok = False
    elif nivel == "aviso":
        print(f"::warning title=ci_check ({ROOT.name})::{mensagem}" if ci
              else f"aviso: {mensagem}")
    else:
        print(f"versão: {mensagem}")
    print("ci_check OK" if ok else "ci_check FALHOU")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
