"""Comprueba si la transcripcion externa coincide con la base de datos,
y busca el patron que explica el error de #127.

La pista: antes de leer la transcripcion de las cartas 001-005, ya habia visto
"028 Miguel" y "030 Angel Gabriel" en los listados de la base. Y las
habilidades que recall tienen se parecen a las transcritas pero NO son iguales.
Eso apunta a que la base tiene DOS copias de un grupo de cartas, una correcta y
otra derivada, con el texto degradado. Si es asi, el problema de #127 no es un
error suelto: es un bloque entero de cartas con el texto reescrito.
"""
import re
import sqlite3
import sys
from collections import Counter, defaultdict

sys.path.insert(0, '.')
from myl.engine import CardDb  # noqa: E402

DB = CardDb.load()


def norm(t):
    return " ".join((t or "").split())


# Lo que traia la transcripcion externa de las 5 primeras.
TRANSCRITO = {
    "001": ("Miguel", "Caballero", "5", "3",
            "Furia. Imbloqueable. Cuando entra en juego, tu oponente Descarta dos cartas y tu "
            "Robas hasta dos cartas. Esta habilidad no puede ser cancelada. Una vez en tu turno, "
            "juega una carta de tu mano o de un Cementerio reduciendo su coste en un Oro, hasta "
            "un minimo de 0."),
    "002": ("Angel Gabriel", "Eterno", "4", "3",
            "Una vez por turno, puedes ganar el control de una carta en juego que no sea Oro. Al "
            "comienzo de tu proximo turno, esa carta pierde su habilidad y es Barajada. Una vez "
            "por turno, puedes Barajar una carta que no sea Oro o Robar hasta dos cartas o puedes "
            "pagar un Oro para Anular una carta."),
    "003": ("Rafael", "Sacerdote", "3", "2",
            "No puedes poner en juego mas de un Rafael por turno. Si controlas Sacerdotes, puedes "
            "jugarlo de tu Destierro reduciendo su coste en un Oro. Cuando entra en juego, Baraja "
            "hasta una carta de coste 3 o menos o Roba dos cartas. Puedes Barajarlo para cancelar "
            "una habilidad o hacer que tu oponente Bote cuatro cartas."),
    "004": ("Uriel", "Sacerdote", "2", "1",
            "Puedes jugarlo de tu Destierro pagando su coste. Solo puedes poner en juego un Uriel "
            "por turno. Una vez por turno, Baraja y/o Destierra hasta tres cartas de los "
            "Cementerios, Roba una carta y Destierra una carta de tu mano. Cuando sea Desterrado "
            "por un Aliado, Baraja un Aliado de coste 2 o mas de tu Destierro."),
    "005": ("Chamuel", "Eterno", "4", "3",
            "En tu Vigilia, una vez por turno, puedes Barajar hasta dos cartas de coste 2 o "
            "menos, o Robar dos cartas y generar un Oro para jugar Totem. Una vez por turno, tu "
            "oponente Bota tantas cartas como coste tenga una carta en juego. En tu Fase Final, "
            "puedes Barajar y/o Desterrar hasta cuatro cartas de los Cementerios."),
}

print("=" * 78)
print("1  LAS 5 TRANSCRITAS CONTRA LA BASE")
print("=" * 78)
for num, (nombre, tipo, coste, fuerza, hab) in sorted(TRANSCRITO.items()):
    d = next((x for x in DB.all() if str(x.numero).lstrip("0").zfill(3) == num), None)
    if d is None:
        print(f"  #{num} {nombre}: NO ESTA EN LA BASE")
        continue
    ok_nombre = norm(d.nombre).lower() == nombre.lower()
    ok_coste = str(d.coste_oro) == coste
    ok_fuerza = str(d.fuerza) == fuerza
    ok_tipo = (d.tipo.value or "").lower() in (tipo.lower(), {"caballero": "aliado"}.get(tipo.lower(), ""))
    print(f"  #{num} {nombre}")
    print(f"     nombre  base={d.nombre!r} transcrito={nombre!r}  {'OK' if ok_nombre else 'DIFIERE'}")
    print(f"     coste   base={d.coste_oro} transcrito={coste}  {'OK' if ok_coste else 'DIFIERE'}")
    print(f"     fuerza  base={d.fuerza} transcrito={fuerza}  {'OK' if ok_fuerza else 'DIFIERE'}")
    print(f"     tipo    base={d.tipo.value} transcrito={tipo}")
    hb = norm(d.habilidad)
    ht = norm(hab)
    igual = hb.lower() == ht.lower()
    print(f"     habilidad {'IDENTICA' if igual else 'DIFIERE'} ({len(hb)} vs {len(ht)} chars)")
    if not igual:
        # se busca el primer punto de divergencia
        i = 0
        while i < min(len(hb), len(ht)) and hb[i].lower() == ht[i].lower():
            i += 1
        print(f"       coincide hasta el caracter {i}")
        print(f"       base      ...{hb[max(0,i-40):i+70]!r}")
        print(f"       transcrito...{ht[max(0,i-40):i+70]!r}")

print()
print("=" * 78)
print("2  LA BASE TIENE CARTAS DUPLICADAS POR NOMBRE?")
print("=" * 78)
por_nombre = defaultdict(list)
for d in DB.all():
    por_nombre[norm(d.nombre).lower()].append(d)
dups = {k: v for k, v in por_nombre.items() if len(v) > 1}
print(f"  nombres distintos: {len(por_nombre)}")
print(f"  nombres con mas de una ficha: {len(dups)}")
identicos = 0
divergen = []
for k, lst in sorted(dups.items()):
    habs = {norm(x.habilidad).lower() for x in lst}
    nums = [str(x.numero) for x in lst]
    if len(habs) == 1:
        identicos += 1
    else:
        divergen.append((k, nums, len(habs)))
print(f"  duplicados con texto IDENTICO: {identicos}")
print(f"  duplicados con texto DISTINTO: {len(divergen)}")
if divergen:
    print()
    print("  DIVERGEN (nombre -> numeros, cuantos textos distintos):")
    for k, nums, nh in sorted(divergen)[:40]:
        print(f"    {k:<34} {nums}  textos={nh}")

print()
print("=" * 78)
print("3  ¿EL BLOQUE 026-035 DUPLICA EL 001-005?")
print("=" * 78)
for n in ("001", "002", "003", "004", "005"):
    base = next(x for x in DB.all() if str(x.numero).lstrip("0").zfill(3) == n)
    mismo_nombre = por_nombre[norm(base.nombre).lower()]
    print(f"  #{n} {base.nombre:<16} -> aparece en {[str(x.numero) for x in mismo_nombre]}")
    for otro in mismo_nombre:
        if otro.numero == base.numero:
            continue
        hb, ho = norm(base.habilidad), norm(otro.habilidad)
        i = 0
        while i < min(len(hb), len(ho)) and hb[i].lower() == ho[i].lower():
            i += 1
        print(f"      #{otro.numero}: coinciden {i}/{len(hb)} chars")
        print(f"        #{base.numero}: ...{hb[max(0,i-30):i+80]!r}")
        print(f"        #{otro.numero}: ...{ho[max(0,i-30):i+80]!r}")
