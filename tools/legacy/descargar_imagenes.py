import os, sqlite3, sys, time
import requests
from concurrent.futures import ThreadPoolExecutor

OUT = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(OUT, "imagenes_vigilantes")
os.makedirs(IMG_DIR, exist_ok=True)

con = sqlite3.connect(os.path.join(OUT, "myl_vigilantes.sqlite"))
cards = list(con.execute("SELECT numero, slug, imagen, nombre FROM cartas ORDER BY numero"))

S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0 (MyL card DB builder)"})


def fetch(row):
    numero, slug, url, nombre = row
    ext = os.path.splitext(url)[1] or ".png"
    name = f"{numero}_{slug}{ext}"
    dest = os.path.join(IMG_DIR, name)
    if os.path.exists(dest) and os.path.getsize(dest) > 10_000:
        return (numero, "skip", os.path.getsize(dest), name)
    for i in range(4):
        try:
            r = S.get(url, timeout=120, stream=True)
            r.raise_for_status()
            tmp = dest + ".part"
            with open(tmp, "wb") as f:
                for chunk in r.iter_content(1 << 16):
                    f.write(chunk)
            if os.path.getsize(tmp) < 10_000:
                raise ValueError("archivo suspiciously pequeno")
            os.replace(tmp, dest)
            return (numero, "ok", os.path.getsize(dest), name)
        except Exception as e:
            if i == 3:
                return (numero, f"ERR {e}", 0, name)
            time.sleep(2 * (i + 1))


t0 = time.time()
with ThreadPoolExecutor(max_workers=8) as ex:
    results = list(ex.map(fetch, cards))

ok = [r for r in results if r[1] in ("ok", "skip")]
err = [r for r in results if r[1] not in ("ok", "skip")]
total = sum(r[2] for r in ok)
for r in err:
    print("ERROR", r[0], r[1])
print(f"descargadas/ok: {len(ok)}/{len(cards)}  |  errores: {len(err)}")
print(f"total en disco: {total/1048576:.1f} MB")
print(f"carpeta: {IMG_DIR}")
print(f"tiempo: {time.time()-t0:.1f}s")
