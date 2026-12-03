"""Medicion: que formas toman las habilidades de las cartas, para decidir
el orden de implementacion.

Objetivo: saber cuantas cartas son "baratas" (patron repetido) y cuantas
exigen maquinaria pesada. Asi no se construye un modo sin habilidades que
despues hay que tirar.
"""
import re
import sqlite3

con = sqlite3.connect("myl_vigilantes.sqlite")
con.row_factory = sqlite3.Row

PATRONES = [
    ("Cuando entra en juego", r"^Cuando entra en juego"),
    ("Al entrar/salir del juego", r"^Cuando entra o sale del juego"),
    ("Cuando entre o bloquee", r"^Cuando entre o bloquee"),
    ("Una vez por turno", r"Una vez por turno"),
    ("Dos veces por turno", r"Dos veces por turno"),
    ("Una vez en tu turno", r"Una vez en tu turno"),
    ("En tu Vigilia", r"En tu Vigilia"),
    ("En tu Fase Final", r"En (tu|la) Fase Final"),
    ("Cuando ataca / haga dano", r"Cuando (ataque|haga dano)"),
    ("Al comienzo de (fase|paso)", r"Al comienzo de"),
    ("Si controlas X (condicion)", r"^Si controlas"),
    ("Reduce su coste", r"Reduce su coste"),
    ("Puedes jugarlo de/desde (Destierro/Cementerio)", r"Puedes (jugarlo|Botar)"),
    ("No puede (atacar/bloquear/barajarse)", r"No puede"),
    ("Se considera X en todas las Zonas", r"Se considera"),
    ("Exhumar", r"^Exhumar"),
]

for tipo in ("Aliado", "Talismán", "Oro", "Tótem", "Arma"):
    filas = [r for r in con.execute("select * from cartas where tipo=?", (tipo,))]
    if not filas:
        continue
    print("=" * 70)
    print(f"{tipo.upper()}  ({len(filas)} cartas)")
    print("=" * 70)
    print(f"  sin texto de habilidad: {sum(1 for r in filas if not (r['habilidad'] or '').strip())}")
    limpio = sum(1 for r in filas if " ".join((r['habilidad'] or '').split()) in
                 ("Furia.", "Furia. Imbloqueable.", "Indestructible.", "Exhumar.",
                  "Única.", "Furia. Indestructible."))
    print(f"  texto trivial (solo keywords, sin efecto): {limpio}")
    con_patron = 0
    for nombre, patron in PATRONES:
        n = sum(1 for r in filas if re.search(patron, r["habilidad"] or "", re.IGNORECASE))
        if n:
            print(f"  {n:4}  {nombre}")
            con_patron += n
    print(f"  --- cartas con al menos un patron reconocible: {con_patron}/{len(filas)}")
    print(f"  --- lineas de texto: mediana="
          f"{sorted(len((r['habilidad'] or '').split(chr(10))) for r in filas)[len(filas)//2]}")
    print()

# los Aliados que NO tienen ningun patron conocido = los que necesitan trabajo a medida
print("=" * 70)
print("ALIADOS cuyo texto NO matchea ningun patron conocido (revisar a mano)")
print("=" * 70)
filas = [r for r in con.execute("select * from cartas where tipo='Aliado'")]
desconocidos = []
for r in filas:
    h = r["habilidad"] or ""
    if not h.strip():
        continue
    if not any(re.search(p, h, re.IGNORECASE) for _, p in PATRONES):
        desconocidos.append(r)
print(f"{len(desconocidos)}/{len(filas)} Aliados\n")
for r in desconocidos[:18]:
    print(f"  #{r['numero']:>3} {r['nombre'][:24]:<24} {' '.join(r['habilidad'].split())[:88]}")
