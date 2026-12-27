# Verificación
Resultado medido de cada criterio sobre la película entregada. Las herramientas están en `medir/` y las ejecuciones citadas son públicas en la pestaña Actions del repositorio.

## Resultado general
| Criterio | Medido | Estado |
|---|---|---|
| Duración de 10 a 12 minutos | 610,8 s (10:10,8) | aprobado |
| 1920x1080, 30 fps | 1920x1080, 30/1, H.264, 18324 cuadros; audio AAC de 48 kHz | aprobado |
| 12 capítulos en el orden del encargo | 12 de 12, 18324 cuadros, igual a los esperados | aprobado |
| Subtítulos | 142, línea más larga de 42 letras, hasta 17,8 letras por segundo | aprobado |

## Voz
| Criterio | Exigido | Medido | Estado |
|---|---|---|---|
| Coincidencia con Whisper large-v3 | 98 % | 99,59 % (5 diferencias en 1217 palabras, ejecución 52129387771) | aprobado |
| Diferencias restantes | error del transcriptor | ver abajo | aprobado |
| Nombres en el reconocedor de fonemas | todas las apariciones | 17 de 17, ver abajo | aprobado |
| Variación de tono, ritmo y pausas por capítulo | dentro del rango humano | 96 de 96 valores (8 medidas en 12 capítulos) | aprobado |
| Naturalidad UTMOS | 3,157 o más (mejor lector humano, 3,357, menos 0,2) | media 4,236; frase más baja 3,833 | aprobado |
| Misma persona en todas las frases (ECAPA) | todos los pares sobre 0,25 | 5565 pares, mínimo 0,36, ninguno por debajo; con otras personas, 0,395 como máximo | aprobado |
| Emociones con diferencias medibles | tono, energía y velocidad | p de Kruskal: tono 5e-16, variación de tono 7e-11, energía 8e-13, velocidad 0,0006 | aprobado |
| Clics, cortes y ruido | ninguno | ver abajo | aprobado |
| Volumen y pico de la narración | -16 LUFS ±1, -1 dBTP | -16,3 LUFS, -1,7 dBTP | aprobado |

### Diferencias de transcripción
- Capítulo 9, «del afuera» transcrito «d la fuera»: suena igual. En la frase recortada, los fonemas son `ðel afweɾa`, los del guion.
- Capítulo 9, «gracias» al final: no hay voz en ese lugar. Después de «descendente» la narración queda en silencio digital hasta el fin del capítulo. Whisper inventa agradecimientos en los silencios. La frase recortada, con ese mismo silencio, da los fonemas de «descendente» y nada más (ejecución 52127872977, donde Whisper tampoco escribe «gracias»).

- Capítulo 6, «interior» escrito dos veces: el segundo dura 0,08 s según Whisper y tiene confianza 0,11; no cabe una palabra. En la frase recortada aparece una sola vez, en Whisper y en los fonemas.

### Nombres
| Palabra | Apariciones | Fonemas medidos |
|---|---|---|
| Maturana | 8 de 8 | matuɾana |
| Eidos | 2 de 2 | eðos, con diptongo comprobado en los formantes: F1 baja de 451 a 260 Hz y F2 sube de 1940 a 2440 Hz antes de la d |
| Entelequia | 2 de 2 | entelekja |
| Uróboro | 1 de 1 | uɾoβoɾo |
| Von Foerster | 1 de 1 | fonfeɾsteɾ |
| Wiener | 1 de 1 | wineɾ |
| Autopoiesis | 1 de 1 | aʊtopojesis |
| Autopoiéticos | 1 de 1 | aʊtopojetikos |

«Autopoiesis»: al medir el capítulo 9 entero, el reconocedor puso `e` donde va la primera `i` (autopojeses). En la frase recortada de la narración terminada esa `i` sale con confianza 1,00. Es el mismo audio, y Whisper también escribe «autopoiesis».

### Prosodia por capítulo
Rango humano: 24 tramos de cuatro lectores de LibriVox, 20 minutos.

