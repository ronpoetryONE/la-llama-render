"""Personas dibujadas a línea: esqueleto con ángulos, ropa y objetos. Cada pose tiene dos fotogramas clave y se mueve entre ellos.
Ángulos en grados: 0 abajo, 90 hacia donde mira, 180 arriba. Altura de una persona de pie: 100; el piso está en y = 0 y hacia arriba es negativo."""
import math, functools, numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
d = lambda a: np.array([math.sin(math.radians(a)), math.cos(math.radians(a))])
# tronco, cabeza, brazo atrás (codo, mano), brazo delante, pierna atrás, pierna delante
P = dict(
 pie=((0,0,-14,-6,14,8,-13,-9,13,9),(1,2,-17,-9,17,12,-13,-9,13,9)), camina=((6,2,-32,-12,34,52,-28,-42,24,12),(6,2,26,46,-24,-8,22,10,-26,-44)), corre=((16,4,-60,20,56,130,-50,-100,58,-8),(16,4,50,120,-58,18,56,-10,-46,-96)),
 piensa=((4,12,-20,40,38,158,-12,-8,13,9),(6,16,-22,42,40,160,-12,-8,13,9)), duda=((0,14,-40,-140,40,140,-13,-9,13,9),(0,-10,-46,-128,46,128,-13,-9,13,9)), habla=((3,0,-16,-4,60,112,-13,-9,13,9),(3,4,-16,0,74,84,-13,-9,13,9)), senala=((4,2,-18,-8,92,92,-13,-9,14,9),(5,2,-18,-8,86,86,-13,-9,14,9)), predica=((2,-4,-120,-150,120,150,-9,-6,9,6),(3,-2,-108,-162,112,138,-9,-6,9,6)),
 grita=((-4,-10,-130,-165,130,165,-14,-10,14,10),(-6,-14,-138,-172,138,172,-14,-10,14,10)), clama=((-10,-22,170,176,150,164,-8,-6,9,6),(-13,-26,176,180,156,170,-8,-6,9,6)), mira=((-5,-24,-15,-5,16,8,-13,-9,13,9),(-6,-29,-15,-5,16,8,-13,-9,13,9)), reza=((8,16,30,128,36,132,-11,-8,11,8),(10,20,30,130,36,134,-11,-8,11,8)),
 arrodilla=((8,14,34,126,40,130,-4,-92,82,2),(11,20,34,128,40,132,-4,-92,82,2)), postrado=((68,30,60,96,66,100,-12,-96,20,-92),(72,34,60,98,66,102,-12,-96,20,-92)), llora=((14,34,26,150,34,158,-11,-8,11,8),(18,40,26,152,34,160,-11,-8,11,8)), sentado=((2,4,-10,34,14,60,78,2,86,4),(4,8,-10,36,14,62,78,2,86,4)), lee=((8,24,20,84,28,94,78,2,86,4),(10,28,20,86,28,96,78,2,86,4)), escribe=((16,26,24,86,40,76,78,2,86,4),(16,26,24,86,44,88,78,2,86,4)),
 pensador=((26,24,40,100,60,168,74,-4,84,2),(28,28,40,100,60,168,74,-4,84,2)), abatido=((30,46,36,20,44,24,70,-6,80,0),(34,50,36,20,44,24,70,-6,80,0)), yace=((90,2,96,96,84,84,-90,-90,-86,-90),(90,2,96,96,84,84,-90,-90,-86,-90)), duerme=((86,8,110,140,60,100,-84,-60,-96,-70),(84,10,110,140,60,100,-84,-60,-96,-70)), cae=((-50,-20,-150,-120,150,120,60,20,80,50),(-58,-26,-130,-160,130,165,70,30,60,20)),
 empuja=((34,6,84,92,88,96,-40,-34,30,-22),(38,8,82,92,86,96,-30,-36,44,-16)), carga=((28,10,-150,140,150,160,-18,-26,26,-8),(32,12,-150,140,150,160,-10,-30,34,-14)), trepa=((14,-10,150,172,120,176,-20,-60,70,-10),(14,-10,120,176,150,172,40,-24,20,-50)), lucha=((14,2,60,130,86,100,-34,-24,38,6),(20,4,80,96,56,128,-34,-26,42,2)), abraza=((10,6,74,86,82,94,-10,-6,8,6),(13,9,74,88,82,96,-10,-6,8,6)), da=((8,4,-14,-4,70,82,-13,-9,14,9),(12,6,-14,-4,76,88,-13,-9,14,9)), pide=((8,-8,60,104,68,110,-13,-9,13,9),(11,-12,60,110,68,116,-13,-9,13,9)),
 alegre=((-2,-8,-140,-160,140,160,-24,-8,24,8),(2,8,-156,-172,156,172,-14,-20,14,20)), baila=((-6,6,-110,-170,60,140,-10,-6,50,-20),(6,-6,-60,-140,110,170,-50,20,10,6)), salta=((4,-6,-130,-160,130,160,-40,-90,50,-40),(4,-8,-145,-170,145,170,-30,-70,40,-20)), huye=((20,-20,60,120,-40,30,-50,-96,56,-4),(20,-16,-44,30,58,120,54,-6,-46,-92)), firme=((0,0,-6,-3,6,3,-3,-2,3,2),(0,1,-6,-3,6,3,-3,-2,3,2)), brazoscruzados=((0,4,-24,70,24,-70,-13,-9,13,9),(1,7,-24,70,24,-70,-13,-9,13,9)), manocorazon=((2,8,-14,-6,30,-112,-13,-9,13,9),(3,12,-14,-6,30,-114,-13,-9,13,9)),
 miraabajo=((8,34,-12,-2,14,10,-11,-8,11,8),(10,40,-12,-2,14,10,-11,-8,11,8)), tapaoidos=((0,10,-130,150,130,-150,-13,-9,13,9),(2,16,-130,150,130,-150,-13,-9,13,9)), saluda=((0,2,-14,-6,140,170,-13,-9,13,9),(0,2,-14,-6,140,130,-13,-9,13,9)), cava=((24,16,40,60,56,70,-22,-18,28,2),(36,22,34,50,50,58,-22,-18,32,-4)), siembra=((10,8,-10,40,70,60,-20,-26,22,8),(12,10,-10,40,100,96,-20,-26,22,8)), martilla=((10,8,30,80,150,170,-14,-10,16,8),(20,14,30,80,60,80,-14,-10,16,8)), rey=((-2,-4,-20,-10,50,20,78,2,86,4),(-2,-6,-20,-10,54,24,78,2,86,4)), conquista=((6,-4,-30,-80,160,170,-30,-10,60,4),(6,-6,-30,-80,166,176,-30,-10,60,4)), encadenado=((14,30,30,20,34,24,-13,-9,13,9),(18,36,34,24,38,28,-13,-9,13,9)), aplaude=((2,2,50,110,56,116,-13,-9,13,9),(2,2,40,122,66,102,-13,-9,13,9)), rema=((24,6,70,86,76,90,76,20,84,10),(-14,0,40,120,46,124,76,20,84,10)))
