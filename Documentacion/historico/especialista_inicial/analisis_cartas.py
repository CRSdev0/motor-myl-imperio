import json
import re

with open('../myl_vigilantes_cards.json', 'r', encoding='utf-8') as f:
    cards = json.load(f)['cartas']

patterns = {
    'al_comienzo_cualquier_fase': [],
    'en_respuesta': [],
    'menu_efectos': [],
    'modifica_coste': [],
    'pierde_habilidad': [],
    'convierte': [],
    'inmune_o_no_afectado': [],
    'no_anulable_o_no_cancelable': [],
    'prevenir': [],
    'reemplazo': [],
    'gana_control': [],
    'obliga_atacar': [],
    'destierro_interaccion': [],
    'genera_oro': [],
    'exhumar': [],
    'furia': [],
    'imbloqueable': [],
    'indestructible': [],
    'indesterrable': [],
}

for c in cards:
    h = c.get('habilidad', '')
    num = c.get('numero')
    nom = c.get('nombre')
    tipo = c.get('tipo')
    info = f"#{num} {nom} [{tipo} C:{c.get('coste_oro')} F:{c.get('fuerza')}]"

    if re.search(r'al comienzo de cualquier fase', h, re.I):
        patterns['al_comienzo_cualquier_fase'].append((info, h))
    if re.search(r'en respuesta', h, re.I):
        patterns['en_respuesta'].append((info, h))
    if re.search(r'elige (?:un|dos|entre) efecto', h, re.I) or re.search(r'\n\s*-\s', h):
        patterns['menu_efectos'].append((info, h))
    if re.search(r'reduce su coste|cuesta(?:n)? .* (?:m[aá]s|menos)|coste adicional', h, re.I):
        patterns['modifica_coste'].append((info, h))
    if re.search(r'pierde(?:n)? (?:su|sus) habilidad', h, re.I):
        patterns['pierde_habilidad'].append((info, h))
    if re.search(r'convierte|convertir|convertid', h, re.I):
        patterns['convierte'].append((info, h))
    if re.search(r'no puede ser afectad', h, re.I):
        patterns['inmune_o_no_afectado'].append((info, h))
    if re.search(r'no puede ser anulad|no puede ser cancelad', h, re.I):
        patterns['no_anulable_o_no_cancelable'].append((info, h))
    if re.search(r'prevenir|previene', h, re.I):
        patterns['prevenir'].append((info, h))
    if re.search(r'en vez de', h, re.I):
        patterns['reemplazo'].append((info, h))
    if re.search(r'control de', h, re.I):
        patterns['gana_control'].append((info, h))
    if re.search(r'debe atacar', h, re.I):
        patterns['obliga_atacar'].append((info, h))
    if re.search(r'destierro', h, re.I):
        patterns['destierro_interaccion'].append((info, h))
    if re.search(r'genera.*oro', h, re.I):
        patterns['genera_oro'].append((info, h))
    if 'exhumar' in h.lower():
        patterns['exhumar'].append((info, h))
    if 'furia' in h.lower():
        patterns['furia'].append((info, h))
    if 'imbloqueable' in h.lower():
        patterns['imbloqueable'].append((info, h))
    if 'indestructible' in h.lower():
        patterns['indestructible'].append((info, h))
    if 'indesterrable' in h.lower():
        patterns['indesterrable'].append((info, h))

print("=== CONTEO DE PATRONES EN VIGILANTES ===")
for k, v in patterns.items():
    print(f"{k}: {len(v)} cartas")

with open('patrones_vigilantes.json', 'w', encoding='utf-8') as out:
    json.dump({k: [{'info': x[0], 'habilidad': x[1]} for x in v] for k, v in patterns.items()}, out, indent=2, ensure_ascii=False)

print("Guardado en patrones_vigilantes.json")
