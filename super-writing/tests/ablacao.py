#!/usr/bin/env python3
"""Poda de regras por ablação: fronteira qualidade x tokens, com expiração.

Cada módulo/seção/regra é um grupo removível candidato. O laço:
inventário dos grupos -> ablação por grupo (remover um, medir) ->
eliminação gananciosa no conjunto dev -> fronteira de Pareto
qualidade x tokens -> confirmação no held_out, que nunca decide,
só confirma. Regra de verdade/segurança/formato é protegida e nunca
entra como candidata. Remoção só é aceita por não-inferioridade
pré-definida: o limite inferior do IC95% bootstrap da diferença
pareada por caso (podado menos completo) fica acima de -margem.
Nunca encurtar por intuição: sem medição, nada sai.

Avaliador plugável, duas formas:
  função  callable(config) -> {caso_id: score} ou
          {caso_id: {"score": float, "aprovado": bool}}, onde
          config = {"removidos": [ids], "textos": {arquivo: texto
          podado}, "split": "dev"|"held_out", "casos": [ids]}.
  comando --avaliador-cmd 'meu-comando': recebe config em JSON pela
          entrada padrão e devolve o mesmo mapa em JSON na saída.
          É assim que um modelo real entra: o comando gera e julga
          (ou lê julgamentos) com a skill podada de cada config.

--stub roda um avaliador determinístico de mentira (peso oculto por
grupo derivado de hash) só para testar o encanamento sem modelo.
Ganho real exige eval com modelo: resultado de stub não autoriza
remover regra nenhuma, e a saída diz isso.

Cláusula de expiração: o manifesto gerado registra, por grupo, data
e modelo-alvo da última ablação. Trocou a geração do modelo-alvo,
todo grupo registrado expira e volta a ser candidato a reablação:
scaffolding que um modelo precisava pode ser peso morto no próximo,
e regra podada pode voltar a fazer falta.

Uso:
  ablacao.py inventario [--skill-dir DIR] [--granularidade secao|modulo|regra]
  ablacao.py rodar --stub [--margem 0.02] [--modelo-alvo NOME]
                   [--out manifesto.json] [--granularidade secao]
  ablacao.py rodar --avaliador-cmd 'comando' --modelo-alvo NOME [...]
Sem --stub e sem --avaliador-cmd, nada roda (código 2): ablação sem
avaliador seria poda por intuição com nome bonito.

Só stdlib, fora do fluxo de escrita: custo zero em tarefa comum.
Nada aqui escreve nos arquivos da skill; a saída é manifesto e
relatório compacto para decisão humana.
"""
import argparse, datetime, hashlib, json, pathlib, re, shlex
import subprocess, sys, unicodedata

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import benchmark

estimar_tokens = benchmark.estimar_tokens

# Título ou abertura de regra com estes termos = verdade, segurança,
# formato ou fidelidade: protegido, nunca candidato a poda. Casos
# raros e adversariais vivem justamente nessas regras.
PADROES_PROTEGIDOS = re.compile(
    r"invariante|inegoci|fidelidade|verdade|fato|seguran|formato|"
    r"preserva|ressalva|verifica|confer|obrigat|nunca|proibid|numero|"
    r"limite|injec|instrucao embutida|material recebido|confira|antes de entregar|"
    r"revise sempre|ordem da entrega|rotas de leitura|expansoes ao abrir", re.I)

def _sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFKD", texto)
                   if not unicodedata.combining(c))

def _slug(texto):
    limpo = re.sub(r"[^a-z0-9]+", "-", _sem_acento(texto).lower()).strip("-")
    return limpo[:60] or "sem-titulo"

def _arquivos_skill(skill_dir):
    """SKILL.md + módulos do graph.json (ou references/*.md sem grafo)."""
    skill_dir = pathlib.Path(skill_dir)
    arquivos = ["SKILL.md"]
    grafo_path = skill_dir / "graph.json"
    if grafo_path.exists():
        grafo = json.loads(grafo_path.read_text(encoding="utf-8"))
        arquivos += [m["caminho"] for m in grafo.get("modulos", {}).values()]
    else:
        arquivos += [str(p.relative_to(skill_dir))
                     for p in sorted((skill_dir / "references").glob("*.md"))]
    return [a for a in dict.fromkeys(arquivos) if (skill_dir / a).exists()]

