"""Efectos sutiles por síntesis, puestos en el instante exacto de los gestos (los mismos tiempos por palabra que usa la imagen).
uso: efectos.py <salida.wav>"""
import json, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
sys.path.insert(0, "anim"); from motor import Tiempos
SR = 48000; J = json.load(open("voz/tiempos.json")); FIN = J["capitulos"]["12"]["fin"]; N = int(FIN * SR); X = np.zeros((N, 2)); G = np.random.default_rng(3)
def ru(d, a, b): return sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), G.normal(size=int(d * SR)))
def tt(d): return np.arange(int(d * SR)) / SR
def golpe(p=0.): t = tt(.28); f = 340 * 2 ** (p / 12); return (np.sin(6.28 * f * t) * np.exp(-t * 38) + .5 * np.sin(6.28 * f * 2.7 * t) * np.exp(-t * 60) + ru(.28, 900, 4200) * np.exp(-t * 110) * .5) * .5
def grave(): t = tt(.7); return np.sin(6.28 * (62 * t + 3 * (1 - np.exp(-t * 18)))) * np.exp(-t * 6.5) * .6
def roce(d=.9, sube=True):
    t = tt(d); x = t / d; a, b = ru(d, 300, 900), ru(d, 1200, 3800); k = x if sube else 1 - x; return (a * (1 - k) + b * k * .7) * np.sin(np.pi * x) ** 1.6 * .42
