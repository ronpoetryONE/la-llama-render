"""Hoja para mirar objetos antes de usarlos. uso: ver_objetos.py nombre,nombre,... salida.png"""
import sys; sys.path.insert(0, "unamuno"); sys.argv, a = [sys.argv[0], "/tmp/claude-0/s/368022704366/scratchpad/ic"], sys.argv[1:]
import objetos, cairo, numpy as np
N = a[0].split(","); C = 8; s = 190; su = cairo.ImageSurface(cairo.FORMAT_RGB24, C * s, -(-len(N) // C) * s); c = cairo.Context(su); c.set_source_rgb(.035, .037, .045); c.paint()
for i, n in enumerate(N):
    F = objetos.figura(n); x, y = i % C * s, i // C * s; c.set_source_rgb(.6, .6, .6); c.set_font_size(12); c.move_to(x + 5, y + s - 6); c.show_text(n if F else "NO EXISTE " + n)
    if F:
        for P in F["p"]: c.move_to(x + s / 2 + P[0][0] * 150, y + 85 + P[0][1] * 150); [c.line_to(x + s / 2 + p[0] * 150, y + 85 + p[1] * 150) for p in P[1:]]
        c.set_source_rgb(.96, .94, .9); c.set_line_width(1.8); c.stroke()
su.write_to_png(a[1])
