"""Exploracion: que palabras clave aparecen REALMENTE en las 302 cartas.

No se inventa el catalogo: se lee el texto y se cuenta. Sirve para decidir que
hay que parsear antes de escribir el parser.
"""
import re
import sqlite3
from collections import Counter

con = sqlite3.connect("myl_vigilantes.sqlite")
con.row_factory = sqlite3.Row
todos = list(con.execute("select * from cartas"))

print(f"cartas: {len(todos)}\n")

print('=== "Se considera X en todas las Zonas" (cambio de Raza) ===')
c = Counter()
for r in todos:
    for m in re.finditer(
        r"Se considera ([A-Z\u00c1\u00c9\u00cd\u00d3\u00da\u00d1][a-z\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1]+) en todas las Zonas",
        r["habilidad"] or "",
    ):
        c[m.group(1)] += 1
for k, v in c.most_common():
    print(f"  {v:3}  {k}")

print("\n=== primera palabra clave (token inicial seguido de coma o punto) ===")
c2 = Counter()
for r in todos:
    h = " ".join((r["habilidad"] or "").split())
    if not h:
        continue
    m = re.match(r"^([A-Z\u00c1\u00c9\u00cd\u00d3\u00da\u00d1][a-z\u00e1\u00e9\u00ed\u00f3\u00fa\u00f1]{2,15})[.,]", h)
    if m:
        c2[m.group(1)] += 1
for k, v in c2.most_common(35):
    print(f"  {v:3}  {k}")

print("\n=== menciones de palabras clave conocidas en TODO el texto (no solo inicio) ===")
CANDIDATAS = [
    "Furia", "Indestructible", "Indesterrable", "Imbloqueable", "Exhumar",
    "\u00danica", "Azi", "Titan", "T\u00edt\u00e1n", "Bandido", "Invocable",
    "Cazador", "Defensor", "Lic\u00e1ntropo", "Vampiro", "Sacerdote", "Kami",
    "Guerrero", "Caballero", "H\u00e9roe", "Sombra", "Bestia", "Drag\u00f3n",
    "Faerie", "Eterno",
]
for kw in CANDIDATAS:
    n = sum(1 for r in todos if re.search(rf"\b{re.escape(kw)}\b", r["habilidad"] or "", re.IGNORECASE))
    n_ini = sum(
        1 for r in todos
        if re.match(rf"^{re.escape(kw)}\b", " ".join((r["habilidad"] or "").split()))
    )
    if n:
        print(f"  {n:3} menciones ({n_ini:3} al inicio)  {kw}")

print("\n=== Texto completo de 6 Aliados con keyword, para ver variantes ===")
for r in todos:
    h = " ".join((r["habilidad"] or "").split())
    if re.match(r"^(Furia|Indestructible|Indesterrable|Exhumar)", h):
        print(f"  #{r['numero']:>3} {r['nombre'][:24]:<24} {h[:150]}")
        if r["numero"] > "150":
            break