def nota(m=81, d=1.6): t = tt(d); f = 440 * 2 ** ((m - 69) / 12); return (np.sin(6.28 * f * t) + .3 * np.sin(6.28 * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 3.4) * np.minimum(1, t / .004) * .22
def gliss(ms, paso=.07):
    x = np.zeros(int((len(ms) * paso + 1.6) * SR))
    for i, m in enumerate(ms): y = nota(m, 1.4) * .7; k = int(i * paso * SR); x[k:k + len(y)] += y
    return x
def apaga(): t = tt(1.1); return np.sin(6.28 * (420 * t - 150 * t ** 2)) * np.exp(-t * 3) * np.minimum(1, t / .02) * .22 + np.pad(roce(.8, False), (0, len(t) - int(.8 * SR))) * .5
def burbuja(p=0): t = tt(.16); return np.sin(6.28 * (380 * 2 ** (p / 12) * t + 1500 * t ** 2)) * np.sin(np.pi * t / .16) ** 2 * .30
def trazo(d=.8): t = tt(d); return ru(d, 2200, 6500) * (.5 + .5 * np.sin(6.28 * 9 * t + 2 * np.sin(5 * t))) * np.sin(np.pi * t / d) ** .7 * .13
def cincel(): t = tt(.5); return (np.sin(6.28 * 1850 * t) * np.exp(-t * 22) * .35 + np.sin(6.28 * 2930 * t) * np.exp(-t * 30) * .2 + ru(.5, 1500, 6000) * np.exp(-t * 90) * .4) * .5
def pon(x, t, g=1., pan=0.):
    i = int(t * SR); 
    if i < 0 or i >= N: return
    x = x[:N - i]; a = (pan + 1) * np.pi / 4; X[i:i + len(x), 0] += x * g * np.cos(a); X[i:i + len(x), 1] += x * g * np.sin(a)
P3, UP, DN = [74, 78, 81], [69, 74, 78, 81, 86], [86, 81, 78, 74, 69]
# (frase, palabra, n): sonido, ganancia, paneo, adelanto en segundos (para que el pico caiga en el gesto)
M = """1 f01 cae roce .5 -.4|1 f01 empuja golpe 0 -.3|1 f03 causa nota 81|1 f04 detrás trazo|1 f05 última roce .8|1 f05 primera golpe 3 .2|1 f06 Ricardo trazo|1 f07 Aristóteles trazo -.4|1 f07 cibernética trazo 0|1 f07 Maturana burbuja 0 .4
2 f01 movimiento roce|2 f02 lineal roce|2 f02 circular roce|2 f02 combinación roce|2 f04 Todo gliss|2 f04 movido golpe 0|2 f05 A nota 74 -.4|2 f05 empuja roce|2 f05 mueve golpe -2 .2|2 f06 pasado nota 69 -.4|2 f06 presente nota 76 .4|2 f07 nunca apaga|2 f08 causa nota 74 -.3|2 f08 efecto nota 81 .3|2 f09 flecha roce
3 f01 semilla burbuja 0|3 f02 árbol brote|3 f03 potencia trazo|3 f04 cumple brote|3 f04 acto gliss|3 f05 futuro nota 81|3 f05 presente nota 74|3 f06 mármol grave|3 f07 sale cincel|3 f08 paso roce|3 f09 esculpirse apaga|3 f09 mueva cincel
4 f02 cuatro gliss|4 f03 materia grave|4 f04 forma trazo|4 f05 motor cincel|4 f05 mano cincel|4 f06 final gliss|4 f06 plaza trazo|4 f07 intrínsecas roce|4 f08 extrínsecas roce|4 f09 cuatro gliss|4 f10 fundamental nota 76|4 f11 última nota 81|4 f11 futuro roce|4 f12 desaparecer apaga
5 f01 Newton roce|5 f02 perdió apaga|5 f03 medir golpe 5|5 f04 eficiente gliss|5 f04 empuja golpe 0|5 f05 apagando apaga|5 f05 final apaga|5 f07 universo roce|5 f07 verdad nota 74|5 f07 preciso golpe 7|5 f07 medible golpe 7|5 f07 ordenado golpe 7|5 f08 causa golpe 0
6 f01 vivos burbuja 0|6 f01 distinto brote|6 f02 dirigido golpe -3|6 f02 mueve roce|6 f03 Eidos gliss|6 f03 unifica roce|6 f04 entelequia nota 81|6 f05 posible trazo|6 f05 realidad brote|6 f06 giro roce|6 f07 cerrado trazo|6 f07 clausura gliss|6 f07 externas golpe -5
7 f01 círculo trazo|7 f02 A nota 69 -.5|7 f02 B nota 72 -.2|7 f02 C nota 76 .2|7 f02 D nota 79 .5|7 f03 curva roce|7 f03 vuelve gliss|7 f04 retroalimentación roce|7 f05 uróboro trazo|7 f05 cola golpe -4|7 f06 integran gliss|7 f07 aprender nota 76|7 f07 aprender2 nota 81|7 f07 cambio roce|7 f08 equilibrio nota 74
8 f01 falta nota 69|8 f02 Quién roce|8 f03 separado trazo|8 f04 segundo trazo|8 f05 dentro gliss|8 f06 participa burbuja 0|8 f06 huella trazo|8 f07 realmente nota 72|8 f08 construcciones golpe 2|8 f08 reflejos apaga|8 f09 sistema roce|8 f09 bucle gliss
9 f01 Maturana trazo|9 f02 vida brote|9 f03 acoplado burbuja -3|9 f04 perturba roce|9 f04 instrucciones golpe -3|9 f05 organismo burbuja 0|9 f05 respuesta burbuja 5|9 f06 clausura trazo|9 f06 intercambia burbuja 3|9 f07 importar golpe -3|9 f07 construirlas burbuja 4|9 f08 autopoiesis gliss|9 f09 distingue trazo|9 f10 mismo gliss|9 f11 tres gliss|9 f12 ameba burbuja 0|9 f13 humano nota 74|9 f13 significado nota 81|9 f14 familia nota 76|9 f14 sociedad gliss|9 f16 ascendente sube|9 f17 descendente baja
10 f01 copia trazo|10 f02 No apaga|10 f02 construye golpe 3|10 f02 significados gliss|10 f03 percibe roce|10 f04 externo nota 74 -.4|10 f04 interno nota 78 .4|10 f04 juntos gliss|10 f05 presa roce|10 f05 huir roce|10 f05 conocimiento nota 81|10 f06 cognitivos gliss|10 f07 conocer roce|10 f07 vivir2 gliss
11 f01 dos roce|11 f02 excluido apaga|11 f02 universo nota 69|11 f03 entrar burbuja 0|11 f04 abre roce|11 f04 multiverso gliss|11 f05 Ninguna nota 74|11 f06 lineal roce|11 f06 circular roce
12 f01 movimiento apaga|12 f01 ni apaga|12 f02 cambio roce|12 f02 cambiar gliss|12 f03 final nota 81 -.4|12 f03 círculo trazo|12 f03 encuentran gliss|12 f04 causa nota 74|12 f05 fichas golpe 0|12 f06 círculo roce|12 f06 comienzo golpe 0|12 f06 final golpe 5|12 f07 principio nota 74|12 f07 fin nota 81|12 f07 tiempo gliss"""
TS = {c: Tiempos(c) for c in range(1, 13)}; n = 0
for z in M.replace("\n", "|").split("|"):
    c, f, w, k, *r = z.split(); c = int(c); num = 1
    if w[-1].isdigit(): num = int(w[-1]); w = w[:-1]
    t = TS[c](f"c{c:02d}{f}", w, num) + TS[c].c["ini"]; v = [float(q) for q in r]; pan = v[1] if len(v) > 1 else 0.; a = 0
    if k == "golpe": x = golpe(v[0] if v else 0); g = .8
    elif k == "roce": x = roce(); a = .12; g = .55; pan = v[1] if len(v) > 1 else 0
    elif k == "nota": x = nota(v[0]); g = .8
    elif k == "trazo": x = trazo(); g = .8; pan = v[0] if v else 0
    elif k == "burbuja": x = burbuja(v[0]); g = .9; [pon(burbuja(v[0] + G.uniform(-4, 6)), t + .12 * (j + 1), .5 / (j + 1), G.uniform(-.5, .5)) for j in range(3)]
    elif k == "brote": x = gliss([62, 66, 69, 74, 78, 81], .11); g = .7; pon(roce(1.4), t, .4)
    elif k in ("gliss", "sube"): x = gliss(UP if k == "sube" else P3); g = .75
    elif k == "baja": x = gliss(DN); g = .75
    else: x = globals()[k](); g = .75
    pon(x, t - a, g, pan); n += 1
# caída de la fila: un golpe por ficha
T1 = TS[1]("c01f02", "siguiente")
for i in range(13): pon(golpe(i * .8 - 3), T1 + .2 * i + .33, .5 * .93 ** i, -.5 + .08 * i)
for c in range(2, 13): pon(roce(1.6), J["capitulos"][str(c)]["ini"] - .8, .30)   # paso de un capítulo al siguiente
m = int(1.6 * SR); q = np.arange(m) / SR; ir = G.normal(size=(m, 2)) * np.exp(-q * 4.2)[:, None]; ir /= np.sqrt((ir ** 2).sum(0)); W = np.stack([fftconvolve(X[:, i], ir[:, i])[:N] for i in (0, 1)], 1)
Y = X + .35 * W; Y *= .5 / np.abs(Y).max(); sf.write(sys.argv[1], Y, SR, subtype="PCM_24"); print(n, "gestos con sonido")
