import json

with open('../datos/habilidades_6b.json', 'r', encoding='utf-8') as f:
    cards = json.load(f)['cartas']

target_cats = {'etb', 'activada', 'ventana_fase', 'reaccion'}
cartas_6b = [c for c in cards if c.get('categoria') in target_cats]

print(f"Total cartas 6b seleccionadas: {len(cartas_6b)}")

# Let's inspect some samples
for c in cartas_6b[:5]:
    disps = ", ".join(d['n'] for d in c.get('disparadores', [])) or "ninguno"
    verbos = ", ".join(c.get('verbos', [])) or "ninguno"
    print(f"#{c['numero']} {c['nombre']} | Categoria: {c['categoria']} | Disps: {disps} | Verbos: {verbos}")
