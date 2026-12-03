import json, os, sqlite3, time, sys
import requests
from urllib.parse import quote

BASE = "https://api.myl.cl"
ED_SLUG = "ayd_vigilantes"
OUT = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(OUT, ".cache_vigilantes")
os.makedirs(CACHE, exist_ok=True)
S = requests.Session()
S.headers.update({"User-Agent": "Mozilla/5.0 (MyL card DB builder)"})


def get(url, tries=4):
    for i in range(tries):
        try:
            r = S.get(url, timeout=40)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(1.5 * (i + 1))


def get_profile(slug):
    """Perfil de carta, con cache en disco para poder reanudar."""
    safe = "".join(ch if ch.isalnum() else "_" for ch in slug)
    f = os.path.join(CACHE, safe + ".json")
    if os.path.exists(f):
        try:
            with open(f, encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:
            pass
    data = get(f"{BASE}/cards/profile/{ED_SLUG}/{quote(slug, safe='')}")
    with open(f, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False)
    return data


def search_name(slug):
    """Recupera el nombre con mayusculas/acentos correctos via busqueda."""
    for q in (slug.replace("_", " "), slug.replace("_", " ").replace(",", "")):
        try:
            j = S.post(f"{BASE}/cards/search", data={"entry": q}, timeout=30).json()
        except Exception:
            continue
        for c in j.get("cards") or []:
            if c.get("edition_slug") == ED_SLUG and c.get("slug") == slug:
                return c.get("name")
        time.sleep(0.2)
    return None


ed = get(f"{BASE}/cards/edition/{ED_SLUG}")
assert ed.get("status") == "OK", ed
edition = ed["edition"]
cards = ed["cards"]
print(f"Edicion: {edition['title']} | slug={edition['slug']} | id={edition['id']}")
print(f"Cartas listadas: {len(cards)}")

byid = lambda rows: {str(r["id"]): r["name"] for r in (rows or [])}
race_map, type_map, rar_map = byid(ed["races"]), byid(ed["types"]), byid(ed["rarities"])
print(f"Mapas -> races={len(race_map)} types={len(type_map)} rarities={len(rar_map)}")

rows = []
for n, c in enumerate(cards, 1):
    slug = c["slug"]
    try:
        p = get_profile(slug)
    except Exception as e:
        print(f"  [perfil no disponible] {slug}: {e}")
        p = {}
    d = p.get("details") or {}
    illus = p.get("illustrator")
    illus_names = []
    if isinstance(illus, list):
        illus_names = [i.get("name") if isinstance(i, dict) else str(i) for i in illus]
    elif isinstance(illus, dict):
        illus_names = [illus.get("name", "")]
    elif illus:
        illus_names = [str(illus)]

    vf = p.get("valid_formats") or {}
    kw = p.get("keywords") or []
    if isinstance(kw, dict):
        kw = list(kw.values())
    kw_names = [k.get("name", "") if isinstance(k, dict) else str(k) for k in kw]

    errata = p.get("errata")
    errata_txt = ""
    if errata:
        if isinstance(errata, list):
            errata_txt = " | ".join(
                (e.get("text") if isinstance(e, dict) else str(e)) or "" for e in errata
            )
        elif isinstance(errata, dict):
            errata_txt = errata.get("text") or ""
        else:
            errata_txt = str(errata)

    race_slug = ""
    for r in ed["races"]:
        if str(r["id"]) == str(c.get("race")):
            race_slug = r["slug"]
            break

    nombre = d.get("name") or c.get("name")
    if not d:
        # la API no tiene ficha de perfil para esta carta: recuperamos el nombre
        nombre = search_name(slug) or nombre

    race_name = d.get("race") or race_map.get(str(c.get("race"))) or "Sin Raza"
    if not vf:
        vf = {}  # formatos desconocidos: quedan NULL en la DB

    # /cards/edition no devuelve is_imperire; se toma del perfil de la carta
    if p.get("edition"):
        edition.update({k: v for k, v in p["edition"].items() if v not in (None, "")})

    edid = d.get("edid") or c.get("edid")
    rows.append(
        {
            "id": d.get("id") or c.get("id"),
            "numero": edid,
            "edicion_id": edition["id"],
            "edicion": edition["title"],
            "edicion_slug": edition["slug"],
            "nombre": nombre,
            "slug": slug,
            "tipo": d.get("type") or type_map.get(str(c.get("type")), c.get("type")),
            "raza": race_name,
            "raza_slug": race_slug,
            "rareza": d.get("rarity") or rar_map.get(str(c.get("rarity")), c.get("rarity")),
            "coste_oro": d.get("cost") if d.get("cost") not in (None, "") else c.get("cost"),
            "fuerza": d.get("damage") if d.get("damage") not in (None, "") else c.get("damage"),
            "habilidad": d.get("ability") or c.get("ability") or "",
            "sabores": d.get("flavour") or c.get("flavour") or "",
            "palabras_clave": "; ".join(kw_names),
            "ilustrador": "; ".join(x for x in illus_names if x),
            "errata": errata_txt,
            "f_empire": bool(vf["empire"]) if "empire" in vf else None,
            "f_vcr": bool(vf["vcr"]) if "vcr" in vf else None,
            "f_infantry": bool(vf["infantry"]) if "infantry" in vf else None,
            "f_primera_era": bool(vf["first_era"]) if "first_era" in vf else None,
            "f_unified": bool(vf["unified"]) if "unified" in vf else None,
            "imagen": f"{BASE}/static/cards/{edition['id']}/{edid}.png",
            "url_tor": f"https://tor.myl.cl/cartas/{ED_SLUG}/{quote(slug, safe='/')}",
            "perfil_ok": bool(d),
        }
    )
    if n % 25 == 0:
        print(f"  {n}/{len(cards)}")
    time.sleep(0.06)

rows.sort(key=lambda r: (r["numero"] is None, r["numero"] or ""))

json_path = os.path.join(OUT, "myl_vigilantes_cards.json")
with open(json_path, "w", encoding="utf-8") as f:
    json.dump({"edicion": edition, "cartas": rows}, f, ensure_ascii=False, indent=2)

import csv

cols = list(rows[0].keys())
csv_path = os.path.join(OUT, "myl_vigilantes_cards.csv")
with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(rows)

db_path = os.path.join(OUT, "myl_vigilantes.sqlite")
if os.path.exists(db_path):
    os.remove(db_path)
con = sqlite3.connect(db_path)
con.executescript(
    """
PRAGMA journal_mode=WAL;
DROP TABLE IF EXISTS cartas;
DROP TABLE IF EXISTS ediciones;
CREATE TABLE ediciones (
  id INTEGER PRIMARY KEY, slug TEXT UNIQUE, titulo TEXT, orden INTEGER,
  fecha_lanzamiento TEXT, valida_imperio_hasta TEXT, es_imperio INTEGER
);
CREATE TABLE cartas (
  id INTEGER PRIMARY KEY,
  numero TEXT,
  edicion_id INTEGER REFERENCES ediciones(id),
  nombre TEXT NOT NULL,
  slug TEXT,
  tipo TEXT, raza TEXT, raza_slug TEXT, rareza TEXT,
  coste_oro TEXT, fuerza TEXT,
  habilidad TEXT, sabores TEXT, palabras_clave TEXT,
  ilustrador TEXT, errata TEXT,
  f_empire INTEGER DEFAULT 0, f_vcr INTEGER DEFAULT 0, f_infantry INTEGER DEFAULT 0,
  f_primera_era INTEGER DEFAULT 0, f_unified INTEGER DEFAULT 0,
  imagen TEXT, url_tor TEXT, perfil_ok INTEGER DEFAULT 1
);
CREATE INDEX idx_cartas_raza ON cartas(raza);
CREATE INDEX idx_cartas_tipo ON cartas(tipo);
CREATE INDEX idx_cartas_rareza ON cartas(rareza);
CREATE INDEX idx_cartas_numero ON cartas(numero);
CREATE INDEX idx_cartas_nombre ON cartas(nombre);
"""
)
con.execute(
    "INSERT INTO ediciones VALUES (?,?,?,?,?,?,?)",
    (
        int(edition["id"]),
        edition["slug"],
        edition["title"],
        int(edition["order"]) if edition.get("order") else None,
        edition.get("date_release"),
        edition.get("date_empire_valid"),
        int(edition.get("is_empire") or 0),
    ),
)
con.executemany(
    """INSERT INTO cartas (id,numero,edicion_id,nombre,slug,tipo,raza,raza_slug,rareza,coste_oro,fuerza,
       habilidad,sabores,palabras_clave,ilustrador,errata,f_empire,f_vcr,f_infantry,
       f_primera_era,f_unified,imagen,url_tor,perfil_ok)
       VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
    [
        (
            int(r["id"]),
            r["numero"],
            int(r["edicion_id"]),
            r["nombre"],
            r["slug"],
            r["tipo"],
            r["raza"],
            r["raza_slug"],
            r["rareza"],
            r["coste_oro"],
            r["fuerza"],
            r["habilidad"],
            r["sabores"],
            r["palabras_clave"],
            r["ilustrador"],
            r["errata"],
            r["f_empire"],
            r["f_vcr"],
            r["f_infantry"],
            r["f_primera_era"],
            r["f_unified"],
            r["imagen"],
            r["url_tor"],
            r["perfil_ok"],
        )
        for r in rows
    ],
)
con.commit()
cur = con.execute("SELECT COUNT(*) FROM cartas")
print("\nSQLite filas:", cur.fetchone()[0])
con.close()

print("\n--- distribucion por tipo ---")
for t, n in sorted({r["tipo"]: sum(1 for x in rows if x["tipo"] == r["tipo"]) for r in rows}.items(), key=lambda kv: -kv[1]):
    print(f"  {t}: {n}")
print("--- distribucion por rareza ---")
for t, n in sorted({r["rareza"]: sum(1 for x in rows if x["rareza"] == r["rareza"]) for r in rows}.items(), key=lambda kv: -kv[1]):
    print(f"  {t}: {n}")
print("--- distribucion por raza ---")
for t, n in sorted({r["raza"]: sum(1 for x in rows if x["raza"] == r["raza"]) for r in rows}.items(), key=lambda kv: -kv[1]):
    print(f"  {t}: {n}")
print("--- formatos ---")
for k in ("f_empire", "f_vcr", "f_infantry", "f_unified"):
    print(f"  {k}: {sum(1 for r in rows if r[k])}")
print(f"--- cartas sin perfil completo: {sum(1 for r in rows if not r['perfil_ok'])}")
print(f"--- campos vacios -> ilustrador: {sum(1 for r in rows if not r['ilustrador'])} | sabores: {sum(1 for r in rows if not r['sabores'])} | errata: {sum(1 for r in rows if not r['errata'])}")
print("\nArchivos:", db_path, "|", csv_path, "|", json_path)