| Medida | Rango humano | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Variación de tono (st) | 2,16 a 4,41 | 3,02 | 3,65 | 3,62 | 3,50 | 3,54 | 4,00 | 3,48 | 3,70 | 3,56 | 3,49 | 3,44 | 3,95 |
| Rango de tono (st) | 6,95 a 14,07 | 9,95 | 11,72 | 12,21 | 11,82 | 11,84 | 13,88 | 11,40 | 11,83 | 11,54 | 11,24 | 11,26 | 13,12 |
| Sílabas/s hablando | 4,04 a 5,65 | 5,39 | 5,15 | 5,40 | 5,15 | 5,41 | 5,62 | 5,06 | 5,58 | 5,35 | 5,45 | 5,37 | 5,27 |
| Sílabas/s total | 3,38 a 4,53 | 4,30 | 4,08 | 4,31 | 4,11 | 4,31 | 4,49 | 3,99 | 4,45 | 4,27 | 4,42 | 4,46 | 4,21 |
| Proporción de pausa | 0,13 a 0,22 | 0,20 | 0,21 | 0,20 | 0,20 | 0,20 | 0,20 | 0,21 | 0,20 | 0,20 | 0,19 | 0,17 | 0,20 |
| Pausa mediana (s) | 0,31 a 0,47 | 0,39 | 0,37 | 0,42 | 0,38 | 0,34 | 0,44 | 0,37 | 0,35 | 0,43 | 0,45 | 0,45 | 0,39 |
| Pausa máxima (s) | 0,61 a 1,53 | 0,62 | 0,70 | 0,73 | 0,63 | 0,72 | 0,85 | 0,75 | 0,78 | 0,73 | 0,83 | 0,74 | 0,68 |
| Pausas por minuto | 19,22 a 33,89 | 29,67 | 32,60 | 26,69 | 32,36 | 32,89 | 24,71 | 30,07 | 30,55 | 26,64 | 24,95 | 21,61 | 28,05 |

La variación de tono de los tres lectores más sobrios va de 2,16 a 2,60 semitonos; la narración va de 3,02 a 4,00, más cerca de Villarraza, que interpreta (3,84 a 4,41).

### Emociones
| Emoción | Frases | Tono (semitonos respecto de la media) | Variación | Energía (dB) | Velocidad (sílabas/s) |
|---|---|---|---|---|---|
| calma | 45 | -1,80 | 2,54 | -24,1 | 5,21 |
| curiosidad | 17 | -0,42 | 3,45 | -22,6 | 5,35 |
| asombro | 17 | 0,95 | 3,54 | -20,8 | 5,21 |
| duda | 7 | 0,37 | 3,33 | -21,9 | 5,53 |
| énfasis | 20 | 2,74 | 3,33 | -22,5 | 5,75 |

### Limpieza (`medir/limpieza.json`)
- Clics: el detector cuenta también las consonantes explosivas. La narración da de 4,8 a 45,6 por minuto; los lectores humanos, de 0 a 61,2. En las zonas calladas, donde un clic se oiría, el mayor salto entre muestras es 0,014 de la escala.
- Ruido: 125 dB entre la voz y el fondo de las pausas; las lecturas humanas, de 43 a 78 dB.
- Finales: las 106 frases bajan 108 dB o más antes de la siguiente. Las caídas más bruscas se revisaron una por una: son las oclusiones de la p, la t y la k dentro de la última palabra.
- Sílabas repetidas: ninguna en la transcripción.

## Imagen
| Criterio | Medido | Estado |
|---|---|---|
| Cuadros mirados | uno por segundo, los 12 capítulos completos | aprobado |
| Texto encimado, cortado o fuera de cuadro | 0 en los 18324 cuadros (`medir/imagen.py`) | aprobado |
| Cuadros vacíos | 0 | aprobado |
| Saltos | 0. Dos avisos del detector en el capítulo 11 (22,5 y 30,3 s) son las transformaciones rápidas del universo al multiverso y del multiverso a la lente, miradas cuadro por cuadro | aprobado |
| Empalmes entre capítulos | diferencia media de 0,02 a 0,23 sobre 255 en los 11 | aprobado |
| Legible a 640 px | letra más baja, 7,4 px; miradas la portada y los créditos a 640 px | aprobado |
| Quietud máxima 2 s | 0,47 s | aprobado |
| Gestos a menos de 0,15 s de su palabra | 255 gestos: máximo 0,10 s, media 0,036 s (`medir/gestos_final.json`) | aprobado |
| Transformación propia por capítulo | tabla siguiente | aprobado |