def _secoes(linhas):
    """(titulo, inicio, fim) por seção ##/###; abertura antes da 1ª."""
    cortes = [(i, l) for i, l in enumerate(linhas)
              if re.match(r"^#{2,3} ", l)]
    secoes = []
    if not cortes or cortes[0][0] > 0:
        fim = cortes[0][0] if cortes else len(linhas)
        secoes.append(("(abertura)", 0, fim))
    for pos, (inicio, titulo) in enumerate(cortes):
        fim = cortes[pos + 1][0] if pos + 1 < len(cortes) else len(linhas)
        secoes.append((titulo.lstrip("# ").strip(), inicio, fim))
    return secoes

def _regras(linhas, inicio, fim):
    """Itens de lista de topo dentro da seção: (titulo, inicio, fim)."""
    itens = [i for i in range(inicio, fim)
             if re.match(r"^(-|\d+[.)]) ", linhas[i])]
    regras = []
    for pos, ini in enumerate(itens):
        fim_item = itens[pos + 1] if pos + 1 < len(itens) else fim
        # Não engolir subseção seguinte nem linhas em branco finais.
        while fim_item > ini + 1 and not linhas[fim_item - 1].strip():
            fim_item -= 1
        titulo = re.sub(r"^(-|\d+[.)]) ", "", linhas[ini]).strip()
        titulo = titulo.replace("**", "")[:80]
        regras.append((titulo, ini, fim_item))
    return regras

def inventario(skill_dir=None, granularidade="secao", protecoes_extras=()):
    """Grupos removíveis da skill, com tokens e proteção marcados.

    granularidade: modulo (arquivo inteiro), secao (##/###) ou regra
    (item de lista dentro da seção; seção sem itens vira um grupo só).
    A abertura de cada arquivo (frontmatter, título, intro) e toda
    seção/regra de verdade/segurança/formato/fidelidade são
    protegidas. protecoes_extras: ids ou trechos de título a proteger.
    """
    skill_dir = pathlib.Path(skill_dir) if skill_dir else HERE.parent
    grupos = []
    for arquivo in _arquivos_skill(skill_dir):
        texto = (skill_dir / arquivo).read_text(encoding="utf-8")
        linhas = texto.splitlines()
        if granularidade == "modulo":
            # Núcleo nunca é candidato inteiro; módulo de referência é,
            # salvo se o título dele cair nos padrões protegidos.
            titulo = next((l.lstrip("# ").strip() for l in linhas
                           if l.startswith("# ")), arquivo)
            protegido = arquivo == "SKILL.md" or bool(
                PADROES_PROTEGIDOS.search(_sem_acento(titulo)))
            grupos.append(_grupo(arquivo, titulo, 0, len(linhas), linhas,
                                 protegido, "modulo"))
            continue
        for titulo, inicio, fim in _secoes(linhas):
            protegido_secao = titulo == "(abertura)" or bool(
                PADROES_PROTEGIDOS.search(_sem_acento(titulo)))
            if granularidade == "regra" and titulo != "(abertura)":
                regras = _regras(linhas, inicio, fim)
                if regras:
                    cabecalho = _grupo(arquivo, titulo + " (cabeçalho)",
                                       inicio, regras[0][1], linhas,
                                       True, "cabecalho")
                    grupos.append(cabecalho)
                    for t_regra, i_regra, f_regra in regras:
                        protegido = protegido_secao or bool(
                            PADROES_PROTEGIDOS.search(_sem_acento(t_regra)))
                        grupos.append(_grupo(
                            arquivo, f"{titulo} :: {t_regra}",
                            i_regra, f_regra, linhas, protegido, "regra"))
                    continue
            grupos.append(_grupo(arquivo, titulo, inicio, fim, linhas,
                                 protegido_secao, "secao"))
    for g in grupos:
        if any(p == g["id"] or p.lower() in g["titulo"].lower()
               for p in protecoes_extras):
            g["protegido"] = True
            g["motivo_protecao"] = "proteção extra declarada"
    vistos = {}
    for g in grupos:  # id único mesmo com título repetido
        if g["id"] in vistos:
            vistos[g["id"]] += 1
            g["id"] = f"{g['id']}-{vistos[g['id']]}"
        else:
            vistos[g["id"]] = 1
    return grupos

