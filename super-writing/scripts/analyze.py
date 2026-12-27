#!/usr/bin/env python3
"""Métricas editoriais locais. Auxilia julgamento, não substitui."""
import re, sys, collections, pathlib
text = pathlib.Path(sys.argv[1]).read_text() if len(sys.argv)>1 else sys.stdin.read()
words = re.findall(r"\b[\wÀ-ÿ']+\b", text)
sents = [s for s in re.split(r"[.!?…]+", text) if s.strip()]
lens = [len(re.findall(r"\b[\wÀ-ÿ']+\b", s)) for s in sents]
rep = [w for w,c in collections.Counter(w.lower() for w in words).most_common(10) if c>2 and len(w)>3]
print(f"palavras={len(words)} frases={len(sents)} media_palavras_frase={sum(lens)/max(len(lens),1):.1f} frase_mais_longa={max(lens,default=0)}")
print(f"diversidade_lexical={len(set(w.lower() for w in words))/max(len(words),1):.2f} leitura_min={len(words)/200:.1f} narracao_min={len(words)/150:.1f}")
print("repetidas:", ", ".join(rep) or "nenhuma")
