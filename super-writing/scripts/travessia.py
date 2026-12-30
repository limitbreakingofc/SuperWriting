#!/usr/bin/env python3
"""Registro local opt-in de travessia real, para poda por ablação futura.

Mede uso de verdade (rota escolhida, módulos/seções lidos, tokens
estimados, resultado) sem telemetria externa: nada sai da máquina, não há
rede e o padrão é DESLIGADO. Só grava com opt-in explícito de quem usa:

- variável de ambiente ``SUPERWRITING_TRAVESSIA=1`` (também true/sim/yes/on;
  qualquer outro valor, inclusive ausente, é desligado), ou
- arquivo de consentimento local existente (``travessia.py ativar`` cria,
  ``desativar`` remove), ou
- flag ``--ativar`` numa chamada de ``registrar`` (vale só para ela).

Destino: JSONL append-only fora da pasta da skill. Padrão:
``$XDG_DATA_HOME/superwriting/travessia.jsonl`` ou
``~/.local/share/superwriting/travessia.jsonl``; configurável com
``--arquivo`` ou ``SUPERWRITING_TRAVESSIA_ARQUIVO``. O arquivo de
consentimento padrão mora ao lado (``travessia.consent``), configurável com
``SUPERWRITING_TRAVESSIA_CONSENTIMENTO``.

Privacidade por construção: o esquema é uma allowlist fechada. Campos fora
dela (texto, conteúdo, prompt, nome, caso...) rejeitam o evento inteiro, e
identificadores (skill, rota, módulo, seção) só aceitam slug curto sem
espaço, então trecho de texto do usuário não entra nem disfarçado. O caso
só pode ser referenciado por ``caso_hash`` (hex), nunca pelo conteúdo.

Limitação honesta: isto não é telemetria automática. Só existe registro se
o agente/host chamar ``registrar`` ao fim de cada tarefa; sem essa chamada,
o resumo mede nada e módulo "nunca lido" pode ser só módulo nunca registrado.

Uso:
    travessia.py estado
    travessia.py ativar | desativar | apagar
    travessia.py registrar --rota escrever --modulo voice --tokens-est 900 \\
        --resultado aprovado
    echo '{"rota":"escrever","modulos":["voice"]}' | travessia.py registrar --stdin
    travessia.py resumo [--grafo graph.json]
    travessia.py exportar [--grafo graph.json] [--saida agregado.json]

Saída enxuta no espírito do contrato_saida (teto de caracteres/linhas,
omitidas contadas), implementada aqui para não acoplar os scripts.
Só biblioteca padrão, sem rede.
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import sys

ENV_LIGA = "SUPERWRITING_TRAVESSIA"
ENV_ARQUIVO = "SUPERWRITING_TRAVESSIA_ARQUIVO"
ENV_CONSENTIMENTO = "SUPERWRITING_TRAVESSIA_CONSENTIMENTO"
VALORES_LIGADO = {"1", "true", "sim", "yes", "on"}
RESULTADOS = ("aprovado", "reprovado", "pendente", "desconhecido")
CAMPOS = {"ts", "skill", "versao", "rota", "modulos", "secoes",
          "tokens_est", "resultado", "caso_hash"}
MAX_ITENS = 64
MAX_TOKENS = 10_000_000
MAX_CHARS_PADRAO = 1500
MAX_LINHAS_PADRAO = 30
# Slug curto sem espaço: identificador de skill/rota/módulo/seção, nunca texto.
_RE_IDENT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._#:/-]{0,79}$")
_RE_VERSAO = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._+-]{0,31}$")
_RE_HASH = re.compile(r"^[0-9a-fA-F]{8,64}$")


class ErroTravessia(ValueError):
    """Entrada inválida; a CLI devolve código 2 com a mensagem curta."""


# ---------------------------------------------------------------- caminhos

def _dir_dados(environ):
    base = environ.get("XDG_DATA_HOME") or os.path.join(
        environ.get("HOME") or str(pathlib.Path.home()), ".local", "share")
    return pathlib.Path(base) / "superwriting"


def caminho_padrao(environ=None):
    """Arquivo JSONL padrão: fora da skill, no diretório de dados do usuário."""
    environ = os.environ if environ is None else environ
    if environ.get(ENV_ARQUIVO):
        return pathlib.Path(environ[ENV_ARQUIVO]).expanduser()
    return _dir_dados(environ) / "travessia.jsonl"


def caminho_consentimento(environ=None):
    environ = os.environ if environ is None else environ
    if environ.get(ENV_CONSENTIMENTO):
        return pathlib.Path(environ[ENV_CONSENTIMENTO]).expanduser()
    return _dir_dados(environ) / "travessia.consent"


def estado(environ=None, ativar=False):
    """(ligado, fonte): fonte em 'flag', 'env', 'consentimento', 'nenhuma'."""
    environ = os.environ if environ is None else environ
    if ativar:
        return True, "flag"
    if str(environ.get(ENV_LIGA, "")).strip().lower() in VALORES_LIGADO:
        return True, "env"
    if caminho_consentimento(environ).is_file():
        return True, "consentimento"
    return False, "nenhuma"


# ------------------------------------------------------------------ esquema

def _ident(valor, campo):
    if not isinstance(valor, str) or not _RE_IDENT.match(valor):
        raise ErroTravessia(
            f"{campo} deve ser identificador curto sem espaço: {valor!r:.60}")
    return valor


def _lista_ident(valor, campo):
    if valor is None:
        return []
    if not isinstance(valor, list) or len(valor) > MAX_ITENS:
        raise ErroTravessia(f"{campo} deve ser lista de até {MAX_ITENS} itens")
    saida, vistas = [], set()
    for item in valor:
        item = _ident(item, campo)
        if item not in vistas:
            vistas.add(item)
            saida.append(item)
    return saida


def _skill_local():
    """Nome/versão da skill onde este script mora, se legíveis no SKILL.md."""
    try:
        texto = (pathlib.Path(__file__).absolute().parent.parent
                 / "SKILL.md").read_text(encoding="utf-8")[:2000]
    except OSError:
        return None, None
    nome = re.search(r"^name:\s*(\S+)\s*$", texto, re.M)
    versao = re.search(r'^\s+version:\s*"?([^"\s]+)"?\s*$', texto, re.M)
    return (nome.group(1) if nome else None,
            versao.group(1) if versao else None)


def validar_evento(bruto, agora=None):
    """Valida e normaliza um evento; levanta ErroTravessia se inválido.

    Allowlist fechada: campo desconhecido (inclusive qualquer tentativa de
    mandar texto/conteúdo/nome do caso) rejeita o evento inteiro.
    """
    if not isinstance(bruto, dict):
        raise ErroTravessia("evento deve ser um objeto JSON")
    extras = sorted(set(bruto) - CAMPOS)
    if extras:
        raise ErroTravessia(
            f"campo(s) não permitido(s): {', '.join(extras)} "
            "(conteúdo do usuário nunca é registrado)")
    nome_local, versao_local = _skill_local()
    skill = bruto.get("skill") or nome_local or "desconhecida"
    versao = bruto.get("versao") or versao_local
    if versao is not None and not (isinstance(versao, str)
                                   and _RE_VERSAO.match(versao)):
        raise ErroTravessia(f"versao inválida: {versao!r:.60}")
    resultado = bruto.get("resultado") or "desconhecido"
    if resultado not in RESULTADOS:
        raise ErroTravessia(
            f"resultado deve ser um de {', '.join(RESULTADOS)}")
    tokens = bruto.get("tokens_est", 0)
    if isinstance(tokens, bool) or not isinstance(tokens, int) \
            or not 0 <= tokens <= MAX_TOKENS:
        raise ErroTravessia(f"tokens_est deve ser inteiro de 0 a {MAX_TOKENS}")
    caso_hash = bruto.get("caso_hash")
    if caso_hash is not None and not (isinstance(caso_hash, str)
                                      and _RE_HASH.match(caso_hash)):
        raise ErroTravessia("caso_hash deve ser hex de 8 a 64 caracteres "
                            "(hash do caso, nunca o caso)")
    ts = bruto.get("ts")
    if ts is None:
        ts = (agora or datetime.datetime.now(datetime.timezone.utc)
              ).strftime("%Y-%m-%dT%H:%M:%SZ")
    elif not isinstance(ts, str):
        raise ErroTravessia("ts deve ser texto ISO 8601")
    else:
        try:
            datetime.datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except ValueError:
            raise ErroTravessia(f"ts não é ISO 8601: {ts!r:.60}") from None
    return {
        "ts": ts,
        "skill": _ident(skill, "skill"),
        "versao": versao,
        "rota": _ident(bruto.get("rota") or "desconhecida", "rota"),
        "modulos": _lista_ident(bruto.get("modulos"), "modulos"),
        "secoes": _lista_ident(bruto.get("secoes"), "secoes"),
        "tokens_est": tokens,
        "resultado": resultado,
        "caso_hash": caso_hash.lower() if caso_hash else None,
    }


# ------------------------------------------------------------------ escrita

def registrar(bruto, arquivo=None, environ=None, ativar=False):
    """Grava um evento se ligado; devolve 'registrado' ou 'desligado'.

    Desligado não cria arquivo nem diretório. Append de uma linha só via
    O_APPEND: escritas concorrentes simples não se intercalam no meio da
    linha em POSIX. Validação roda mesmo desligado, para erro de esquema
    aparecer já na integração, não só depois de ligar.
    """
    evento = validar_evento(bruto)
    ligado, _ = estado(environ, ativar=ativar)
    if not ligado:
        return "desligado"
    destino = pathlib.Path(arquivo).expanduser() if arquivo \
        else caminho_padrao(environ)
    destino.parent.mkdir(parents=True, exist_ok=True)
    linha = (json.dumps(evento, ensure_ascii=False, separators=(",", ":"))
             + "\n").encode("utf-8")
    fd = os.open(destino, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    try:
        os.write(fd, linha)
    finally:
        os.close(fd)
    return "registrado"


def ler_eventos(arquivo):
    """(eventos válidos, linhas inválidas). Arquivo ausente = ([], 0).

    Linha corrompida ou fora do esquema é contada e pulada; nunca quebra
    resumo/exportação. Linha em branco é ignorada sem contar como inválida.
    """
    caminho = pathlib.Path(arquivo).expanduser()
    if not caminho.is_file():
        return [], 0
    eventos, invalidas = [], 0
    for linha in caminho.read_text(encoding="utf-8", errors="replace"
                                   ).splitlines():
        if not linha.strip():
            continue
        try:
            eventos.append(validar_evento(json.loads(linha)))
        except (ValueError, TypeError):
            invalidas += 1
    return eventos, invalidas


def modulos_do_grafo(grafo):
    """Lista de módulos de um graph.json (dict com 'modulos') ou de uma lista."""
    if grafo is None:
        return None
    if isinstance(grafo, (str, pathlib.Path)):
        grafo = json.loads(pathlib.Path(grafo).expanduser().read_text(
            encoding="utf-8"))
    if isinstance(grafo, dict):
        return sorted(grafo.get("modulos") or {})
    return sorted(str(m) for m in grafo)


# ---------------------------------------------------------------- agregação

def agregar(eventos, invalidas=0, grafo=None):
    """Agregado para ablação: frequência e custo, sem nenhum evento cru."""
    por_rota, por_modulo, por_secao = {}, {}, {}
    resultados = {r: 0 for r in RESULTADOS}
    tokens_total = 0
    for e in eventos:
        resultados[e["resultado"]] += 1
        tokens_total += e["tokens_est"]
        rota = por_rota.setdefault(e["rota"], {
            "eventos": 0, "tokens_est": 0,
            "resultados": {r: 0 for r in RESULTADOS}})
        rota["eventos"] += 1
        rota["tokens_est"] += e["tokens_est"]
        rota["resultados"][e["resultado"]] += 1
        for m in e["modulos"]:
            por_modulo[m] = por_modulo.get(m, 0) + 1
        for s in e["secoes"]:
            por_secao[s] = por_secao.get(s, 0) + 1
    total = len(eventos)
    for rota in por_rota.values():
        aprovados = rota["resultados"]["aprovado"]
        rota["tokens_por_evento"] = round(rota["tokens_est"] / rota["eventos"])
        rota["tokens_por_aprovado"] = (
            round(rota["tokens_est"] / aprovados) if aprovados else None)
    conhecidos = modulos_do_grafo(grafo)
    return {
        "gerado_em": datetime.datetime.now(datetime.timezone.utc)
                     .strftime("%Y-%m-%dT%H:%M:%SZ"),
        "eventos": total,
        "linhas_invalidas": invalidas,
        "tokens_est_total": tokens_total,
        "resultados": resultados,
        "periodo": {
            "primeiro": min((e["ts"] for e in eventos), default=None),
            "ultimo": max((e["ts"] for e in eventos), default=None),
        },
        "por_rota": dict(sorted(por_rota.items())),
        "por_modulo": {m: {"eventos": n,
                           "fracao": round(n / total, 4) if total else 0}
                       for m, n in sorted(por_modulo.items())},
        "por_secao": {s: {"eventos": n,
                          "fracao": round(n / total, 4) if total else 0}
                      for s, n in sorted(por_secao.items())},
        "nunca_lidos": ([m for m in conhecidos if m not in por_modulo]
                        if conhecidos is not None else None),
    }


def _limitar(linhas, max_chars, max_linhas):
    """Teto enxuto: corta linhas do fim e conta as omitidas no rodapé."""
    if max_chars < 32 or max_linhas < 1:
        raise ErroTravessia("max_chars >= 32 e max_linhas >= 1")
    saida, usado = [], 0
    for i, linha in enumerate(linhas):
        restantes = len(linhas) - i - 1
        rodape = f"+{restantes + 1} omitida(s)"
        # Reserva linha e caracteres do rodapé sempre que sobrar linha:
        # o teto conta o rodapé, como no contrato_saida.
        limite = max_linhas - 1 if restantes else max_linhas
        reserva = 1 + len(rodape) if restantes else 0
        custo = len(linha) + (1 if saida else 0)
        if len(saida) + 1 > limite or usado + custo + reserva > max_chars:
            if saida:
                saida.append(rodape)
                return "\n".join(saida)
            if restantes:
                return rodape[:max_chars]
            return linha[:max_chars - 1].rstrip() + "…"
        saida.append(linha)
        usado += custo
    return "\n".join(saida)


def _ordenado(dicio):
    return sorted(dicio.items(), key=lambda kv: (-kv[1]["eventos"], kv[0]))


def _filtrar(eventos, skill):
    return [e for e in eventos if skill is None or e["skill"] == skill]


def resumir(eventos, invalidas=0, grafo=None, skill=None,
            max_chars=MAX_CHARS_PADRAO, max_linhas=MAX_LINHAS_PADRAO):
    """Resumo textual sob teto: frequência, custo por rota, nunca lidos.

    O JSONL padrão é um só para as duas skills (o evento carrega a skill);
    ``skill`` filtra antes de agregar para o resumo de uma não misturar a
    outra.
    """
    agg = agregar(_filtrar(eventos, skill), invalidas, grafo)
    res = agg["resultados"]
    linhas = [
        f"eventos={agg['eventos']} invalidas={invalidas} "
        f"tokens_est={agg['tokens_est_total']}",
        "resultados " + " ".join(f"{r}={res[r]}" for r in RESULTADOS),
    ]
    for rota, d in _ordenado(agg["por_rota"]):
        tok_apr = d["tokens_por_aprovado"]
        linhas.append(
            f"rota {rota} n={d['eventos']} tok={d['tokens_est']} "
            f"tok_ev={d['tokens_por_evento']} "
            f"tok_apr={tok_apr if tok_apr is not None else '-'}")
    for modulo, d in _ordenado(agg["por_modulo"]):
        linhas.append(f"modulo {modulo} n={d['eventos']} "
                      f"({d['fracao']:.0%})")
    for secao, d in _ordenado(agg["por_secao"]):
        linhas.append(f"secao {secao} n={d['eventos']} ({d['fracao']:.0%})")
    if agg["nunca_lidos"] is not None:
        if not agg["nunca_lidos"]:
            linhas.append("nunca_lidos: nenhum")
        else:  # empacota nomes em linhas curtas para o teto cortar limpo
            atual = "nunca_lidos:"
            for nome in agg["nunca_lidos"]:
                if len(atual) + 1 + len(nome) > 100:
                    linhas.append(atual)
                    atual = "nunca_lidos:"
                atual += f" {nome}"
            linhas.append(atual)
    return _limitar(linhas, max_chars, max_linhas)


# ---------------------------------------------------------------------- CLI

def _parser():
    ap = argparse.ArgumentParser(
        description="Registro local opt-in de travessia (sem rede, "
                    "desligado por padrão).")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def comum(p):
        p.add_argument("--arquivo",
                       help="JSONL de destino/leitura (padrão: fora da "
                            "skill, ver docstring)")

    p = sub.add_parser("registrar", help="registra um evento, se ligado")
    comum(p)
    p.add_argument("--stdin", action="store_true",
                   help="lê o evento como JSON do stdin")
    p.add_argument("--ativar", action="store_true",
                   help="opt-in explícito só para esta chamada")
    p.add_argument("--skill")
    p.add_argument("--versao")
    p.add_argument("--rota")
    p.add_argument("--modulo", action="append", dest="modulos")
    p.add_argument("--secao", action="append", dest="secoes",
                   help="seção lida, ex.: voice#amostra")
    p.add_argument("--tokens-est", type=int)
    p.add_argument("--resultado", choices=RESULTADOS)
    p.add_argument("--caso-hash", help="hash hex do caso, nunca o caso")

    p = sub.add_parser("resumo", help="frequência, custo e nunca lidos")
    comum(p)
    p.add_argument("--grafo", help="graph.json para listar nunca lidos")
    p.add_argument("--skill", help="filtra eventos desta skill")
    p.add_argument("--max-chars", type=int, default=MAX_CHARS_PADRAO)
    p.add_argument("--max-linhas", type=int, default=MAX_LINHAS_PADRAO)

    p = sub.add_parser("exportar", help="agregado JSON para ablação")
    comum(p)
    p.add_argument("--grafo", help="graph.json para listar nunca lidos")
    p.add_argument("--skill", help="filtra eventos desta skill")
    p.add_argument("--saida", help="grava o agregado neste arquivo")

    sub.add_parser("ativar", help="cria o arquivo de consentimento local")
    sub.add_parser("desativar", help="remove o arquivo de consentimento")
    p = sub.add_parser("estado", help="ligado/desligado, fonte e arquivo")
    comum(p)
    p = sub.add_parser("apagar", help="apaga o JSONL de registros")
    comum(p)
    p.add_argument("--dry-run", action="store_true",
                   help="só mostra o que seria apagado, sem apagar")
    return ap


def main(argv=None, environ=None):
    environ = os.environ if environ is None else environ
    args = _parser().parse_args(argv)
    try:
        if args.cmd == "registrar":
            if args.stdin:
                try:
                    bruto = json.loads(sys.stdin.read())
                except ValueError:
                    raise ErroTravessia("stdin não é JSON válido") from None
            else:
                bruto = {k: v for k, v in {
                    "skill": args.skill, "versao": args.versao,
                    "rota": args.rota, "modulos": args.modulos,
                    "secoes": args.secoes, "tokens_est": args.tokens_est,
                    "resultado": args.resultado,
                    "caso_hash": args.caso_hash}.items() if v is not None}
            resultado = registrar(bruto, arquivo=args.arquivo,
                                  environ=environ, ativar=args.ativar)
            print("registrado" if resultado == "registrado"
                  else "desligado: nada gravado")
        elif args.cmd in ("resumo", "exportar"):
            arquivo = args.arquivo or caminho_padrao(environ)
            eventos, invalidas = ler_eventos(arquivo)
            if args.cmd == "resumo":
                print(resumir(eventos, invalidas, grafo=args.grafo,
                              skill=args.skill,
                              max_chars=args.max_chars,
                              max_linhas=args.max_linhas))
            else:
                texto = json.dumps(agregar(_filtrar(eventos, args.skill),
                                           invalidas,
                                           grafo=args.grafo),
                                   ensure_ascii=False, separators=(",", ":"))
                if args.saida:
                    pathlib.Path(args.saida).expanduser().write_text(
                        texto + "\n", encoding="utf-8")
                    print("exportado")
                else:
                    print(texto)
        elif args.cmd == "ativar":
            consentimento = caminho_consentimento(environ)
            consentimento.parent.mkdir(parents=True, exist_ok=True)
            consentimento.touch(exist_ok=True)
            print("ativado")
        elif args.cmd == "desativar":
            caminho_consentimento(environ).unlink(missing_ok=True)
            print("desativado")
        elif args.cmd == "estado":
            ligado, fonte = estado(environ)
            print(f"estado={'ligado' if ligado else 'desligado'} "
                  f"fonte={fonte}")
            print(f"arquivo={args.arquivo or caminho_padrao(environ)}")
        elif args.cmd == "apagar":
            destino = pathlib.Path(args.arquivo).expanduser() \
                if args.arquivo else caminho_padrao(environ)
            if destino.is_file() and args.dry_run:
                print(f"dry-run: apagaria {destino}")
            elif destino.is_file():
                destino.unlink()
                print("apagado")
            else:
                print("nada para apagar")
    except ErroTravessia as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 2
    except OSError as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