Los avisos de «toca el borde» corresponden al hilo, que cruza la pantalla entera a propósito, al mar, la cuadrícula y las partículas, a acercamientos de cámara y a figuras que entran en escena (`medir/bordes.py`, todos los cuadros). Ninguno afecta a un texto.

| Capítulo | Transformación |
|---|---|
| 1 | Las fichas caídas se levantan y se cierran en círculo; el círculo se abre en el hilo del título |
| 2 | El hilo da lugar a A y B, y su influencia se vuelve una flecha que no regresa |
| 3 | La semilla contiene el árbol en puntos y lo cumple; el bloque descubre la estatua |
| 4 | Una estatua se multiplica en cuatro miradas y vuelve a ser una, con lo intrínseco dentro y lo extrínseco fuera |
| 5 | Cuatro causas cuelgan como un péndulo de Newton y se apagan hasta que queda la eficiente |
| 6 | Partículas sueltas se unen en un pez alrededor de su Eidos; su nado cierra un círculo |
| 7 | La línea a, b, c, d se curva, se cierra y se vuelve uróboro |
| 8 | Quien mira aparece dentro de lo que mira, una y otra vez |
| 9 | El círculo se vuelve célula, y la célula, ameba, ser humano y sociedad |
| 10 | El círculo se vuelve cabeza; el árbol de fuera no entra, se construye otro dentro |
| 11 | Un universo se abre en siete, cada uno con su observador, y se juntan en una lente |
| 12 | La flecha se curva en cambio del cambio; las fichas del inicio quedan en círculo |

## Fidelidad
| Criterio | Medido | Estado |
|---|---|---|
| Página por afirmación | 106 de 106 frases con página (`guion/guion.md`) | aprobado |
| Respaldo en esa página | en 93 frases, la mitad o más de las palabras de contenido están en la página citada; las otras 13 son preguntas o enlaces, revisadas a mano contra el texto | aprobado |
| Citas letra por letra | 4 de 4 idénticas al PDF (`guion/compilar.py`) | aprobado |
| Lectura del autor | se narra como suya: «De la Cruz Gil plantea que…», «según el artículo…» | aprobado |
| Créditos | autor, artículo, revista, DOI, licencia CC BY-NC 3.0 CL, herramientas, música y «Video sin fines comerciales» | aprobado |

## Sonido
| Criterio | Medido | Estado |
|---|---|---|
| Música original por síntesis | `sonido/musica.py`, sin muestras ajenas | aprobado |
| Música 12 dB o más bajo la voz | 17,4 dB | aprobado |
| Efectos sincronizados | nacen de los mismos tiempos por palabra que el dibujo; 24,8 dB bajo la voz | aprobado |
| Mezcla transcrita, 98 % | 99,26 % (9 diferencias en 1217 palabras, ejecución 52130330930) | aprobado |
| Volumen y pico de la película | -16,0 LUFS y -3,3 dBTP, medidos en `pelicula.mp4` | aprobado |

Diferencias en la mezcla:
- Capítulo 4, «gracias por ver el video»: aparece a los 60 s, casi 2 s después de la última palabra, donde solo hay música. Es otra frase inventada por Whisper en un silencio; en la narración sin música el capítulo da 0 diferencias.
- Capítulo 7, «uróboros» por «uróboro»: en la narración sin música da «uróboro», y los fonemas son uɾoβoɾo, sin s.
- Capítulo 9, «del afuera» y «d la fuera»: suena igual, como se explicó arriba.

## Película montada
- Los 22 trozos se compararon con la película en su lugar exacto: diferencia media máxima de 0,07 sobre 255. La película contiene justo los cuadros revisados.
