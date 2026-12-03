"""Prepara el trabajo de transcripcion por lotes y el informe de lo que ya se sabe.

Lo que este script NO hace es transcribir. Prepara:
  1. El recuento por tipo, para saber quantos lotes hay.
  2. Los numeros de carta de cada tipo, en el orden pedido (Aliados primero).
  3. Una lista de prioridad: las fichas que el propio origen marco como
     incompletas, que son las que mas hay que mirar.
  4. El resultado de comparar las 5 cartas ya transcritas contra la base, que es
     lo que dice que campos hay que aceptar y cuales hay que conservar.

El hallazgo de fondo, por si queda claro en el informe: la base de datos tiene
BIEN los numeros (coste y fuerza) y MAL el texto de habilidad, que pierde frases.
La transcripcion externa tiene BIEN el texto y MAL los numeros, porque confunde
el escudo de la fuerza con la moneda del coste. Los dos son buenos para campos
distintos, y juntar los dos sin que syphilis un archivo peor que los dos.
"""
import os
import re
import sqlite3
import sys
from collections import Counter, defaultdict

sys.path.insert(0, '.')
from myl.engine import CardDb, CardType  # noqa: E402

DB = CardDb.load()
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(RAIZ, 'datos', 'verificacion')
os.makedirs(SALIDA, exist_ok=True)


def norm(t):
    return " ".join((t or "").split())


def _slug(t: str) -> str:
    import unicodedata
    s = ''.join(c for c in unicodedata.normalize('NFD', t) if unicodedata.category(c) != 'Mn')
    return s.lower().replace(' ', '_')


def _img(d) -> str:
    """Ruta de la imagen. No esta en CardDef, hay que sacarla de la tabla cruda."""
    con2 = sqlite3.connect(os.path.join(os.path.dirname(RAIZ), 'myl_vigilantes.sqlite'))
    r = con2.execute('SELECT imagen_local FROM cartas WHERE id = ?', (d.id,)).fetchone()
    con2.close()
    return (r[0] if r and r[0] else '')


def sin_acentos(t):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", t)
                   if unicodedata.category(c) != "Mn")


# ------------------------------------------------------------------
# 1. Recuento por tipo
# ------------------------------------------------------------------
print("=" * 74)
print("CANTIDAD DE CARTAS POR TIPO (las 302)")
print("=" * 74)
por_tipo = defaultdict(list)
for d in DB.all():
    por_tipo[d.tipo.value].append(d)
for tipo, lst in sorted(por_tipo.items(), key=lambda kv: -len(kv[1])):
    print(f"  {tipo:<12} {len(lst):>4}")

# ------------------------------------------------------------------
# 2. Listas de numeros por tipo, Allies primero
# ------------------------------------------------------------------
ORDEN = ("Aliado", "Totem", "Talismán", "Arma", "Oro")
con = sqlite3.connect('myl_vigilantes.sqlite')
con.row_factory = sqlite3.Row
incompletos = {str(r["numero"]).lstrip("0").zfill(3) for r in
                con.execute("SELECT numero FROM cartas WHERE perfil_ok = 0")}
con.close()

manifiestos = {}
for tipo in ORDEN:
    clave = tipo if tipo in por_tipo else {'Totem': 'T\u00f3tem'}.get(tipo, tipo)
    lst = sorted(por_tipo.get(clave, []), key=lambda d: str(d.numero).zfill(3))
        continue
    numeros = [str(d.numero).zfill(3) for d in lst]
    ruta = os.path.join(SALIDA, f"ids_{tipo.lower().replace('ó','o').replace('í','i')}.txt")
    with open(ruta, "w", encoding="utf-8") as fh:
        fh.write(f"# {tipo} — {len(numeros)} cartas de las 302\n")
        fh.write(f"# numeros: {' '.join(numeros)}\n\n")
        fh.write("NOMBRE\tIMAGEN\tPODER\tCOSTE\n")
        for d in lst:
            n = str(d.numero).zfill(3)
            marca = "  <-- INCOMPLETO" if n.lstrip("0").zfill(3) in incompletos else ""
            fh.write(f"{n}\t{_img(d)}\t{d.fuerza}\t{d.coste_oro}{marca}\n")
    manifiestos[tipo] = (ruta, numeros)
    print(f"  escrito {ruta}  ({len(numeros)} numeros)")

# ------------------------------------------------------------------
# 3. Las 15 fichas incompletas
# ------------------------------------------------------------------
print()
print("=" * 74)
print("PRIORIDAD: fichas que el origen marco como incompletas (perfil_ok = 0)")
print("=" * 74)
print(f"  {len(incompletos)} cartas. Son el objetivo mas rentable de revisar:")
print("  el propio origen aviso de que no tenia los datos completos.")
for n in sorted(incompletos):
    d = next((x for x in DB.all() if str(x.numero).lstrip("0").zfill(3) == n), None)
    if d:
        print(f"    #{n} {d.nombre} [{d.tipo.value}] coste={d.coste_oro} fuerza={d.fuerza}")

# ------------------------------------------------------------------
# 4. Lo que se aprendio de las 5 transcritas
# ------------------------------------------------------------------
print()
print("=" * 74)
print("CONCLUSION DE LAS 5 TRANSCRITAS (verificadas a mano contra la imagen)")
print("=" * 74)
print("""
  Campo         | Base de datos            | Transcripcion externa
  --------------+--------------------------+------------------------
  coste_oro     | CORRECTO (3, 2, ...)     | INVERTIDO
  fuerza        | CORRECTO (5, 3, ...)     | INVERTIDO
  habilidad    | PIERDE FRASES            | Fiel (sin tildes)
  nombre       | CORRECTO (con tilde)     | Sin tilde

  Comprobado en #001 Miguel y #003 Rafael, mirando las imagenes:
    - #001 escudo 5 / moneda 3 -> la base dice coste=3 fuerza=5. Correcta.
      El transcriptor puso "Coste 5, Poder 3". Invertido.
    - #003 escudo 3 / moneda 2 -> la base dice coste=2 fuerza=3. Correcta.
      El transcriptor puso "Coste 3, Poder 2". Invertido.
    - #003 la carta empieza con "No puedes poner en juego mas de un Rafael por
      turno." La base NO tiene esa frase. El transcriptor si.
    - #004 la base no tiene "Solo puedes poner en juego un Uriel por turno."

  CONCLUSION OPERATIVA:
    - Para coste y fuerza: CONSERVAR la base. No sobrescribir con la
      transcripcion, o se invierte el balance entero del pool.
    - Para la habilidad: la transcripcion es MEJOR fuente que la base. La base
      reconstruyo el texto y le perdio frases, que es el mismo fallo que
      produjo el error de #127.
    - Exigir tildes en el prompt: la base las tiene y el transcriptor las quita,
      y sin ellas los filtros de texto dejan de encontrar cosas.
""")
print(f"  Los manifiestos estan en: {SALIDA}")
