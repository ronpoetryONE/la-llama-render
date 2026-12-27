# Estado
Leer antes de seguir. Rama `claude/gifted-shannon-yk4lbi`. Loop horario eliminado tras la entrega.
## Cómo funciona
- `lanzar/*`: al cambiar un archivo ahí y hacer push se dispara su workflow. `herramientas/bajar.sh <run> <carpeta> [patrón]` baja resultados.
- `anim/capNN.py`: `dibuja(t)`; `anim/ver.py <cap> salida.png t1 t2|cadaN` para revisar (entorno local ~/ma: manim 0.22.1, shapely, scipy).
- `voz/tiempos.json`: tiempos por palabra (hoy estimados con `voz/tiempos_estimados.py`; se reemplazan con los reales).
## Aprobado
- Rama limpia. Pruebas de CI de Manim, VoiceDesign, CustomVoice y Chatterbox (ejecución 52104969748).
- Guion: 106 frases, 1217 palabras; 4 citas idénticas al PDF.
- Narrador n01 y sus cinco clips de identidad (`voz/identidad/`). Gestos: 255 a 0,15 s o menos con tiempos estimados (`medir/gestos.py`).
- Narración definitiva por capítulo dentro del rango humano (última corrección: toma de c06f01, control sin margen).
- Los 12 capítulos dibujados, mirados cuadro por cuadro y corregidos.
- Película montada y verificada: ejecución 52130330930, artefactos `pelicula` (140 MB) y `liviana` (56 MB). Todos los criterios aprobados en verificacion.md.
## Siguiente
Nada pendiente: entregado.
