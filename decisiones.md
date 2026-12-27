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
- Todos superan a la referencia en UTMOS (3,4 a 3,8), así que decidió el acento: se contaron los fonemas ajenos al español latino de los lectores humanos.
- Gana n01, barítono documental de 45 años: 2,9 % de fonemas ajenos y la distribución más cercana a la humana. Los dos de CustomVoice tenían el mejor UTMOS o la mejor constancia de timbre, pero 6 y 10 % de fonemas ajenos, señal de acento extranjero.
- VoiceDesign cambia de timbre entre semillas (similitud de hablante entre 0,3 y 0,7). Por eso la identidad no sale de cinco clips sueltos: se generaron 300 candidatos, 60 por emoción, para quedarse con cinco de timbre coincidente.
