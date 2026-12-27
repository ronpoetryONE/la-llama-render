"""Descarga un modelo de ModelScope verificando tamaños; Hugging Face queda de respaldo.
uso: descargar.py <repo_modelscope> <destino> [--hf repo_hf] [--solo patron ...] [--sin patron ...]"""
import argparse, fnmatch, os, sys, time, json, urllib.request, urllib.parse, subprocess

def get(u):
    for i in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "curl/8"}), timeout=60))
        except Exception as e: err = e; time.sleep(5 * (i + 1))
    raise err

def lista_ms(repo):
    d = get(f"https://modelscope.cn/api/v1/models/{repo}/repo/files?Recursive=true&Revision=master")
    return [(f["Path"], f["Size"], f"https://modelscope.cn/models/{repo}/resolve/master/{urllib.parse.quote(f['Path'])}")
            for f in d["Data"]["Files"] if f["Type"] == "blob"]

def lista_hf(repo):
    d = get(f"https://huggingface.co/api/models/{repo}/tree/main?recursive=true")
    return [(f["path"], f["size"], f"https://huggingface.co/{repo}/resolve/main/{urllib.parse.quote(f['path'])}")
            for f in d if f["type"] == "file"]

def baja(url, dst, size):
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    for i in range(8):
        if os.path.exists(dst) and os.path.getsize(dst) == size: return True
        if os.path.exists(dst) and os.path.getsize(dst) > size: os.remove(dst)
        subprocess.run(["curl", "-sSL", "--fail", "-C", "-", "--connect-timeout", "30", "--speed-limit", "20000",
                        "--speed-time", "60", "-o", dst, url])
        if os.path.exists(dst) and os.path.getsize(dst) == size: return True
        time.sleep(4 * (i + 1))
    return False

a = argparse.ArgumentParser(); a.add_argument("repo"); a.add_argument("dst"); a.add_argument("--hf")
a.add_argument("--solo", nargs="*"); a.add_argument("--sin", nargs="*", default=[]); a = a.parse_args()
fuentes = ([(lista_ms, a.repo)] if a.repo != "-" else []) + [(lista_hf, a.hf or a.repo)]
for f, r in fuentes:
    try:
        fs = [x for x in f(r) if not (a.solo and not any(fnmatch.fnmatch(x[0], p) for p in a.solo))
              and not any(fnmatch.fnmatch(x[0], p) for p in a.sin)]
        if not fs: raise RuntimeError("sin archivos")
        t = time.time()
        if all(baja(u, os.path.join(a.dst, p), s) for p, s, u in fs):
            print(f"{r}: {len(fs)} archivos, {sum(s for _, s, _ in fs)/1e9:.2f} GB verificados en {time.time()-t:.0f} s desde {f.__name__}")
            sys.exit(0)
    except Exception as e: print("falló", f.__name__, r, repr(e))
sys.exit("no se pudo descargar " + a.repo)
