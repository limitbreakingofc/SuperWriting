#!/usr/bin/env python3
"""CI mínimo da skill: validate_graph + bateria de testes + sincronia de versão.

Uso: ci_check.py [--ci] [--check-external-links] [--with-sibling]
                 [--strict-version]
Roda offline por padrão (link externo só com a flag). Código de saída
0 só se todas as etapas obrigatórias passarem; --ci emite anotações no
formato do GitHub Actions. O workflow de verdade vive na raiz do
repositório que distribui as skills, não dentro desta pasta; o modelo
está em references/maintenance.md da skill de escrita.

Versão: quando a skill irmã está ao lado (super-writing e
super-writing-video na mesma pasta-mãe), divergência de versão gera
aviso, não reprovação: uma skill pode avançar sozinha num patch.
--strict-version transforma o aviso em erro, para conferência de
lançamento conjunto. Sem a irmã ao lado, a checagem é pulada e isso
fica dito na saída.
"""
import pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
IRMAS = {"super-writing": "super-writing-video",
         "super-writing-video": "super-writing"}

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
    irma_nome = IRMAS.get(raiz.name)
    if not irma_nome or not (raiz.parent / irma_nome / "SKILL.md").exists():
        return "pulado", "skill irmã não está ao lado; sincronia de versão não conferida"
    minha, dela = versao_de(raiz), versao_de(raiz.parent / irma_nome)
    if minha is None or dela is None:
        return "aviso", f"versão ausente no frontmatter ({raiz.name}={minha}, {irma_nome}={dela})"
    if minha != dela:
        return "aviso", (f"versões divergem: {raiz.name} {minha} e {irma_nome} {dela}; "
                         "patch pode avançar sozinho, lançamento conjunto pede alinhar")
    return "ok", f"versões alinhadas em {minha}"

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
    validar = [sys.executable, str(pasta / "scripts" / "validate_graph.py")]
    if ci:
        validar.append("--ci")
    if check_external_links:
        validar.append("--check-external-links")
    return [
        (f"validate_graph {pasta.name}", validar),
        (f"testes {pasta.name}",
         [sys.executable, "-m", "unittest", "discover",
          "-s", str(pasta / "tests"), "-p", "test_*.py"]),
    ]

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    ci = "--ci" in argv
    pastas = [ROOT]
    irma = ROOT.parent / IRMAS.get(ROOT.name, "")
    if "--with-sibling" in argv:
        if (irma / "SKILL.md").exists():
            pastas.append(irma)
        else:
            print("aviso: --with-sibling pedido, mas a skill irmã não está ao lado")
    ok = True
    for pasta in pastas:
        for rotulo, comando in etapas_de(pasta, ci, "--check-external-links" in argv):
            ok = _rodar(rotulo, comando, ci) and ok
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
