"""Compara el texto de la BASE contra el de la CACHE original de la web.

Esto responde la pregunta que llevaba rato abierta: el texto malo de la base,
¿venia ya de la fuente web o se altero al meterlo?

  - Si base == cache, la fuente web tenia el texto equivocado. El fallo es de la
    fuente y hay que corregir contra la imagen, carta por carta.
  - Si base != cache, alguien reescribio el texto al poblar la base. Entonces la
    cache es una copia FIEL de lo que decia la web, y sirve de referencia para
    detectar cuantas cartas se tocaron y de que manera.

Ademas localization los 41 bytes: son las fichas que la web no devolvio, y por
eso el origen las marco perfil_ok = 0. Para esas no hay ninguna referencia, y la
imagen es el unico sitio donde existen.
"""
import json
import os
import sqlite3
import sys
from collections import Counter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(RAIZ, '.cache_vigilantes')
DB = os.path.join(RAIZ, 'myl_vigilantes.sqlite')


def norm(t):
    return " ".join((t or "").split()).lower()


con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
filas = con.execute("SELECT id, numero, nombre, habilidad, perfil_ok FROM cartas").fetchall()

iguales = 0
distintos = []
vacias_cache = []
sin_habilidad_cache = []
por_nombre = {}

for f in os.listdir(CACHE):
    if not f.endswith('.json'):
        continue
    ruta = os.path.join(CACHE, f)
    try:
        if os.path.getsize(ruta) < 60:
            vacias_cache.append(f)
            continue
        d = json.load(open(ruta, encoding='utf-8'))
    except Exception as e:
        vacias_cache.append(f"{f} ({type(e).__name__})")
        continue
    det = d.get('details') or {}
    if det:
        por_nombre[str(det.get('edid','?')).lstrip('0').zfill(3)] = det

print("=" * 76)
print("1  LAS 41 BYTES: fichas que la web no devolvio")
print("=" * 76)
print(f"  ficheros de 60 bytes o menos en la cache: {len(vacias_cache)}")
for v in sorted(vacias_cache):
    print(f"    {v}")
print()
no_ok = [r["numero"] for r in filas if r["perfil_ok"] == 0]
print(f"  cartas con perfil_ok = 0 en la base: {len(no_ok)} -> {no_ok}")
print("  (deben coincidir con la lista de arriba)")

print()
print("=" * 76)
print("2  TEXTO BASE vs TEXTO CACHE")
print("=" * 76)
print(f"  fichas en la base:            {len(filas)}")
print(f"  fichas con dato en la cache:  {len(por_nombre)}")

n = 0
for r in filas:
    slug = None
    for k, v in por_nombre.items():
        if str(v.get('edid','?')).lstrip('0').zfill(3) == str(r['numero']).lstrip('0').zfill(3):
            slug = k
            break
    if slug is None:
        continue
    n += 1
    ch = por_nombre[slug]
    texto_cache = ch.get('ability') or ch.get('habilidad') or ''
    if not norm(texto_cache):
        sin_habilidad_cache.append(str(r['numero']))
        continue
    if norm(texto_cache) == norm(r['habilidad']):
        iguales += 1
    else:
        distintos.append((r['numero'], r['nombre'], r['habilidad'], texto_cache))

print(f"  comparadas:                   {n}")
print(f"  texto IDENTICO:               {iguales}")
print(f"  texto DISTINTO:               {len(distintos)}")
print(f"  cache sin texto de habilidad: {len(sin_habilidad_cache)} {sin_habilidad_cache[:20]}")

print()
if distintos:
    print("  MUESTRA DE DIFIERENCIAS (base -> cache):")
    for num, nombre, hb, hc in distintos[:12]:
        print(f"\n    #{num} {nombre}")
        print(f"      base : {' '.join((hb or '').split())[:150]}")
        print(f"      cache: {' '.join((hc or '').split())[:150]}")

print()
print("=" * 76)
print("3  LA CLAVE: ¿DE DONDE SALIO EL TEXTO DE #127?")
print("=" * 76)
for k, v in por_nombre.items():
    if str(v.get('edid','?')).lstrip('0').zfill(3) == '127':
        print(f"  clave de cache: {k}")
        print(f"  nombre  : {v.get('name')}")
        print(f"  habilidad: {v.get('ability')}")
        print()
        break
else:
    print("  no encontrada en la cache")
con.close()
