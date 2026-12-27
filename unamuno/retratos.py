"""Baja un retrato de cada persona nombrada en el libro, solo si su licencia es dominio público o CC0. uso: retratos.py <salida>"""
import json, sys, time, os, re, urllib.request, urllib.parse, urllib.error
P = """unamuno:Miguel de Unamuno|kant:Immanuel Kant|spinoza:Baruch Spinoza|kierkegaard:Søren Kierkegaard|pascal:Blaise Pascal|descartes:René Descartes|hume:David Hume|hegel:Georg Wilhelm Friedrich Hegel|nietzsche:Friedrich Nietzsche|schopenhauer:Arthur Schopenhauer|butler:Joseph Butler|newman:John Henry Newman|rousseau:Jean-Jacques Rousseau|leopardi:Giacomo Leopardi|senancour:Étienne Pivert de Senancour|marcoaurelio:Marcus Aurelius|agustin:Augustine of Hippo|tomas:Thomas Aquinas|lutero:Martin Luther|teresa:Teresa of Ávila|juancruz:John of the Cross|loyola:Ignatius of Loyola|cervantes:Miguel de Cervantes|calderon:Pedro Calderón de la Barca|dante:Dante Alighieri|shakespeare:William Shakespeare|byron:Lord Byron|tennyson:Alfred, Lord Tennyson|browning:Robert Browning|carlyle:Thomas Carlyle|spencer:Herbert Spencer|james:William James|bergson:Henri Bergson|platon:Plato|aristoteles:Aristotle|socrates:Socrates|homero:Homer|ciceron:Cicero|tacito:Tacitus|lucrecio:Lucretius|seneca:Seneca the Younger|plotino:Plotinus|pindaro:Pindar|sofocles:Sophocles|esquilo:Aeschylus|virgilio:Virgil|heraclito:Heraclitus|pablo:Paul the Apostle|tertuliano:Tertullian|atanasio:Athanasius of Alexandria|harnack:Adolf von Harnack|ritschl:Albrecht Ritschl|schleiermacher:Friedrich Schleiermacher|swedenborg:Emanuel Swedenborg|carducci:Giosuè Carducci|mazzini:Giuseppe Mazzini|vico:Giambattista Vico|lamennais:Hugues Felicité Robert de Lamennais|goethe:Johann Wolfgang von Goethe|flaubert:Gustave Flaubert|stendhal:Stendhal|whitman:Walt Whitman|wordsworth:William Wordsworth|vinet:Alexandre Vinet|channing:William Ellery Channing|berkeley:George Berkeley|balmes:Jaime Balmes|donoso:Juan Donoso Cortés|quental:Antero de Quental|amiel:Henri-Frédéric Amiel|bossuet:Jacques-Bénigne Bossuet|fenelon:François Fénelon|cournot:Antoine Augustin Cournot|darwin:Charles Darwin|lamarck:Jean-Baptiste Lamarck|galileo:Galileo Galilei|bruno:Giordano Bruno|bacon:Francis Bacon|leibniz:Gottfried Wilhelm Leibniz|fichte:Johann Gottlieb Fichte|haeckel:Ernst Haeckel|maquiavelo:Niccolò Machiavelli|savonarola:Girolamo Savonarola|boecio:Boethius|boehme:Jakob Böhme|marlowe:Christopher Marlowe|milton:John Milton|comte:Auguste Comte|napoleon:Napoleon|robespierre:Maximilien Robespierre|calvino:John Calvin|erasmo:Erasmus|francisco:Francis of Assisi|catalina:Catherine of Siena|boccaccio:Giovanni Boccaccio|petrarca:Petrarch|vigny:Alfred de Vigny|lenau:Nikolaus Lenau|kleist:Heinrich von Kleist|cowper:William Cowper|ganivet:Ángel Ganivet|menendezpelayo:Marcelino Menéndez y Pelayo|joaquincosta:Joaquín Costa|machado:Antonio Machado|croce:Benedetto Croce|mach:Ernst Mach|avenarius:Richard Avenarius|windelband:Wilhelm Windelband|voltaire:Voltaire|diderot:Denis Diderot|hipocrates:Hippocrates|aristofanes:Aristophanes|jenofonte:Xenophon|pizarro:Francisco Pizarro|cortes:Hernán Cortés|colon:Christopher Columbus|oliveiramartins:Joaquim Pedro de Oliveira Martins|cromwell:Oliver Cromwell|gounod:Charles Gounod|laplace:Pierre-Simon Laplace|cauchy:Augustin-Louis Cauchy|franklin:Benjamin Franklin|krause:Karl Christian Friedrich Krause|leonxiii:Pope Leo XIII|pionono:Pope Pius IX|loisy:Alfred Loisy|renan:Ernest Renan|holberg:Ludvig Holberg|quevedo:Francisco de Quevedo|lope:Lope de Vega|manrique:Jorge Manrique|tauler:Johannes Tauler|kempis:Thomas à Kempis|eckart:Meister Eckhart|ruysbroeck:John of Ruusbroec|escoto:Johannes Scotus Eriugena|dunsescoto:Duns Scotus|buenaventura:Bonaventure|origenes:Origen|clemente:Clement of Alexandria|michelet:Jules Michelet|tolstoi:Leo Tolstoy|strindberg:August Strindberg|holmes:Oliver Wendell Holmes Sr.|hartmann:Eduard von Hartmann|weizsacker:Karl Heinrich Weizsäcker|rohde:Erwin Rohde|horacio:Horace|plinio:Pliny the Younger|cousin:Victor Cousin|maistre:Joseph de Maistre|malebranche:Nicolas Malebranche|melanchthon:Philip Melanchthon|spener:Philipp Spener|francke:August Hermann Francke|oetinger:Friedrich Christoph Oetinger|velazquez:Diego Velázquez|desanctis:Francesco de Sanctis|thomson:James Thomson (poet, born 1834)|campanella:Tommaso Campanella|pomponazzi:Pietro Pomponazzi|vives:Juan Luis Vives|isabel:Isabella I of Castile|felipeii:Philip II of Spain|carlosi:Charles V, Holy Roman Emperor""".split("|")
o = sys.argv[1]; os.makedirs(o, exist_ok=True); UA = {"User-Agent": "retratos-dominio-publico/1.0"}; J = {}
def pide(u, j=True):
    for i in range(6):
        try:
            d = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read(); return json.loads(d) if j else d
        except Exception as e: time.sleep(4 * (i + 1)); x = e
    print("fallo", u[:120], x); return None