def _grupo(arquivo, titulo, inicio, fim, linhas, protegido, tipo):
    trecho = "\n".join(linhas[inicio:fim])
    return {
        "id": f"{arquivo}#{_slug(titulo)}",
        "arquivo": arquivo, "titulo": titulo, "tipo": tipo,
        "linhas": [inicio + 1, fim],  # 1-based, inclusivo
        "tokens_est": estimar_tokens(trecho),
        "protegido": bool(protegido),
        "motivo_protecao": ("verdade/segurança/formato/fidelidade ou "
                           "abertura/cabeçalho" if protegido else None),
    }

def candidatos(grupos):
    """Só quem pode sair: protegido nunca é candidato."""
    return [g for g in grupos if not g["protegido"]]

def aplicar_remocao(textos, grupos, removidos):
    """Textos podados (dict arquivo->texto), sem tocar em disco.

    Remover grupo protegido é erro, não opção silenciosa.
    """
    por_id = {g["id"]: g for g in grupos}
    cortes = {}
    for gid in removidos:
        g = por_id[gid]
        if g["protegido"]:
            raise ValueError(f"grupo protegido não é candidato a poda: {gid}")
        cortes.setdefault(g["arquivo"], []).append(
            (g["linhas"][0] - 1, g["linhas"][1]))
    podados = {}
    for arquivo, texto in textos.items():
        linhas = texto.splitlines()
        fora = set()
        for ini, fim in cortes.get(arquivo, []):
            fora.update(range(ini, fim))
        podados[arquivo] = "\n".join(
            l for i, l in enumerate(linhas) if i not in fora) + "\n"
    return podados

def ler_textos(skill_dir=None):
    skill_dir = pathlib.Path(skill_dir) if skill_dir else HERE.parent
    return {a: (skill_dir / a).read_text(encoding="utf-8")
            for a in _arquivos_skill(skill_dir)}

def tokens_config(grupos, removidos=()):
    """Tokens estimados da configuração (todos os grupos menos removidos)."""
    fora = set(removidos)
    return sum(g["tokens_est"] for g in grupos if g["id"] not in fora)

# ---------- avaliador plugável ----------

def _normalizar_scores(bruto, casos):
    scores = {}
    for cid in casos:
        valor = bruto.get(cid)
        if valor is None:
            raise ValueError(f"avaliador não devolveu score do caso {cid}")
        scores[cid] = float(valor["score"] if isinstance(valor, dict) else valor)
    return scores

def avaliador_comando(comando, timeout=600):
    """Avaliador via comando externo: config JSON -> scores JSON."""
    def avaliar(config):
        proc = subprocess.run(shlex.split(comando),
                              input=json.dumps(config, ensure_ascii=False),
                              capture_output=True, text=True, timeout=timeout)
        if proc.returncode != 0:
            raise RuntimeError(
                f"comando avaliador falhou ({proc.returncode}): "
                f"{proc.stderr.strip()[-300:]}")
        return _normalizar_scores(json.loads(proc.stdout), config["casos"])
    return avaliar

def avaliador_stub(peso_max=0.05):
    """Stub determinístico: peso oculto por grupo, via hash do id.

    Score por caso = 1 - soma dos pesos dos removidos (com variação
    determinística por caso). Só testa o encanamento; não mede a
    skill e não autoriza poda nenhuma.
    """
    def peso(gid):
        h = int(hashlib.sha256(gid.encode()).hexdigest()[:8], 16)
        return (h % 1000) / 1000 * peso_max
    def avaliar(config):
        perda = sum(peso(g) for g in config["removidos"])
        scores = {}
        for cid in config["casos"]:
            h = int(hashlib.sha256(cid.encode()).hexdigest()[:4], 16)
            scores[cid] = round(1.0 - perda * (0.8 + (h % 40) / 100), 6)
        return scores
    avaliar.stub = True
    return avaliar

