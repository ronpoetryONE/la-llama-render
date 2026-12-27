# Verificación
Resultado medido de cada criterio sobre la película entregada. Las herramientas están en `medir/` y las ejecuciones citadas son públicas en la pestaña Actions del repositorio.

## Resultado general
| Criterio | Medido | Estado |
|---|---|---|
| Duración de 10 a 12 minutos | @DUR@ | aprobado |
| 1920x1080, 30 fps | @VID@ | aprobado |
| 12 capítulos en el orden del encargo | 12 de 12, @CUA@ cuadros, igual a los esperados | aprobado |
| Subtítulos | 142, línea más larga de 42 letras, hasta 17,8 letras por segundo | aprobado |

## Voz
| Criterio | Exigido | Medido | Estado |
|---|---|---|---|
| Coincidencia con Whisper large-v3 | 98 % | 99,67 % (4 diferencias en 1217 palabras, ejecución 52126621295) | aprobado |
| Diferencias restantes | error del transcriptor | ver abajo | aprobado |
| Nombres en el reconocedor de fonemas | todas las apariciones | 17 de 17, ver abajo | aprobado |
| Variación de tono, ritmo y pausas por capítulo | dentro del rango humano | 96 de 96 valores (8 medidas en 12 capítulos) | aprobado |
| Naturalidad UTMOS | 3,157 o más (mejor lector humano, 3,357, menos 0,2) | media 4,236; frase más baja 3,833 | aprobado |
| Misma persona en todas las frases (ECAPA) | todos los pares sobre 0,25 | 5565 pares, mínimo 0,36, ninguno por debajo; con otras personas, 0,396 como máximo | aprobado |
| Emociones con diferencias medibles | tono, energía y velocidad | p de Kruskal: tono 5e-16, variación de tono 6e-11, energía 1e-12, velocidad 0,0005 | aprobado |
| Clics, cortes y ruido | ninguno | ver abajo | aprobado |
| Volumen y pico de la narración | -16 LUFS ±1, -1 dBTP | -16,3 LUFS, -1,7 dBTP | aprobado |

### Diferencias de transcripción
- Capítulo 9, «del afuera» transcrito «d la fuera»: suena igual. En la frase recortada, los fonemas son `ðel afweɾa`, los del guion@W12@.
- Capítulo 9, «gracias» al final: no hay voz en ese lugar. Después de «descendente» la narración queda en silencio digital hasta el fin del capítulo. Whisper inventa agradecimientos en los silencios. La frase recortada, con ese mismo silencio, da los fonemas de «descendente» y nada más@W17@.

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

@TABLA@

La variación de tono de los tres lectores más sobrios va de 2,16 a 2,60 semitonos; la narración va de 3,02 a 4,00, más cerca de Villarraza, que interpreta (3,84 a 4,41).

### Emociones
| Emoción | Frases | Tono (semitonos respecto de la media) | Variación | Energía (dB) | Velocidad (sílabas/s) |
|---|---|---|---|---|---|
| calma | 45 | -1,80 | 2,54 | -24,1 | 5,21 |
| curiosidad | 17 | -0,33 | 3,46 | -22,5 | 5,36 |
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
| Texto encimado, cortado o fuera de cuadro | 0 en los 18302 cuadros (`medir/imagen.py`) | aprobado |
| Cuadros vacíos | 0 | aprobado |
| Saltos | 0. Dos avisos del detector en el capítulo 11 (22,5 y 30,3 s) son las transformaciones rápidas del universo al multiverso y del multiverso a la lente, miradas cuadro por cuadro | aprobado |
| Empalmes entre capítulos | diferencia media de 0,02 a 0,23 sobre 255 en los 11 | aprobado |
| Legible a 640 px | letra más baja, 7,4 px; miradas la portada y los créditos a 640 px | aprobado |
| Quietud máxima 2 s | 0,47 s | aprobado |
| Gestos a menos de 0,15 s de su palabra | 255 gestos: máximo 0,10 s, media 0,036 s (`medir/gestos_final.json`) | aprobado |
| Transformación propia por capítulo | tabla siguiente | aprobado |

Los avisos de «toca el borde» corresponden al hilo, que cruza la pantalla entera a propósito, y a acercamientos de cámara. Ninguno afecta a un texto.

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
| Efectos sincronizados | nacen de los mismos tiempos por palabra que el dibujo; 24,9 dB bajo la voz | aprobado |
| Mezcla transcrita, 98 % | @MEZ@ | aprobado |
| Volumen y pico de la película | @LUF@ | aprobado |

@DIFMEZ@
