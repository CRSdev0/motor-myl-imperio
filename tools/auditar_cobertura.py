"""Auditoria de cobertura: que cartas hay transcritas y cuales faltan.

Esto existe por un motivo concreto. Un importador que recibe ocho ficheros .md y
no dice nada puede estar importando 272 cartas o 180, segun le cuadre, y la
diferencia entre esas dos cosas es un monton de reglas que nadie hamirado. El
peligro no es que falle el parseo, que seria visible: es que se salte un tramo
entero y el informe diga "todo correcto".

La comprobacion es aritmetica, no de confianza: se listan los numeros de carta
que aparecen en los .md, se cruzan con las 302 de la base, y se muestra lo que
falta. Los tramos ausentes se agrupan en rangos, porque "faltan 30 cartas" se
entiende mucho mejor que "faltan estas 30".
"""
import os
import re
import sys
from collections import defaultdict

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGENES = [
    r'C:\Users\Zek\Desktop\Escritura\datos\verificacion\texto',
    r'C:\Users\Zek\Desktop\Escritura',
    os.path.join(RAIZ, 'datos', 'verificacion', 'texto'),
]

sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import importar_texto as I  # noqa: E402


def cartas_de(fichero):
    try:
        return I.parse(fichero)
    except Exception as e:
        return {}


def main():
    vistos = {}          # numero -> fichero
    formato_por_fichero = {}
    for d in ORIGENES:
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if not f.endswith('.md'):
                continue
            ruta = os.path.join(d, f)
            c = cartas_de(ruta)
            cab = open(ruta, encoding='utf-8').read()
            # el formato nuevo lleva "### NNN"; el viejo lleva tabla markdown
            n_tres = len(re.findall(r'(?m)^###\s+\d{3}\s*$', cab))
            formato_por_fichero[f] = (n_tres, len(c), '### NNN' if n_tres else 'TABLA/OTRO')
            for k in c:
                vistos.setdefault(k, f)
    print("=" * 78)
    print("1  FORMATO DE CADA FICHERO")
    print("=" * 78)
    for f, (n_tres, n, fmt) in sorted(formato_por_fichero.items()):
        marca = '' if (n_tres == 0 or n_tres == n) else '   <-- INCONSISTENTE'
        print(f"  {f:<34} parsed={n:>4}  cabeceras ###={n_tres:>4}  {fmt}{marca}")

    print()
    print("=" * 78)
    print("2  COBERTURA")
    print("=" * 78)
    import sqlite3
    con = sqlite3.connect(os.path.join(RAIZ, 'myl_vigilantes.sqlite'))
    base = {str(r[0]).lstrip('0').zfill(3) for r in con.execute('SELECT numero FROM cartas')}
    con.close()

    faltan = sorted(base - set(vistos))
    print(f"  cartas en la base:        {len(base)}")
    print(f"  transcritas y parseadas:  {len(vistos)}")
    print(f"  FALTAN:                   {len(faltan)}")

    if faltan:
        # agrupar en rangos consecutivos
        nums = sorted(int(x) for x in faltan)
        rangos, ini, prev = [], nums[0], nums[0]
        for n in nums[1:]:
            if n == prev + 1:
                prev = n
                continue
            rangos.append((ini, prev))
            ini = prev = n
        rangos.append((ini, prev))
        print()
        print("  TRAMOS FALTANTES:")
        for a, b in rangos:
            etq = f"#{a:03d}-#{b:03d}" if a != b else f"#{a:03d}"
            print(f"    {etq}  ({b - a + 1} cartas)")

    print()
    print("=" * 78)
    print("3  DE DONDE VIENE CADA UNA (para detectar solapes)")
    print("=" * 78)
    por_fichero = defaultdict(list)
    for k, f in vistos.items():
        por_fichero[f].append(k)
    for f, ks in sorted(por_fichero.items()):
        nums = sorted(int(x) for x in ks)
        print(f"  {f:<34} {len(ks):>4} cartas  #{nums[0]:03d}..#{nums[-1]:03d}")


if __name__ == '__main__':
    main()
