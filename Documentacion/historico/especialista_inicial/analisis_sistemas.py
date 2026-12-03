import json
import re

with open('../datos/habilidades_6b.json', 'r', encoding='utf-8') as f:
    cards = json.load(f)['cartas']

def fmt(c):
    return f"#{c['numero']} {c['nombre']} [{c['tipo']} C:{c['coste_oro']}]"

continuos = [c for c in cards if c.get('continuo')]
prev_anul = [c for c in cards if re.search(r'anula|anulad|preven|cancela', c.get('texto', ''), re.IGNORECASE)]
revelar = [c for c in cards if re.search(r'muestra.*mano|mira.*mano', c.get('texto', ''), re.IGNORECASE)]
control = [c for c in cards if re.search(r'control de', c.get('texto', ''), re.IGNORECASE)]
azar = [c for c in cards if re.search(r'al azar|azar', c.get('texto', ''), re.IGNORECASE)]

print("=== 1. CONTINUOS (27 cartas) ===")
for c in continuos:
    print(fmt(c))

print("\n=== 2. PREVENTION / ANNULMENT (37 cartas) ===")
for c in prev_anul:
    print(fmt(c))

print("\n=== 3. REVELATION DE MANO (17 cartas) ===")
for c in revelar:
    print(fmt(c))

print("\n=== 4. CAMBIOS DE CONTROL (5 cartas) ===")
for c in control:
    print(fmt(c))

print("\n=== 5. AZAR (4 cartas) ===")
for c in azar:
    print(fmt(c))
