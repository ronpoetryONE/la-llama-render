# Estado
Leer antes de seguir. Rama `claude/gifted-shannon-yk4lbi`. Loop horario: trig_01XhCRVYtUEkSYKArBgJZmtZ (se borra solo tras entregar el video final y verificacion.md aprobada).
## Cómo funciona
- `lanzar/*`: al cambiar un archivo ahí y hacer push se dispara su workflow. `herramientas/bajar.sh <run> <carpeta> [patrón]` baja resultados.
- `anim/capNN.py`: `dibuja(t)`; `anim/ver.py <cap> salida.png t1 t2|cadaN` para revisar (entorno local ~/ma: manim 0.22.1, shapely, scipy).
- `voz/tiempos.json`: tiempos por palabra (hoy estimados con `voz/tiempos_estimados.py`; se reemplazan con los reales).
## Aprobado
- Rama limpia. Pruebas de CI de Manim, VoiceDesign, CustomVoice y Chatterbox (ejecución 52104969748).
- Guion: 106 frases, 1217 palabras; 4 citas idénticas al PDF.
- Narrador n01 y sus cinco clips de identidad (`voz/identidad/`). Gestos: 255 a 0,15 s o menos con tiempos estimados (`medir/gestos.py`).
## En curso
- 52111239272 terminada: 1060 tomas; elegidas y montadas, pero duran 9:43 (faltan segundos). Segunda tanda más pausada en curso (semillas 11 a 20, `voz/identidad_lenta`).
- Los 12 capítulos en borrador, revisados y corregidos.
## Siguiente
1. `voz/elegir.py <audios> <mediciones>`; repetir frases malas con `voz/narracion.py <tomas> <semilla> <frases>`; `voz/montar.py`.
2. Medir la narración por capítulo (`lanzar/medir.json` con run 0 y patron voz/narracion).
3. `medir/gestos.py` con tiempos reales; `lanzar/render.json`; `medir/imagen.py`; mirar todas las hojas.
4. `lanzar/montaje.json` {"runs":[...]}; verificacion.md; entregar; borrar el loop.