def _config(grupos, textos, removidos, split, casos):
    return {"removidos": sorted(removidos), "split": split,
            "casos": list(casos),
            "textos": aplicar_remocao(textos, grupos, removidos)}

def _diferenca_pareada(base, candidato, casos, seed=42, n_boot=2000):
    """Diferença média por caso (candidato - base) com IC bootstrap."""
    diffs = [candidato[c] - base[c] for c in casos]
    boot = benchmark.intervalo_bootstrap(diffs, seed=seed, n_boot=n_boot)
    return {"diferenca_media": boot["media"], "ic95": boot["ic"],
            "erro_padrao": boot["erro_padrao"], "n_casos": len(casos)}

def nao_inferior(diferenca, margem):
    """Não-inferioridade pré-definida: piso do IC95% acima de -margem."""
    ic = diferenca.get("ic95")
    return bool(ic and ic[0] > -margem)

def ablacao_por_grupo(avaliador, grupos, textos, casos_dev,
                      seed=42, n_boot=2000):
    """Remove um grupo por vez no dev: delta de qualidade e tokens."""
    base = avaliador(_config(grupos, textos, (), "dev", casos_dev))
    resultados = []
    for g in candidatos(grupos):
        scores = avaliador(_config(grupos, textos, (g["id"],),
                                   "dev", casos_dev))
        dif = _diferenca_pareada(base, scores, casos_dev, seed, n_boot)
        resultados.append({"grupo": g["id"], "tokens_est": g["tokens_est"],
                           **dif})
    resultados.sort(key=lambda r: (r["diferenca_media"], -r["tokens_est"]))
    return {"base_media": round(sum(base.values()) / len(base), 4)
            if base else None,
            "por_grupo": resultados}

def eliminacao_gananciosa(avaliador, grupos, textos, casos_dev,
                          margem=0.02, seed=42, n_boot=2000):
    """Eliminação gananciosa no dev, maior economia primeiro.

    A cada rodada tenta remover cada candidato restante (do maior
    para o menor em tokens) sobre a configuração já podada; aceita
    a primeira remoção não-inferior à configuração completa (não à
    rodada anterior: o orçamento de perda é total, não por passo) e
    recomeça. Para quando nenhuma remoção passa. Registra cada
    configuração aceita como ponto da fronteira. Custo honesto: cada
    tentativa é uma avaliação completa do dev no avaliador; com
    modelo real, rode granularidade grossa primeiro (modulo/secao)
    e só desça para regra onde a seção se mostrar removível.
    """
    base = avaliador(_config(grupos, textos, (), "dev", casos_dev))
    qualidade_base = sum(base.values()) / len(base) if base else 0.0
    removidos, pontos = [], [{
        "removidos": [], "tokens_est": tokens_config(grupos),
        "qualidade_dev": round(qualidade_base, 4)}]
    restantes = sorted(candidatos(grupos),
                       key=lambda g: -g["tokens_est"])
    tentativas = 0
    while restantes:
        aceitou = False
        for g in list(restantes):
            tentativa = removidos + [g["id"]]
            tentativas += 1
            scores = avaliador(_config(grupos, textos, tentativa,
                                       "dev", casos_dev))
            dif = _diferenca_pareada(base, scores, casos_dev, seed, n_boot)
            if nao_inferior(dif, margem):
                removidos = tentativa
                restantes.remove(g)
                pontos.append({
                    "removidos": sorted(removidos),
                    "tokens_est": tokens_config(grupos, removidos),
                    "qualidade_dev": round(
                        sum(scores.values()) / len(scores), 4),
                    "diferenca_vs_completo": dif})
                aceitou = True
                break
            g["_ultima_diferenca"] = dif
        if not aceitou:
            break
    return {"removidos": sorted(removidos), "pontos": pontos,
            "tentativas_avaliador": tentativas,
            "qualidade_base_dev": round(qualidade_base, 4),
            "margem": margem,
            "mantidos_por_medir": [
                {"grupo": g["id"], "tokens_est": g["tokens_est"],
                 "diferenca_se_remover": g.get("_ultima_diferenca")}
                for g in restantes]}

