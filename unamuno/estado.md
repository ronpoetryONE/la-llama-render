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

## Voz: por etapas (desde la tanda 5)
- La tanda de 60 partes murió por memoria (6 frases de 119 letras = 13,9 GB de 16) y no había guardado nada. Ahora: 240 partes en orden de capítulo, tandas de hasta 420 letras, 12 min de generar + medir por etapa, y un artefacto `uvoz-K-eNN` por etapa.
- Si algo muere: relanzar `lanzar/u_voz.json` con `"partes":[las que faltan]` y añadir la ejecución a `"previas":[[ejecución,partes],...]`; no se repite nada de lo aprobado.
- Las notas rehechas ya van incluidas en esta tanda; "extra" no hace falta. Capítulo: `{"cap":N,"voz":[[ejecución,240],...],"trozos":16}`.

## Falta grave
- Decirle la hora al usuario en UTC. Las horas van siempre en su hora local (regla en el AGENTS.md del proyecto de animaciones).

## CAMBIO DE VOZ (orden del usuario): voz rápida
- Ejecución de voz buena: 52153834752 (60 partes). Cada capítulo se lanza con `{"cap":N,"voz":[[52153834752,60]],"trozos":16}`. Capítulo 1: ejecución 52155501710.
- Entregados al usuario: 1 a 9, 11 y el libro entero compacto (ejecución 52163856291, que también guarda `libro-entero-1080p`, 4,5 GB). Faltan 10 (52164104488) y 12 (52164728057), solo por peso. El envío admite hasta 400 MiB: los capítulos 3 a 7 y 9 se recomprimen con `u_comprime.yml` (3-6: ejecución 52160460979); 8, 10, 11 y 12 se relanzaron livianos (52160477155, 52160488445, 52160501168, 52160512702).
- Todo el libro se narra con Kokoro em_alex (`u_voz_rapida.yml`, 60 partes). La voz anterior queda descartada: no mezclar ejecuciones viejas en "voz". Prioridad del usuario: lo visual y la rapidez.
- Libro entero: `u_entera.yml`, se lanza con `lanzar/u_entera.json` `{"kb":K,"caps":[{"c":1,"run":R,"tipo":"trozo|z","audio":A},...]}` cuando estén los 12: deja `libro-compacto` (540p, menos de 400 MiB, para enviar) y `libro-entero-1080p`.
