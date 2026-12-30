#!/usr/bin/env python3
"""Confere contrato promessa/pagamento e afirmações com fonte num esqueleto."""
import argparse, re, sys
def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("arquivo"); a=ap.parse_args()
    t=open(a.arquivo,encoding="utf-8").read(); erros=[]
    for rot,fecha in [("Promessa","Pagamento"),("Pergunta aberta","Fechamento")]:
        abertos=re.findall(rf"{rot} \[(\w+)\]",t); fechados=set(re.findall(rf"{fecha} \[(\w+)\]",t))
        for i in abertos:
            if i not in fechados: erros.append(f"{rot} [{i}] sem {fecha.lower()}")
    for m in re.finditer(r"Afirmação \[(\w+)\]:([^\n]*)",t):
        if "Fonte:" not in m.group(2): erros.append(f"Afirmação [{m.group(1)}] sem fonte")
    for e in erros: print("ERRO:",e)
    print("OK" if not erros else f"{len(erros)} erro(s)"); return 1 if erros else 0
if __name__=="__main__": sys.exit(main())