T = dict(l.split(":", 1) for l in P); HAY = set(json.load(open("unamuno/retratos.json"))); T = {k: v for k, v in T.items() if k not in HAY}   # solo los que faltan
t0 = time.time(); Q = list(T.items())
def lote(host, **k): d = pide(f"https://{host}/w/api.php?" + urllib.parse.urlencode(dict(action="query", format="json", **k))); return (d or {}).get("query", {})
def guarda(): json.dump(J, open(f"{o}/licencias.json", "w"), ensure_ascii=False, indent=1)
F = {}
for i in range(0, len(Q), 40):   # por lotes: unas pocas consultas en vez de cientos
    q = lote("en.wikipedia.org", redirects=1, titles="|".join(t for _, t in Q[i:i + 40]), prop="pageimages", piprop="name", pilimit=50); m = {x["from"]: x["to"] for c in ("normalized", "redirects") for x in q.get(c, [])}; g = {p["title"]: p.get("pageimage") for p in q.get("pages", {}).values()}
    for k, t in Q[i:i + 40]:
        for _ in range(3): t = m.get(t, t)
        if g.get(t): F[k] = g[t]
        else: print(k, "sin imagen")
    time.sleep(2)
L = list(F.items()); U = {}
for i in range(0, len(L), 40):
    q = lote("commons.wikimedia.org", titles="|".join("File:" + f for _, f in L[i:i + 40]), prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=960); g = {p["title"].replace(" ", "_"): p.get("imageinfo") for p in q.get("pages", {}).values()}
    for k, f in L[i:i + 40]:
        ii = g.get(("File:" + f).replace(" ", "_"))
        if not ii: print(k, "no está en Commons"); continue
        m = ii[0].get("extmetadata", {}); lic = m.get("LicenseShortName", {}).get("value", ""); autor = re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", ""))[:120].strip()
        ok = bool(re.search(r"public domain|cc0|^pd|no restrictions", lic, re.I)); J[k] = dict(archivo=f, licencia=lic, autor=autor, usable=ok, bajado=False); U[k] = ii[0].get("thumburl") or ii[0]["url"]; print(k, lic, ok, flush=True)
    time.sleep(2)
for k in [k for k, _ in Q if not J.get(k, {}).get("usable")]:   # sin licencia libre: se busca otra imagen de dominio público con su nombre en el título
    ap = re.sub(r" of .*| the .*", "", T[k]).split()[-1].lower(); q = lote("commons.wikimedia.org", generator="search", gsrsearch=f"{T[k]} portrait engraving filetype:bitmap", gsrnamespace=6, gsrlimit=15, prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=960)
    for p in sorted(q.get("pages", {}).values(), key=lambda p: p.get("index", 99)):
        m = p["imageinfo"][0].get("extmetadata", {}); lic = m.get("LicenseShortName", {}).get("value", "")
        if ap in p["title"].lower() and re.search(r"public domain|cc0|^pd|no restrictions", lic, re.I): J[k] = dict(archivo=p["title"], licencia=lic, autor=re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", ""))[:120].strip(), usable=True, bajado=False); U[k] = p["imageinfo"][0]["thumburl"]; print(k, "otra:", p["title"]); break
    time.sleep(2)
guarda(); print(len(Q), "personas", len(F), "con imagen", sum(v["usable"] for v in J.values()), "usables", flush=True); pend = [k for k in U if J[k]["usable"]]; esp = 1.5
while pend and time.time() - t0 < 1500:
    k = pend.pop(0)
    try: d = urllib.request.urlopen(urllib.request.Request(U[k], headers=UA), timeout=40).read(); open(f"{o}/{k}.jpg", "wb").write(d); J[k]["bajado"] = True; esp = max(1.5, esp * .8)
    except urllib.error.HTTPError as e: pend.append(k); h = e.headers.get("Retry-After", ""); esp = min(60, max(esp * 2, float(h) if h.isdigit() else 0)); print(k, e.code, "espera", esp, flush=True)
    except Exception as e: pend.append(k); print(k, e, flush=True)
    time.sleep(esp)
guarda(); print("bajados", sum(v["bajado"] for v in J.values()), "sin bajar", pend)
