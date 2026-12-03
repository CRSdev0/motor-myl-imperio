import json

with open('patrones_vigilantes.json', 'r', encoding='utf-8') as f:
    pat = json.load(f)

for cat in ['al_comienzo_cualquier_fase', 'en_respuesta', 'reemplazo', 'inmune_o_no_afectado', 'gana_control', 'obliga_atacar']:
    print(f"=== {cat.upper()} ===")
    for item in pat[cat]:
        print(f"{item['info']}:")
        print(f"  {repr(item['habilidad'])}")
        print()
