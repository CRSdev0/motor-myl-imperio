import json
import re

with open('../datos/habilidades_6b.json', 'r', encoding='utf-8') as f:
    cards = json.load(f)['cartas']

target_cats = {'etb', 'activada', 'ventana_fase', 'reaccion'}
cartas_6b = [c for c in cards if c.get('categoria') in target_cats]

def obtener_articulo_dar(c):
    cat = c.get('categoria')
    tipo = c.get('tipo')
    verbos = c.get('verbos', [])
    texto = c.get('texto', '')

    articulos = []
    if cat == 'etb':
        articulos.append("DAR 7.2 (ETB) / DAR 6.C")
    elif cat == 'activada':
        articulos.append("DAR 7.2 / 7.3 / 7.5 (1/turno)")
    elif cat == 'ventana_fase':
        articulos.append("DAR 5 (Fases) / 7.2")
    elif cat == 'reaccion':
        articulos.append("DAR 6.D / 8 (Respuesta)")

    if 'exhumar' in verbos or 'exhumar' in texto.lower():
        articulos.append("DAR 8 (Exhumar)")
    if 'convertir_en' in verbos or 'convierte' in texto.lower():
        articulos.append("DAR 8 (Convertir)")
    if 'botar' in verbos or 'dano_si_castillo' in verbos:
        articulos.append("DAR 8 (Botar/Daño)")
    if 'control de' in texto.lower():
        articulos.append("DAR 8 (Controlador/Dueño)")
    if c.get('menu'):
        articulos.append("DAR 6.A / 7.3.A (Menú)")

    # return the primary DAR article
    return articulos[0] if articulos else "DAR 7.2"

def obtener_duda(c):
    t = c.get('texto', '')
    num = c.get('numero')
    nom = c.get('nombre')

    if re.search(r'convierte.*en.*aliado|convierte.*en.*oro|convierte.*en.*t[oó]tem', t, re.I):
        return "Cambio de tipo y zona efectiva (DAR 8 Convertir)"
    if 'no puede ser cancelada' in t.lower():
        return "Inmunidad a cancelación en Paso D (DAR 6.D)"
    if 'debe atacar' in t.lower():
        return "Obligación condicionada por restricciones (DAR 7.4)"
    if re.search(r'control de', t, re.I):
        return "Cambio de controlador; zona de salida = dueño (DAR 8)"
    if 'hasta un mnimo de 0' in t.lower() or 'hasta un mínimo de 0' in t.lower():
        return "Excepción de coste mínimo 0 (DAR 8 Coste)"
    if 'pierde su habilidad' in t.lower() or 'pierden su habilidad' in t.lower():
        return "Pérdida de texto total vs inmunidades (DAR 7.1 / 7.4)"
    if 'en respuesta' in t.lower():
        return "Legalidad de ventana en Paso D (DAR 6.D / 8 Respuesta)"
    if 'al comienzo de cualquier fase' in t.lower():
        return "Ventana de inicio de fase 5.A-D"

    return "ninguna"

rows = []
for c in cartas_6b:
    num = c.get('numero', '')
    nom = c.get('nombre', '')
    disps = ", ".join(d['n'] for d in c.get('disparadores', [])) or "ninguno"
    verbos = ", ".join(c.get('verbos', [])) or "ninguno"
    cont = "Sí" if c.get('continuo') else "No"
    menu = "Sí" if c.get('menu') else "No"
    duda = obtener_duda(c)
    art = obtener_articulo_dar(c)
    rows.append(f"| {num} | {nom} | {disps} | {verbos} | {cont} | {menu} | {duda} | {art} |")

print(f"Generadas {len(rows)} filas.")
with open('tabla_140.txt', 'w', encoding='utf-8') as out:
    out.write("\n".join(rows))
print("Guardado en tabla_140.txt")
