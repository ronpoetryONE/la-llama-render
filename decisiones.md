# Decisiones
Cada elección se tomó por calidad, sin consultar. Las cifras salen de las mediciones de `medir/`.

## Trabajo
- El repositorio trae un proyecto ajeno: se borró en el primer commit de esta rama, sin leerlo. `main` y las demás ramas quedaron intactas.
- El PDF no se subió porque trae correos personales. Tampoco se usa ningún correo en los commits.
- Cada capítulo es una función que dibuja el instante `t`. Así cualquier cuadro se revisa suelto y el render se reparte por rangos de cuadros entre ejecutores.
- El dibujo usa los objetos y la cámara de Manim Community 0.22.1. El brillo suave se aplica a cada cuadro después de dibujarlo, y el video se guarda sin submuestreo de color hasta el montaje.

## Guion
- 106 frases y 1217 palabras. Toda frase lleva su página. Las cuatro citas coinciden letra por letra con el PDF.
- Lo que interpreta De la Cruz Gil se narra como lectura suya («plantea que…»).
- La forma hablada escribe a la manera española los nombres difíciles: Éidos, Wíner, Jáinz Fon Férster, Níuton, autopoyésis. En pantalla y en los subtítulos aparece siempre la ortografía correcta.

## Referencia humana
- Nueve lecturas de LibriVox en español medidas en seis tramos de 50 s. Se descartaron las que pronuncian la z castellana (θ en 0,4 % o más de los fonemas: lu, mongope, lombardi y la segunda de Villarraza) y la de grabación dañada (roderick, UTMOS 1,7).
- Quedan cuatro, 20 minutos: milton, milton2, pineda y villarraza. El rango de tono, ritmo y pausas es el de sus 24 tramos de 50 s, y cada capítulo se mide en tramos equivalentes.
- Para la naturalidad se usa la vara más alta: la lectura con mejor UTMOS (milton2, media 3,36), no el promedio. La selección se hizo con las mediciones de la audición ya a la vista; por eso se escogió la vara más exigente.
- El rango de variación de tono es amplio porque Villarraza interpreta mucho más que los otros tres. En `verificacion.md` se informa también dónde queda la narración respecto de los tres lectores sobrios.

## Narrador
- Audición: 12 narradores (10 diseñados con VoiceDesign y 2 de CustomVoice), las mismas 10 frases, 2 tomas.
- Todos superan a la referencia en UTMOS (3,4 a 3,8), así que decidió el acento: se contaron los fonemas poco frecuentes (menos de 1 por mil) en los cuatro lectores humanos.
- Gana n01, barítono documental de 45 años: 2,9 % de fonemas ajenos (los demás, de 2,6 a 12,7 %) y la distribución más cercana a la humana. Los dos de CustomVoice tenían el mejor UTMOS o la mejor constancia de timbre, pero 6,1 y 10,3 %, señal de acento extranjero. En la narración terminada queda en 0,7 %.
- VoiceDesign cambia de timbre entre semillas (similitud de hablante entre 0,3 y 0,7). Por eso la identidad no sale de cinco clips sueltos: se generaron 300 candidatos, 60 por emoción, para quedarse con cinco de timbre coincidente.
- Transcripción de la audición (200 palabras por narrador): entre 0,5 y 3 % de diferencias en todos menos n11 (18 %, descartado). En n01 fueron 2,5 %, casi todas en «Heinz» y «Foerster».
- Los clips de identidad con una sola zeta castellana quedaron excluidos, aunque tuvieran mejor puntaje. Los cinco elegidos: calma 304, curiosidad 802, asombro 1102, duda 204, énfasis 1100; similitud de hablante entre ellos de 0,62 a 0,70.
- La voz de la narración la genera Qwen3-TTS Base a partir de esos clips. La mitad de las tomas usa la huella del clip de su emoción y la otra mitad la mezcla con el promedio de los cinco.

## Imagen y sincronía
- La sincronía se mide en el propio dibujo: `medir/gestos.py` registra cuándo arranca o llega cada movimiento y lo compara con la palabra. Al principio 36 de 260 gestos fallaban; se corrigieron todos.
- Se quitaron las palabras ancla que no nombraban un movimiento (cinco) de la lista de gestos.

## Duración: decisión del usuario
- La narración aprobada dura 9:40. El encargo pedía de 10 a 12 minutos; se había lanzado una segunda tanda de tomas más pausadas para llegar. El usuario indicó expresamente usar la primera («no importa si es menos, no la deseches por esos pocos segundos»), así que la segunda tanda se canceló.
- En el montaje, la escala de las pausas entre frases se ajusta por capítulo hasta que proporción, mediana y cantidad de pausas caen dentro del rango humano. En el capítulo 2 se eligió además la combinación de tomas con menos cortes internos.
- Después, al revisar los cuadros, se vio que los capítulos cerraban antes de que se leyera su última idea. Se dejaron 2,4 s de respiro musical al final de cada uno. Con la misma narración, el video quedó en 10:10, dentro de lo pedido.

## Tomas finales
- 1060 tomas: 10 por frase (el encargo pedía 5). Cada una se midió con las mismas herramientas que los lectores humanos.
- Los capítulos 1, 5 y 11 salieron apenas más rápidos que el lector humano más rápido (5,7 a 5,8 sílabas/s contra 5,65). Se cambiaron diez de sus tomas por otras más pausadas ya grabadas y se midió otra vez: 5,37 a 5,41. El capítulo 6 pasaba el límite por 0,004 sílabas/s y el control lo dejaba pasar por un margen de redondeo: se quitó el margen y se cambió una toma.
- «Autopoiesis» es la única palabra que el reconocedor de fonemas lee distinto cuando recibe el capítulo entero y bien cuando recibe la frase. La prueba válida es la frase recortada de la narración terminada, porque así se midieron también todas las tomas.

## Música, efectos y mezcla
- La música y los efectos salen de síntesis propia (`sonido/`), sin muestras ajenas. La música cambia de capítulo en capítulo con la historia y los efectos nacen de los mismos tiempos por palabra que mueven el dibujo.
- Un primer ensayo dejaba la música 21 dB bajo la voz y casi no se oía. Se subió 4 dB: queda a 17,4 dB, con margen sobre los 12 pedidos.

## Imagen final
- Se miraron todos los cuadros tomados cada segundo del primer render completo, se corrigieron juntos todos los fallos y se volvió a mirar el resultado. Los últimos arreglos: el pulso que se despegaba del hilo al abrir el título, el círculo que ya llegaba deformado al capítulo 10, el instante casi vacío antes de que vuelvan las fichas el pez que sacaba la cola del cuadro al girar y dos gestos que caían justo en 0,15 s.
- Los empalmes entre capítulos se comprueban comparando el último cuadro de uno con el primero del siguiente.
- El video se dibuja sin pérdida apreciable y se comprime una sola vez, con x264 crf 14.
