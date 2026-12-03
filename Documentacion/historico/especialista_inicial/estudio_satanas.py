import json
import re
from collections import defaultdict

with open('../myl_vigilantes_cards.json', 'r', encoding='utf-8') as f:
    cards = json.load(f)['cartas']

def norm(t):
    t = re.sub(r'\s+', ' ', t or '').strip()
    t = t.replace('Sólo', 'Solo')
    return t

by_name = defaultdict(list)
for c in cards:
    by_name[c['nombre']].append(c)

diffs = 0
for name, list_c in by_name.items():
    texts = {norm(c.get('habilidad', '')) for c in list_c}
    if len(texts) > 1:
        diffs += 1
        print(f"\n--- {name} tiene textos mecanicos realmente distintos: ---")
        for c in list_c:
            print(f"#{c.get('numero')} [{c.get('rareza')}]: {repr(norm(c.get('habilidad')))}")

if diffs == 0:
    print("¡TODAS las cartas con el mismo nombre en Vigilantes tienen exactamente el mismo texto tras normalizar espacios y tildes!")
