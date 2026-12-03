import json
import re

with open('../datos/habilidades_6b.json', 'r', encoding='utf-8') as f:
    cards = json.load(f)['cartas']

min_0 = []
for c in cards:
    txt = c.get('texto', '')
    if re.search(r'm[ií]nimo de 0', txt, re.IGNORECASE):
        min_0.append(c)

print(f"Total cartas con 'hasta un mínimo de 0' en pool 6b (200 reales): {len(min_0)}")
for c in min_0:
    print(f"#{c['numero']} {c['nombre']} [{c['tipo']} C:{c['coste_oro']}]")
    print(f"   {c['texto']}")
    print()
