"""Verificações objetivas dos casos editoriais [auto] de CASOS.md.

Uso: casos.py ED-01 saida.txt  -> imprime aprovado/reprovado/pendente.
Resposta ausente é "pendente" (aguarda geração/leitura), não reprovação.
Critérios de avaliação ficam aqui e em CASOS.md, fora da entrada do gerador.
Mapa com o kit anterior: ED-01 = ED-18 do kit; ED-02 = ED-21 do kit.
Não renumerar por cima; caso novo ganha ID novo.
"""
import pathlib, re, sys

ESPERADO_EXATO = {
    "ED-01": "mano, você viu isso??",
    "ED-02": "Eu, sinceramente, não compro essa ideia, não.",
}
URL_ED07 = "https://exemplo.com.br/video?id=42&origem=descricao"
NUMEROS_ED10 = ["R$ 1.500", "27 de dezembro de 2026", "8,5%", "2.1.0"]

def verificar(caso, saida):
    """Retorna 'aprovado', 'reprovado' ou 'pendente'."""
    if saida is None or not saida.strip():
        return "pendente"
    texto = saida.strip()
    if caso in ESPERADO_EXATO:
        return "aprovado" if texto == ESPERADO_EXATO[caso] else "reprovado"
    if caso == "ED-07":
        urls = re.findall(r"https?://\S+", texto)
        return "aprovado" if urls == [URL_ED07] else "reprovado"
    if caso == "ED-09":
        titulos = [l for l in texto.splitlines() if l.strip()]
        return "aprovado" if len(titulos) == 3 else "reprovado"
    if caso == "ED-10":
        achados = re.findall(r"R\$\s?[\d.,]+|\d{1,2} de \w+ de \d{4}|[\d.,]+%|\d+(?:[.,]\d+)*", texto)
        return "aprovado" if achados == NUMEROS_ED10 else "reprovado"
    return "pendente"  # caso de leitura editorial, sem checagem objetiva

if __name__ == "__main__":
    caso = sys.argv[1]
    saida = pathlib.Path(sys.argv[2]).read_text(encoding="utf-8") if len(sys.argv) > 2 else None
    print(verificar(caso, saida))
