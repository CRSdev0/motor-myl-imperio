"""Listado de evidencia para la disputa D11.1 (El Bandido Egipcio #127).

No implementa nada: imprime las cartas del pool que entran en el punto
disputado, para poder juzgar las dos lecturas del texto con datos y no con
intuicion.
"""
import json
import re
import sys

sys.path.insert(0, '.')
from myl.engine import CardDb, CardType  # noqa: E402

DB = CardDb.load()
d = json.load(open('datos/habilidades_6b.json', encoding='utf-8'))
pool = {str(x.get('numero', '')).lstrip('0').zfill(3)
        for x in (d['cartas'] if isinstance(d, dict) else d)}
ETB = re.compile(r'[Cc]uando entra en juego', re.I)


def num(x):
    return str(x.numero).lstrip('0').zfill(3)


print('=' * 74)
print('LA CARTA EN DISPUTA')
print('=' * 74)
b = next(x for x in DB.all() if num(x) == '127')
print(f'#{b.numero} {b.nombre} [{b.tipo.value}] coste={b.coste_oro} fuerza={b.fuerza}')
for f in ' '.join((b.habilidad or '').split()).split('.'):
    if f.strip():
        print('   - ' + f.strip() + '.')

print()
print('=' * 74)
print('OROS DEL POOL CON HABILIDAD "CUANDO ENTRA EN JUEGO"')
print('=' * 74)
n = 0
for x in DB.all():
    t = ' '.join((x.habilidad or '').split())
    if x.tipo is CardType.ORO and num(x) in pool and ETB.search(t):
        n += 1
        print(f'  #{x.numero} {x.nombre}')
        print(f'      {t}')
print(f'  TOTAL: {n} Oros con ETB')

print()
print('=' * 74)
print('CARTAS DEL POOL QUE DICEN ALGO DE "DISPARAR" O "NO DISPARA"')
print('=' * 74)
RX = re.compile(r'[Dd]isparan?|[Nn]o dispar', re.I)
for x in DB.all():
    t = ' '.join((x.habilidad or '').split())
    if num(x) in pool and RX.search(t):
        m = RX.search(t)
        ini = max(0, m.start() - 90)
        print(f'  #{x.numero} {x.nombre} [{x.tipo.value}]')
        print(f'      ...{t[ini:m.end() + 110]}...')