def fronteira_pareto(pontos):
    """Pontos não dominados: ninguém tem menos tokens e mais qualidade."""
    fronteira = []
    for p in pontos:
        dominado = any(
            q is not p and q["tokens_est"] <= p["tokens_est"]
            and q["qualidade_dev"] >= p["qualidade_dev"]
            and (q["tokens_est"] < p["tokens_est"]
                 or q["qualidade_dev"] > p["qualidade_dev"])
            for q in pontos)
        if not dominado:
            fronteira.append(p)
    return sorted(fronteira, key=lambda p: p["tokens_est"])

def confirmar_held_out(avaliador, grupos, textos, removidos, casos_held,
                       margem=0.02, seed=42, n_boot=2000):
    """Confirmação em conjunto separado: held_out não decide, confirma.

    Se reprovar aqui, a poda não vale, mesmo tendo passado no dev:
    é a trava contra sobreajuste aos casos de decisão.
    """
    base = avaliador(_config(grupos, textos, (), "held_out", casos_held))
    podado = avaliador(_config(grupos, textos, removidos,
                               "held_out", casos_held))
    dif = _diferenca_pareada(base, podado, casos_held, seed, n_boot)
    return {"confirmado": nao_inferior(dif, margem), "margem": margem,
            "diferenca": dif,
            "qualidade_completo": round(sum(base.values()) / len(base), 4)
            if base else None,
            "qualidade_podado": round(sum(podado.values()) / len(podado), 4)
            if podado else None}

def manifesto(grupos, resultado, confirmacao, modelo_alvo, data=None,
              avaliador_stub_usado=False):
    """Manifesto da rodada com cláusula de expiração por grupo."""
    data = data or datetime.date.today().isoformat()
    removidos = set(resultado["removidos"])
    return {
        "gerado_em": data,
        "modelo_alvo": modelo_alvo,
        "avaliador": "stub determinístico (não autoriza poda)"
                     if avaliador_stub_usado else "comando/função do mantenedor",
        "margem_nao_inferioridade": resultado["margem"],
        "tokens_completo_est": tokens_config(grupos),
        "tokens_podado_est": tokens_config(grupos, removidos),
        "removidos_propostos": sorted(removidos),
        "confirmacao_held_out": confirmacao,
        "fronteira_pareto": fronteira_pareto(resultado["pontos"]),
        "grupos": [{
            "id": g["id"], "arquivo": g["arquivo"], "titulo": g["titulo"],
            "tokens_est": g["tokens_est"], "protegido": g["protegido"],
            "decisao": ("protegido" if g["protegido"] else
                        "remover" if g["id"] in removidos else "manter"),
            "expiracao": {
                "registrado_em": data,
                "modelo_alvo": modelo_alvo,
                "reablar_quando": "troca de geração do modelo-alvo",
            },
        } for g in grupos],
    }

def grupos_expirados(manifesto_dados, modelo_atual):
    """Grupos cuja ablação foi registrada para outra geração de modelo."""
    return [g["id"] for g in manifesto_dados.get("grupos", [])
            if g.get("expiracao", {}).get("modelo_alvo") != modelo_atual]

def rodar(avaliador, skill_dir=None, granularidade="secao", margem=0.02,
          modelo_alvo="não declarado", seed=42, n_boot=2000, data=None):
    """Rodada completa: dev decide, held_out confirma, manifesto sai."""
    grupos = inventario(skill_dir, granularidade)
    textos = ler_textos(skill_dir)
    casos_dev = [c["id"] for c in benchmark.carregar_casos("dev")]
    casos_held = [c["id"] for c in benchmark.carregar_casos("held_out")]
    resultado = eliminacao_gananciosa(avaliador, grupos, textos, casos_dev,
                                      margem=margem, seed=seed, n_boot=n_boot)
    confirmacao = confirmar_held_out(avaliador, grupos, textos,
                                     resultado["removidos"], casos_held,
                                     margem=margem, seed=seed, n_boot=n_boot)
    return manifesto(grupos, resultado, confirmacao, modelo_alvo, data=data,
                     avaliador_stub_usado=bool(getattr(avaliador, "stub", False)))

