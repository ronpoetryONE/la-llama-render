"""Clips candidatos de identidad del narrador ganador (n01): cinco emociones, muchas semillas, para quedarse con las del mismo timbre."""
import json, re
src = open("voz/audicion.py").read(); ns = {}; exec(src[src.index("EMO ="):src.index("T = [")], ns)
TX = dict(
 calma="Hay preguntas que no tienen prisa. Uno las deja reposar, como el agua de un lago, y poco a poco el fondo se vuelve visible.",
 curiosidad="¿Alguna vez te has preguntado por qué recordamos un olor, y no el nombre de una calle? Hay algo escondido ahí, y vale la pena mirarlo de cerca.",
 asombro="Era de noche, y el cielo entero se movía. Millones de estrellas, en silencio, y todas, todas, brillaban al mismo tiempo.",
 duda="Quizás no era así. ¿Y si lo que vemos no es lo que hay? Tal vez, solo tal vez, estábamos mirando desde el lado equivocado.",
 énfasis="Esto lo cambia todo. No es un detalle, es el centro del problema: sin memoria, no hay historia, y sin historia, no hay nadie.")
A = dict(calma="calma", curiosidad="curiosidad", asombro="asombro", duda="duda", énfasis="enfasis")
T = [dict(motor="design", id=f"id_{A[e]}_{b:02d}", texto=x, instruct=ns["N"]["n01"] + ns["AC"] + ns["EMO"][e], tomas=[100 * b + i for i in range(5)]) for b in range(12) for e, x in TX.items()]
json.dump(T, open("voz/tareas_identidad.json", "w"), ensure_ascii=False, indent=1); json.dump({A[e]: x for e, x in TX.items()}, open("voz/textos_identidad.json", "w"), ensure_ascii=False, indent=1); print(len(T), "tareas")
