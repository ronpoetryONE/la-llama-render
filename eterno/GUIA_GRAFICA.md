# Guion gráfico del videolibro
Una línea por frase del capítulo, en orden, sin saltarse ninguna. La voz lee el libro entero; el dibujo, línea de tiza sobre negro, lo hace ver. Estilo de referencia: CSLewisDoodle (cada idea tiene su dibujo en el momento en que se nombra, los dibujos se acumulan en un lienzo y casi no hay texto).

## Sintaxis
`u01f0005: p.pie~nino @nace ; -> ; p.llora @sufre ; -> ; i.tombstone~oro *1.2 @muere | i.meal @come ; cabeza(i.brain) @piensa`
- `;` separa dibujos de una fila, `|` abre otra fila, `//` comenta. `@palabra` = se traza cuando se dice esa palabra (tal cual aparece en el texto leído, «habla»; `@palabra#2` = segunda vez). Sin `@`, se reparte solo entre los vecinos; el primero sin `@` sale al empezar.
- `u01f0006 +: ...` suma a la viñeta anterior (misma idea que sigue; solo dentro del mismo párrafo).
- `p.<pose>[.ropa][.ropa]` persona. Poses: pie camina corre piensa duda habla senala predica grita clama mira reza arrodilla postrado llora sentado lee escribe pensador abatido yace duerme cae empuja carga trepa lucha abraza da pide alegre baila salta huye firme brazoscruzados manocorazon miraabajo tapaoidos saluda cava siembra martilla rey conquista encadenado aplaude rema. Ropa: tunica falda habito barba pelo corona sombrero birrete halo mitra capucha gafas alas casco baston lanza libro cruz vela pluma. Caras (modificador): ~alegre ~triste ~sereno ~miedo ~grito. `~nino` = niño. Miran a la derecha; `~espejo` = a la izquierda.
- `i.<nombre>` objeto. Los nombres, en inglés, están en `eterno/objetos.txt` (búscalos con grep; `python eterno/ver_objetos.py a,b,c hoja.png` para mirarlos). Mira siempre los que no conozcas: el nombre engaña.
- `r.<clave>` retrato a línea de la persona real. Claves: las que tiene `eterno/retratos.json` (`python -c "import json;print(*json.load(open('eterno/retratos.json')))"`). Si la persona no está, dibújala con `p.*` y su atributo.
- `t.<texto_con_guiones>` rótulo corto a mano (palabra clave, nombre, latín o griego; máximo 26 letras).
- Relaciones: `->` `<-` `<->` `=` `!=` `vs` `+` `...` `?` `!`
- Contenedores: `nube(...)` pensamiento o sueño, `globo(...)` lo que alguien dice, `marco(...)` cuadro o escena, `corazon(...)`, `cabeza(...)`, `circulo(...)`. Dentro van pocos dibujos (1 a 3).
- Modificadores: `~oro` (acento: lo esencial de la frase, a lo más uno por viñeta) `~azul` (raro) `~tacha` `~late` `~tiembla` `~flota` `~gira` `~cae` `~sube` `~crece` `~apaga` `~lleno`. Tamaño: `*1.3`.

## Cómo pensar cada viñeta
1. Lee el párrafo entero antes de dibujar. Dibuja **lo que la frase quiere decir**, no la primera palabra. Una idea abstracta se vuelve escena: «la razón mata la esperanza» = `cabeza(i.brain) -> i.candle-flame~apaga`.
2. Quien ve sin sonido debería adivinar de qué va. Prefiere personas haciendo algo, y relaciones entre dibujos, antes que una fila de objetos sueltos.
3. Un mismo concepto conserva su dibujo en todo el capítulo (hambre de inmortalidad, razón, corazón, Dios, conciencia, muerte), pero varía pose y composición para no repetir. Dios: `i.sun`, `i.sunbeams`, o nube de luz; nunca un anciano salvo que el texto lo diga. Jesús: `p.predica.tunica.pelo.barba`, sin caricatura. Respeto total por lo religioso.
4. Cita a alguien: su retrato la primera vez que aparece, y luego puede hablar con `globo(...)`.
5. Entre 2 y 6 dibujos por frase según su duración. En frases de más de 6 segundos, 3 o más. Nunca deje pasar más de 5 segundos sin trazo nuevo, y el primero va en las primeras palabras.
6. Varía: a veces una sola figura grande (`*1.5`), a veces dos filas, a veces una escena en `marco(...)`.
7. Poco texto: rótulo solo cuando la palabra misma es el tema. Nunca frases enteras. En español, latín o griego como en el libro.
8. Citas bibliográficas («capítulo tres, párrafo dos»): libro con el rótulo del título abreviado, sumado a la viñeta anterior con `+`.
9. Frases-título: `t.` grande con un dibujo que anuncie el tema. Notas del autor: libro o pluma y retrato si lo hay.
