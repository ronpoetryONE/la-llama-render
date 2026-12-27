# Estado del videolibro «Del sentimiento trágico de la vida»
Rama `claude/gifted-shannon-yk4lbi`, carpeta `unamuno/`. Loop horario: trig_01LA8XYZpLRM3hzDfsRCQaJA (se borra solo tras entregar los 12 episodios verificados).
## Encargo del usuario
- Libro completo, palabra por palabra, sin escribir ni resumir. Narración y animación continua. Sin mano dibujando. Sin pruebas, maquetas ni pendientes: trabajo autónomo hasta el final. Español, sin emojis, commits sin firmas de IA.
- Referencia de estilo: CSLewisDoodle (cada idea con su dibujo al nombrarla, dibujos que se acumulan en un lienzo grande, poco texto).
- ENTREGAS (pedido del usuario): pasar cada capítulo en cuanto esté verificado, uno por uno; al final, unir todo. Dos versiones: por capítulos (troceada) y entera en un solo video.
## Hecho
- Texto de dominio público en `texto/gutenberg59852.txt`.
## Siguiente
1. Partir el texto en frases y normalizar la lectura (`preparar.py`).
## Proceso (28 pasos resumidos)
- Texto y lectura: `preparar.py` + `lectura.py` → `libro.json`. Voz: flujo u_voz (lanzar/u_voz.json, 60 partes, cada parte se mide y repite lo que falla); ejecución 52139952152.
- Guiones gráficos: 13 agentes escriben `guion/capNN.txt` (cap 10 en dos partes: cap10a.txt.parte + cap10b.txt.parte → unir en cap10.txt); se validan con `validar.py`; objetos con `objetos.py`; retratos con u_retratos (52140276990) + `lineas.py`.
- Capítulo completo: `lanzar/u_capNN.json` {"cap":N,"voz":[ejecuciones],"trozos":16} → flujo u_capitulo → artefacto capitulo-N. Revisar la hoja y revision_NN.json, entregar al usuario y anotar aquí.
- Al final: unir los 12 en un solo video (versión entera).
## Capítulos entregados
(ninguno todavía)
- Voz: la primera ejecución se ahogó por memoria (generador + medidores juntos). Ahora `voz.py` genera y mide en procesos separados. Ejecución vigente: 52142561544 (tanda 3, 60 partes de 18 en 18). Si una parte falla, relanzar solo esa con "partes" y añadir la ejecución nueva a "voz" del capítulo.
- 25 notas al pie con títulos extranjeros se regraban aparte (rehechas.json, tanda 4, n=1): esa ejecución va en "extra" al lanzar cada capítulo con notas (2,4,5,6,8,9,12).
- Guiones gráficos: los 12 completos y APROBADOS (con tiempos estimados; volver a validar con los reales).
- Cadena probada en local con un tramo: render.py, unir.py. Pendiente de ver: sonido.py con duración real, retratos (lineas.py + hoja).
## Capítulos entregados
(ninguno todavía)