def cap(a, b, w): return LineString([a, b]).buffer(w, quad_segs=6)
def pose(n, x):
    a, b = P[n]; f = (1 - math.cos(2 * math.pi * x)) / 2; return [p + (q - p) * f for p, q in zip(a, b)]
def cuerpo(n, x=0., ropa=(), nino=False, cara=None):
    """devuelve (partes, anclas): partes = [(polígono, relleno negro, trazo)], anclas = cabeza, manos, piso"""
    ropa = tuple(ropa) + (("corona",) if n == "rey" and "corona" not in ropa else ()) + (("mazo",) if n == "martilla" else ()) + (("cadena",) if n == "encadenado" else ())
    t, h, a1, a2, b1, b2, c1, c2, e1, e2 = pose(n, x); H = np.array([0., 0.]); up = d(180 - t); N = H + up * 31; K = N + d(180 - t - h) * 15.5; r = 12 if not nino else 15
    S = N - up * 4.5; A1 = S + d(a1) * 16; A2 = A1 + d(a2) * 15; B1 = S + d(b1) * 16; B2 = B1 + d(b2) * 15; C1 = H + d(c1) * 21; C2 = C1 + d(c2) * 21; E1 = H + d(e1) * 21; E2 = E1 + d(e2) * 21
    q = d(90 - t); T = Polygon([S + q * 9, S - q * 9, H - q * 6.5, H + q * 6.5]).buffer(2.4, quad_segs=6); cab = Point(*K).buffer(r, quad_segs=10)
    pie = lambda z, w: Polygon([z + [-4.3, 3.6], z + [-4.3, -2], z + [2.5, -2], z + [8.5, 1.4], z + [8.5, 3.6]]).buffer(.6) if abs(math.cos(math.radians(w))) > .45 else Point(*z).buffer(3.2)
    atras = [unary_union([cap(S, A1, 3.8), cap(A1, A2, 3.4), Point(*A2).buffer(4.1)])]; ab = [unary_union([cap(H, C1, 4.6), cap(C1, C2, 4.3), pie(C2, c2)]), unary_union([cap(H, E1, 4.6), cap(E1, E2, 4.3), pie(E2, e2)])]
    if "tunica" in ropa or "falda" in ropa or "habito" in ropa:
        ex = [C2, E2, C1, E1]; m = "falda" in ropa; pts = [S + q * 8, S - q * 8] if not m else [H + up * 6 + q * 6, H + up * 6 - q * 6]
        fal = unary_union([Point(*z).buffer(9 if i < 2 and not m else 8.5) for i, z in enumerate(ex if not m else ex[2:])] + [Point(*z).buffer(1.5) for z in pts]).convex_hull; dob = max(abs((c1 - c2 + 180) % 360 - 180), abs((e1 - e2 + 180) % 360 - 180)) > 38
        if dob and not m:   # con las rodillas dobladas la tela sigue el muslo y luego la pierna; asoman los pies
            hu = lambda Z: unary_union([Point(*z).buffer(w) for z, w in Z]).convex_hull; fal = unary_union([hu([(H, 9), (C1, 8), (E1, 8)] + [(z, 1.5) for z in pts]), hu([(C1, 8), (C1 + (C2 - C1) * .78, 7.5)]), hu([(E1, 8), (E1 + (E2 - E1) * .78, 7.5)])]).buffer(3).buffer(-3)
        ab = [unary_union(ab)] if m or dob else ab; cen = unary_union([T, fal])
        if cen.geom_type != "Polygon": cen = cen.convex_hull
    else: cen = unary_union([T] + ab); ab = []
    bra = unary_union([cap(S, B1, 3.8), cap(B1, B2, 3.4), Point(*B2).buffer(4.1)])
    L = [("p", x) for x in atras + ab + [cen]] + [("p", bra), ("p", cab)]; an = dict(cabeza=K, r=r, mano=B2, mano2=A2, cuello=N, q=d(90 - t - h), up=d(180 - t - h), codo=B1)
    U, V, R = an["up"], an["q"], r
    o = lambda *z: np.array([K + U * v * R + V * u * R for u, v in z])
    if cara:   # ojos y boca sencillos, hacia donde mira
        for v in (.18, .62): c0 = K + V * R * v + U * R * .12; L.append(("d", c0, 1.05))
        cu = dict(alegre=-.16, triste=.16, sereno=-.04, miedo=0, grito=0)[cara]; w = np.linspace(-1, 1, 7)
        if cara in ("grito", "miedo"): L.append(("l", np.array([K + V * R * (.42 + .17 * math.cos(z)) + U * R * (-.42 + (.24 if cara == "grito" else .13) * math.sin(z)) for z in np.linspace(0, 6.3, 12)])))
        else: L.append(("l", np.array([K + V * R * (.42 + .3 * z) + U * R * (-.42 + cu * (1 - z * z) - cu * .3) for z in w])))
    if "barba" in ropa: L.append(("p", Polygon(o((-.82,-.3),(-.4,-.72),(.1,-.84),(.6,-.78),(.98,-.22),(1.02,-.85),(.72,-1.5),(.2,-1.9),(-.35,-1.55),(-.78,-.95))))); L.append(("l", o((-.2,-1.0),(0,-1.45)))); L.append(("l", o((.42,-1.0),(.38,-1.5))))
    if "pelo" in ropa: L.append(("l", o((-.9,.3),(-1.35,-.3),(-1.3,-1.2),(-.9,-1.7)))); L.append(("l", o((-1.05,.1),(-1.1,-.8),(-.8,-1.4)))); L.append(("l", o((.2,.95),(-.4,.75),(-.85,.15))))
    if "corona" in ropa: L.append(("p", Polygon(o((-.85,.55),(-1,1.5),(-.5,1.05),(0,1.7),(.5,1.05),(1,1.5),(.85,.55)))))
    if "sombrero" in ropa: L.append(("p", Polygon(o((-1.6,.5),(1.6,.5),(1.6,.72),(.8,.76),(.7,1.7),(-.7,1.7),(-.8,.76),(-1.6,.72)))))
    if "birrete" in ropa: L.append(("p", Polygon(o((-1.5,.95),(0,1.45),(1.5,.95),(0,.5))))); L.append(("l", o((1.5,.95),(1.55,.1))))
    if "halo" in ropa: a = np.linspace(0, 2 * math.pi, 26); L.append(("o", np.array([K + U * R * (1.5 + .28 * math.sin(w)) + V * R * 1.05 * math.cos(w) for w in a])))
    if "mitra" in ropa: L.append(("p", Polygon(o((-.8,.5),(-.95,1.3),(0,2.3),(.95,1.3),(.8,.5))))); L.append(("l", o((0,.6),(0,2)))); L.append(("l", o((-.4,1.3),(.4,1.3))))
    if "capucha" in ropa: L.append(("l", o((.55,.95),(-.2,1.4),(-1.2,.8),(-1.35,-.6),(-.7,-1.3))))
    if "gafas" in ropa:
        for v in (.12, .68): L.append(("l", np.array([K + V * R * (v + .22 * math.cos(w)) + U * R * (.12 + .22 * math.sin(w)) for w in np.linspace(0, 6.4, 13)])))
        L.append(("l", o((-.95,.2),(-.1,.14))))
    if "alas" in ropa:
        for s in (-1, 1): z = [S + np.array(v) * [s, 1] for v in ((4,0),(20,-22),(40,-30),(36,-12),(28,4),(14,12),(4,8))]; L.insert(0, ("p", Polygon(z).buffer(1.2))); L.insert(1, ("l", np.array([z[1] + [0, 6], z[4]])))
    if "casco" in ropa: L.append(("p", Polygon(o((-1.05,-.1),(-1.05,.5),(-.6,1.05),(0,1.2),(.6,1.05),(1.05,.5),(1.25,.2),(.5,.2))))); L.append(("l", o((0,1.2),(-.3,1.9),(-1.2,1.6))))
    if "baston" in ropa: g = max(C2[1], E2[1]) + 3; L.append(("l", np.array([B2 + [-3, -5], B2 + [1, -7], B2 + [3, -4], [B2[0] + 4, g]])))
    if "cadena" in ropa:   # eslabones de la muñeca a la bola de hierro
        g = max(C2[1], E2[1]) + 3; Z = np.array([B2 + (np.array([B2[0] + 34, g - 9]) - B2) * u + np.array([0, 9 * math.sin(math.pi * u)]) for u in np.linspace(.04, .9, 7)]); v = Z[-1] - Z[0]; k = math.atan2(v[1], v[0])
        for i, z in enumerate(Z): L.append(("l", np.array([z + [5.2 * math.cos(w) * math.cos(k) - (2.8 if i % 2 else 1.) * math.sin(w) * math.sin(k), 5.2 * math.cos(w) * math.sin(k) + (2.8 if i % 2 else 1.) * math.sin(w) * math.cos(k)] for w in np.linspace(0, 6.2832, 13)])))
        L.append(("p", Point(B2[0] + 38, g - 9).buffer(9)))
    if "mazo" in ropa:   # el martillo prolonga el antebrazo
        v = (B2 - B1) / np.hypot(*(B2 - B1)); w = np.array([-v[1], v[0]]); L.append(("l", np.array([B2 - v * 4, B2 + v * 17]))); L.append(("p", Polygon([B2 + v * 14 - w * 8, B2 + v * 14 + w * 8, B2 + v * 23 + w * 8, B2 + v * 23 - w * 8])))
    if "lanza" in ropa: L.insert(0, ("l", np.array([B2 + [-3, 40], B2 + [4, -52]]))); L.insert(1, ("l", np.array([B2 + [0, -46], B2 + [4.4, -58], B2 + [8, -46], B2 + [0, -46]])))
    if "libro" in ropa: L.append(("p", Polygon([B2 + [-2, -8], B2 + [7, -5], B2 + [16, -8], B2 + [16, 4], B2 + [7, 7], B2 + [-2, 4]]))); L.append(("l", np.array([B2 + [7, -5], B2 + [7, 7]])))
    if "cruz" in ropa: L.append(("l", np.array([B2 + [0, 8], B2 + [0, -18]]))); L.append(("l", np.array([B2 + [-6, -11], B2 + [6, -11]])))
    if "vela" in ropa: L.append(("p", Polygon([B2 + [-2, 0], B2 + [2, 0], B2 + [2, -11], B2 + [-2, -11]]))); L.append(("o", np.array([B2 + [0, -12], B2 + [2.6, -16], B2 + [0, -22], B2 + [-2.6, -16], B2 + [0, -12]])))
    if "pluma" in ropa: L.append(("l", np.array([B2 + [-1, 3], B2 + [5, -9], B2 + [11, -17], B2 + [8, -7], B2 + [3, -3]])))
    ex = [e for e in L if e[0] == "p"]; g = max(e[1].bounds[3] for e in ex); return L, g, an
