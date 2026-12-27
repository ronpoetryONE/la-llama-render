# Estado
Leer antes de seguir. Rama `claude/gifted-shannon-yk4lbi`. Loop horario: trig_01XhCRVYtUEkSYKArBgJZmtZ (se borra solo tras entregar el video final y verificacion.md aprobada).
## Cómo funciona
- `lanzar/*`: al cambiar un archivo ahí y hacer push se dispara su workflow. `herramientas/bajar.sh <run> <carpeta> [patrón]` baja resultados.
- `anim/capNN.py`: `dibuja(t)`; `anim/ver.py <cap> salida.png t1 t2|cadaN` para revisar (entorno local ~/ma: manim 0.22.1, shapely, scipy).
- `voz/tiempos.json`: tiempos por palabra (hoy estimados con `voz/tiempos_estimados.py`; se reemplazan con los reales).
## Aprobado
- Rama limpia. Pruebas de CI de Manim, VoiceDesign, CustomVoice y Chatterbox (ejecución 52104969748).
- Guion: 106 frases, 1217 palabras; 4 citas idénticas al PDF.
## En curso
- 52105157989 referencia humana; 52105495480 audición (audios listos), medición en `medir`.
- Capítulos 1 a 11 en borrador, falta 12.
## Siguiente
- Elegir referencia y narrador; clips de identidad; narración con 5 tomas o más por frase.