def _resumo_compacto(m):
    linhas = [
        f"modelo-alvo: {m['modelo_alvo']} | avaliador: {m['avaliador']}",
        f"tokens: {m['tokens_completo_est']} -> {m['tokens_podado_est']} est. "
        f"({len(m['removidos_propostos'])} grupo(s) propostos p/ remoção)",
        "fronteira Pareto (tokens x qualidade dev): " + "; ".join(
            f"{p['tokens_est']}tok/{p['qualidade_dev']}"
            for p in m["fronteira_pareto"]),
    ]
    conf = m["confirmacao_held_out"]
    linhas.append(
        f"held_out: {'CONFIRMA' if conf['confirmado'] else 'NÃO confirma'} "
        f"(diferença {conf['diferenca']['diferenca_media']}, "
        f"IC95% {conf['diferenca']['ic95']}, margem {conf['margem']})")
    if "stub" in m["avaliador"]:
        linhas.append("ATENÇÃO: stub determinístico só testa o encanamento; "
                      "ganho real exige eval com modelo e nenhuma poda "
                      "está autorizada por esta rodada.")
    return "\n".join(linhas)

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Poda por ablação com fronteira qualidade x tokens.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_inv = sub.add_parser("inventario", help="lista grupos e proteções")
    p_rod = sub.add_parser("rodar", help="eliminação gananciosa + held_out")
    for p in (p_inv, p_rod):
        p.add_argument("--skill-dir", help="pasta da skill (padrão: esta)")
        p.add_argument("--granularidade",
                       choices=("modulo", "secao", "regra"), default="secao")
    p_rod.add_argument("--stub", action="store_true",
                       help="avaliador determinístico de mentira (dry-run)")
    p_rod.add_argument("--avaliador-cmd",
                       help="comando que recebe config JSON e devolve scores JSON")
    p_rod.add_argument("--margem", type=float, default=0.02,
                       help="margem de não-inferioridade pré-definida")
    p_rod.add_argument("--modelo-alvo", default="não declarado",
                       help="geração de modelo da rodada (cláusula de expiração)")
    p_rod.add_argument("--seed", type=int, default=42)
    p_rod.add_argument("--bootstrap", type=int, default=2000)
    p_rod.add_argument("--out", help="grava o manifesto JSON neste arquivo")
    a = ap.parse_args(argv)

    if a.cmd == "inventario":
        grupos = inventario(a.skill_dir, a.granularidade)
        for g in grupos:
            marca = "PROTEGIDO" if g["protegido"] else "candidato"
            print(f"{marca} {g['tokens_est']:>5}tok {g['id']}")
        cand = candidatos(grupos)
        print(f"total: {len(grupos)} grupo(s), {len(cand)} candidato(s), "
              f"{tokens_config(grupos)} tokens est., "
              f"{sum(g['tokens_est'] for g in cand)} em candidatos")
        return 0

    if a.stub and a.avaliador_cmd:
        print("erro: --stub e --avaliador-cmd são excludentes", file=sys.stderr)
        return 2
    if not a.stub and not a.avaliador_cmd:
        print("erro: nenhum avaliador (--stub para dry-run ou "
              "--avaliador-cmd com modelo real). Nada foi podado nem "
              "medido.", file=sys.stderr)
        return 2
    avaliador = avaliador_stub() if a.stub else avaliador_comando(a.avaliador_cmd)
    m = rodar(avaliador, skill_dir=a.skill_dir,
              granularidade=a.granularidade, margem=a.margem,
              modelo_alvo=a.modelo_alvo, seed=a.seed, n_boot=a.bootstrap)
    print(_resumo_compacto(m))
    if a.out:
        pathlib.Path(a.out).write_text(
            json.dumps(m, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"manifesto: {a.out}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
