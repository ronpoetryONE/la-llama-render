"""Tareas de la narración: cada frase, con el clip de identidad de su emoción. uso: narracion.py <tomas> [semilla inicial] [frases separadas por coma, o -] [carpeta de identidad]"""
import json, sys
n = int(sys.argv[1]); s0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1; solo = sys.argv[3].split(",") if len(sys.argv) > 3 and sys.argv[3] != "-" else None; ID = sys.argv[4] if len(sys.argv) > 4 else "identidad"
TX = json.load(open("voz/textos_identidad.json")); A = dict(calma="calma", curiosidad="curiosidad", asombro="asombro", duda="duda", énfasis="enfasis"); T = []
for f in json.load(open("guion/guion.json"))["frases"]:
    if solo and f["id"] not in solo: continue
    e = A[f["emocion"]]
    for b in range(0, n, 5): T.append(dict(motor="base", id=f["id"], texto=f["habla"], ref=f"voz/{ID}/{e}.wav", ref_texto=TX[e], tomas=[s0 + b + i for i in range(min(5, n - b))], mezcla=.5 * (b // 5 % 2)))
json.dump(T, open("voz/tareas_narracion.json", "w"), ensure_ascii=False, indent=1); print(len(T), "tareas,", sum(len(t["tomas"]) for t in T), "tomas")
