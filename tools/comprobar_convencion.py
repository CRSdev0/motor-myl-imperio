"""Comprueba la convencion de alcance que citas: "todos los Aliados en juego".

Busca en el pool las cartas que limpian o afectan a "todos los Aliados" sin
calificar de oponentes, y las que SI usan el calificador. El objetivo es ver si
la convencion que describess se sostiene en el resto del pool, y no solo en Carpa
Dragon.
"""
import json
import re
import sys

sys.path.insert(0, '.')
from myl.engine import CardDb  # noqa: E402

DB = CardDb.load()
d = json.load(open('datos/habilidades_6b.json', encoding='utf-8'))
pool = {str(x.get('numero', '')).lstrip('0').zfill(3)
        for x in (d['cartas'] if isinstance(d, dict) else d)}


def num(x):
    return str(x.numero).lstrip('0').zfill(3)


print('=' * 74)
print('1) CARTA DRAGON (el precedente que citas)')
print('=' * 74)
for x in DB.all():
    if 'carpa' in x.nombre.lower() and 'drag' in x.nombre.lower():
        print(f'#{x.numero} {x.nombre} [{x.tipo.value}] coste={x.coste_oro}')
        print('   ', ' '.join((x.habilidad or '').split()))

print()
print('=' * 74)
print('2) AFECTAN A TODOS LOS ALIADOS SIN CALIFICAR DE OPUENTES')
print('=' * 74)
rx = re.compile(r'todos los Aliados|todos tus Aliados|todas las criaturas', re.I)
for x in DB.all():
    t = ' '.join((x.habilidad or '').split())
    if num(x) in pool and rx.search(t):
        m = rx.search(t)
        ini = max(0, m.start() - 70)
        print(f'  #{x.numero} {x.nombre} [{x.tipo.value}]')
        print(f'      ...{t[ini:m.end() + 90]}...')

print()
print('=' * 74)
print('3) LAS QUE SI CALIFICAN "OPONENTES" (para contrastar)')
print('=' * 74)
rx2 = re.compile(r'Aliados oponentes', re.I)
n = 0
for x in DB.all():
    t = ' '.join((x.habilidad or '').split())
    if num(x) in pool and rx2.search(t):
        n += 1
        m = rx2.search(t)
        ini = max(0, m.start() - 60)
        print(f'  #{x.numero} {x.nombre}: ...{t[ini:m.end() + 40]}...')
print(f'  TOTAL con "Aliados oponentes": {n}')
