# Estado del videolibro «El hombre eterno» (G. K. Chesterton)
Rama `claude/gifted-shannon-yk4lbi`, carpeta `eterno/`. Loop horario: trig_014bbcSK6FLrKyw78w3eMQmU (se borra al entregar todo).
## Encargo
- Libro completo en español, sin resumir ni añadir; traducción propia desde el original de 1925 (el usuario la aprobó). Todo lo demás, como el de Unamuno: líneas blancas sobre negro, sin mano, voz em_alex, cada capítulo apenas esté comprobado y al final el libro entero.
- Trabajo autónomo hasta el final. Español, sin emojis, commits sin firmas de IA. Horas en la hora local del usuario.
## Unidades (16)
1 nota preliminar e introducción · 2-9 primera parte, I-VIII · 10-15 segunda parte, I-VI · 16 conclusión y apéndices.
## Pasos
1. Traducción: `texto/orig/NN.txt` -> `texto/es/NN.txt` según `GUIA_TRADUCCION.md`; `revisa_traduccion.py NN` debe decir APROBADO. Luego revisión cruzada.
2. Herramientas: copiar las de `unamuno/` a `eterno/`, preparar `libro.json` y pronunciaciones.
3. Voz (Actions). 4. Guiones gráficos. 5. Encuadre con tiempos reales. 6. Dibujo. 7. Comprobar y entregar. 8. Libro entero.
## Avance
- Paso 1 en curso.

## Avance (último)
- Traducción: 16 de 16 unidades, con segunda revisión, APROBADO. `libro.json` con 4.818 frases y «habla».
- Voz: flujo e_voz_rapida 52175759410 (60 partes). Al terminar: bajar partes, montar con `montar_voz.py`, correr `encuadre.py` con tiempos reales y corregir guiones ANTES de dibujar.
- Retratos: 226 listos (`retratos.json`).
- Guiones gráficos: los 16 escritos y APROBADOS. Capítulos lanzados a dibujar: ver `lanzar/e_cap*.json`; corridas: 1=52177131691, 3=52177772827, 5=52177820876, 4=52177890146, 2=52178008184.
- Luego: `lanzar/e_capNN.json` con {"cap":N,"voz":[[52175759410,60]],"trozos":16}, revisar y entregar uno a uno; al final el libro entero.
- Entregados: las 16 partes. Libro entero: corrida 52187565925 (e_entera), compacto comprobado y entregado; el de 1080p comprobado (artefacto libro-entero-1080p). TERMINADO: no queda nada pendiente. Los capítulos 13 a 16 se relanzaron: la música solo tenía tonos para 12.
