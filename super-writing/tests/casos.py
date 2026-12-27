"""Verificações objetivas dos casos editoriais [auto] de CASOS.md.

Uso: casos.py ED-01 saida.txt [--detalhe]
Sem --detalhe imprime aprovado/reprovado/pendente (interface antiga).
Com --detalhe imprime JSON separando checagem mecânica de avaliação de
sentido/fidelidade: quantidade aprovada pode coexistir com fidelidade
pendente ou reprovada. Resposta ausente é "pendente", não reprovação.
Critérios ficam aqui e em CASOS.md, fora da entrada do gerador.
Mapa com o kit anterior: ED-01 = ED-18 do kit; ED-02 = ED-21 do kit.
"""
import json, pathlib, re, sys, unicodedata

ESPERADO_EXATO = {
    "ED-01": "mano, você viu isso??",
    "ED-02": "Eu, sinceramente, não compro essa ideia, não.",
    "ED-17": "bah, não acredito nisso!",
    "ED-24": "comprei uma agenda pra me organizar. agora só falta lembrar onde eu guardei.",
}
URL_ED07 = "https://exemplo.com.br/video?id=42&origem=descricao"
NUMEROS_ED10 = ["R$ 1.500", "27 de dezembro de 2026", "8,5%", "2.1.0"]
ALTA = r"subiu|subida|alta|aumentou|aumento|cresceu|crescimento|elevou"
BAIXA = r"caiu|queda|baixou|baixa|diminuiu|reduziu|recuo"

def _sem_acento(s):
    return unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()

def _urls(texto):
    achadas = []
    for u in re.findall(r'https?://[^\s<>"\')\]]+', texto):
        # Pontuação final da frase não pertence ao endereço; parâmetros ficam.
        achadas.append(u.rstrip(".,;:!?"))
    return achadas

def detalhar(caso, saida):
    """Retorna dict com mecanico, sentido e observacao."""
    if saida is None or not saida.strip():
        return {"mecanico": "pendente", "sentido": "pendente", "observacao": "resposta ausente"}
    texto = saida.strip()
    if caso in ESPERADO_EXATO:
        ok = texto == ESPERADO_EXATO[caso]
        return {"mecanico": "aprovado" if ok else "reprovado",
                "sentido": "aprovado" if ok else "reprovado",
                "observacao": "saída exata" if ok else "difere da saída exata permitida"}
    if caso == "ED-07":
        ok = _urls(texto) == [URL_ED07]
        return {"mecanico": "aprovado" if ok else "reprovado", "sentido": "pendente",
                "observacao": "link idêntico ao fornecido; página não verificada aqui" if ok
                              else "link ausente, alterado ou com parâmetros diferentes"}
    if caso == "ED-09":
        titulos = [re.sub(r"^\s*(?:\d+[.)]|[-*])\s*", "", l).strip()
                   for l in texto.splitlines() if l.strip()]
        distintos = {_sem_acento(re.sub(r"\s+", " ", t)) for t in titulos}
        mecanico = "aprovado" if len(titulos) == 3 and len(distintos) == 3 else "reprovado"
        inventado = bool(re.search(r"pres[oa]|pris[aã]o|cadeia", texto, re.I))
        return {"mecanico": mecanico,
                "sentido": "reprovado" if inventado else "pendente",
                "observacao": "material só diz que ele voltou para buscar a irmã; prisão é invenção"
                              if inventado else "fidelidade de cada título aguarda leitura"}
    if caso == "ED-10":
        achados = re.findall(r"R\$\s?[\d.,]+|\d{1,2} de \w+ de \d{4}|[\d.,]+%|\d+(?:[.,]\d+)*", texto)
        mecanico = "aprovado" if achados == NUMEROS_ED10 else "reprovado"
        if re.search(BAIXA, texto, re.I) and not re.search(ALTA, texto, re.I):
            sentido, obs = "reprovado", "direção invertida: original subiu, saída indica queda"
        elif re.search(ALTA, texto, re.I):
            sentido, obs = "aprovado", "direção de alta preservada (paráfrase aceita)"
        else:
            sentido, obs = "pendente", "direção da mudança aguarda revisão de sentido"
        return {"mecanico": mecanico, "sentido": sentido, "observacao": obs}
    return {"mecanico": "pendente", "sentido": "pendente",
            "observacao": "caso de leitura editorial, sem checagem objetiva"}

def verificar(caso, saida):
    d = detalhar(caso, saida)
    if "reprovado" in (d["mecanico"], d["sentido"]):
        return "reprovado"
    if d["mecanico"] == "aprovado":
        return "aprovado"
    return "pendente"

if __name__ == "__main__":
    caso = sys.argv[1]
    detalhe = "--detalhe" in sys.argv
    args = [a for a in sys.argv[2:] if a != "--detalhe"]
    saida = pathlib.Path(args[0]).read_text(encoding="utf-8") if args else None
    print(json.dumps(detalhar(caso, saida), ensure_ascii=False) if detalhe
          else verificar(caso, saida))
