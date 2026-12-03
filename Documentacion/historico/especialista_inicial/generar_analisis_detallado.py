import json

with open('patrones_vigilantes.json', 'r', encoding='utf-8') as f:
    pat = json.load(f)

with open('analisis_detallado_cartas.txt', 'w', encoding='utf-8') as out:
    for cat, items in pat.items():
        out.write(f"\n{'='*70}\nCATEGORIA: {cat.upper()} ({len(items)} cartas)\n{'='*70}\n")
        for it in items:
            out.write(f"--- {it['info']} ---\n")
            out.write(f"{it['habilidad']}\n\n")

print("Reporte generado en analisis_detallado_cartas.txt")
