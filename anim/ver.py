"""Cuadros sueltos para revisar: ver.py <cap> <salida.png> t1 t2 ... (hoja de contactos) — ancho por ANCHO (640)"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from motor import *; from PIL import Image, ImageFilter, ImageChops, ImageDraw; import importlib
W = int(os.environ.get("ANCHO", 640)); config.pixel_width, config.pixel_height = W, W * 9 // 16
def brillo(im):
    k = im.width / 1920; b = im.point(lambda v: max(0, v - 28)).filter(ImageFilter.GaussianBlur(13 * k)).point(lambda v: int(v * .42)); return ImageChops.screen(im, b)
def saca(mod, t):
    from manim.camera.camera import Camera
    c = Camera(pixel_width=W, pixel_height=W * 9 // 16, frame_height=8, frame_width=8 * 16 / 9, background_color=FONDO); c.reset()
    c.capture_mobjects(cuadro(mod, t)); return brillo(Image.fromarray(c.pixel_array[:, :, :3]))
if __name__ == "__main__":
    mod = importlib.import_module(f"cap{int(sys.argv[1]):02d}"); ts = sys.argv[3:]
    if ts and ts[0].startswith("cada"): p = float(ts[0][4:]); ts = np.arange(.0, mod.T.dur, p)
    ts = [float(x) for x in ts]; ims = [saca(mod, x) for x in ts]; n = int(os.environ.get("COL", 3 if len(ims) > 1 else 1))
    H = W * 9 // 16; f = Image.new("RGB", (n * W, -(-len(ims) // n) * H)); d = ImageDraw.Draw(f)
    for i, m in enumerate(ims): f.paste(m, (i % n * W, i // n * H)); d.text((i % n * W + 6, i // n * H + 4), f"{ts[i]:.2f}", fill="#888")
    f.save(sys.argv[2])
