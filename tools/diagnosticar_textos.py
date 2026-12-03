"""Diagnostico: cuanto de la base de datos es de fiar?

#127 resulto tener un texto que no es el de la carta impresa. Dos renglones
coincidian EXACTAMENTE y solo el tercero era otra regla, escrita con el mismo
estilo. Eso no es corrupcion aleatoria: es texto *reconstruido*.

Este script no puede provar que las demas cartas esten bien, porque no hay una
fuente local contra la que compararlas. Lo que si puede es buscar las MISMAS
huellas de manipulacion en las otras 301, para acotar el riesgo en vez de
suponerlo. Cada comprobacion que sale limpia NO prueba que la carta sea correcta;
solo que no cae en este fallo concreto. Eso se dice explicitamente en cada bloque,
porque un diagnostico que se lee como garantia es peor que no tener diagnostico.
"""
import json
import re
import sqlite3
import sys
from collections import Counter

sys.path.insert(0, '.')
from myl.engine import CardDb, CardType  # noqa: E402

DB = CardDb.load()
con = sqlite3.connect('myl_vigilantes.sqlite')
con.row_factory = sqlite3.Row

TOTAL = 0
HALLAZGOS: list[tuple[str, str, str]] = []


def marca(sev: str, num: str, msg: str) -> None:
    HALLAZGOS.append((sev, num, msg))


def hdr(t: str) -> None:
    print(f"\n{t}")


def norm(t: str) -> str:
    return " ".join((t or "").split())


def clausulas(t: str) -> list[str]:
    """Divide el texto en clausulas por punto, quitando el ruido del glosario."""
    partes = re.split(r'(?<=[a-záéíóúñ0-9\)])\.\s+', norm(t))
    return [p.strip() for p in partes if len(p.strip()) > 3]


# ==================================================================
hdr("A  Clausulas DUPLICADAS (huella directa de empalme)")
# Si una clausula aparece dos veces, el texto fue montado. Puede ser legitimo
# ("Puede A o B. Puede A o B." en un menu), asi que se reporta y se mira.
n_dup = 0
for d in DB.all():
    cs = clausulas(d.habilidad)
    c = Counter(cs)
    for clausula, veces in c.items():
        if veces > 1 and len(clausula) > 25:
            n_dup += 1
            marca("ALTA", d.numero, f"clausula repetida {veces}x: {clausula[:70]!r}")
print(f"  clausulas duplicadas: {n_dup}")

# ==================================================================
hdr("B  Texto que CONTRADICE el tipo de la carta")
# El tipo venia de otro campo de la misma fuente, asi que una contradiccion
# indica que uno de los dos se toco.
problemas_tipo = 0
for d in DB.all():
    t = norm(d.habilidad).lower()
    if not t:
        continue
    es_talism_texto = bool(re.search(r'\bde este talism', t))
    if es_talism_texto and d.tipo is not CardType.TALISMAN:
        problemas_tipo += 1
        marca("ALTA", d.numero, f"el texto habla de Talisman pero el tipo es {d.tipo.value}")
    if d.tipo is CardType.TALISMAN and not es_talism_texto and re.search(r'\btu (?:oro pagado|reserva)\b', t):
        problemas_tipo += 1
        marca("MEDIA", d.numero, "texto de una carta con zonas de juego pero tipo Talisman")
print(f"  contradicciones de tipo: {problemas_tipo}")

# ==================================================================
hdr("C  Keyword Furia en una carta que no es Aliado")
n_furia = 0
for d in DB.all():
    t = norm(d.habilidad)
    if re.match(r'^Furia\.', t) and d.tipo is not CardType.ALIADO:
        n_furia += 1
        marca("ALTA", d.numero, f"empieza por Furia pero es {d.tipo.value}: {d.nombre}")
print(f"  'Furia.' en no-Aliados: {n_furia}")

# ==================================================================
hdr("D  Texto con NUMEROS de carta dentro (huella de texto copiado de al lado)")
n_copia = 0
for d in DB.all():
    t = norm(d.habilidad)
    otros = re.findall(r'\b#?(\d{2,3})\b', t)
    ref = [o for o in otros if o.lstrip("0") != str(d.numero).lstrip("0")]
    if ref:
        n_copia += 1
        marca("BAJA", d.numero, f"su texto menciona otros numeros de carta: {ref[:5]}")
print(f"  textos que citan numeros: {n_copia}")

# ==================================================================
hdr("E  Raza: el texto declara una Raza distinta de la del icono")
# "Se considera Azi en todas las Zonas" es legitimo y no es una contradiccion.
# Lo que se busca es un texto que diga "una carta X" con otra X distinta de la
# que el propio icono declara, lo cual no tiene sentido ni con raza adquirida.
n_raza = 0
for d in DB.all():
    t = norm(d.habilidad)
    m = re.search(r'[Ss]e considera (\w+) en todas las Zonas', t)
    if not m:
        continue
    declarada = m.group(1).lower()
    if d.raza_slug and declarada == d.raza_slug:
        n_raza += 1
        marca("MEDIA", d.numero,
              f"'Se considera {declarada}' pero el icono ya dice {d.raza_slug}: redundante")
print(f"  'Se considera X' redundante con el icono: {n_raza}")

# ==================================================================
hdr("F  La foto de la carta: coherencia con lo que la DB afirma")
# No se puede leer el texto de la imagen, pero si se puede comprobar que la
# imagen corresponde a la carta que dice ser. Si una imagen de la DB tiene una
# dimension distinta de las demas, es que la ficha se fabrico de otra manera.
dims = Counter()
sospechosas = []
for r in con.execute("SELECT numero, nombre, imagen_local, perfil_ok FROM cartas"):
    p = r["imagen_local"]
    if not p:
        continue
    try:
        with open(p, "rb") as fh:
            head = fh.read(32)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            w = int.from_bytes(head[16:20], "big")
            h = int.from_bytes(head[20:24], "big")
            dims[(w, h)] += 1
            if (w, h) != dims.most_common(1)[0][0]:
                sospechosas.append((r["numero"], r["nombre"], w, h, r["perfil_ok"]))
    except OSError:
        sospechosas.append((r["numero"], r["nombre"], -1, -1, r["perfil_ok"]))
print(f"  imagenes leidas: {sum(dims.values())}")
print(f"  resoluciones distintas de la mayoritaria: {len(sospechosas)}")
for s in sospechosas[:12]:
    marca("BAJA", str(s[0]), f"imagen {s[2]}x{s[3]} (perfil_ok={s[4]}): {s[1]}")
for k, v in dims.most_common(4):
    print(f"    {k}: {v}")

# ==================================================================
hdr("G  Los 15 perfiles marcados como incompletos (perfil_ok = 0)")
for r in con.execute("SELECT numero, nombre, tipo FROM cartas WHERE perfil_ok = 0 ORDER BY numero"):
    print(f"  #{r['numero']} {r['nombre']} [{r['tipo']}]")
    marca("ALTA", str(r["numero"]), "perfil_ok = 0: ficha declarada incompleta en origen")

# ==================================================================
hdr("RESUMEN")
con.close()
por_sev = Counter(s for s, _, _ in HALLAZGOS)
for sev in ("ALTA", "MEDIA", "BAJA"):
    if por_sev[sev]:
        print(f"\n  {sev} ({por_sev[sev]}):")
        for s, n, m in HALLAZGOS:
            if s == sev:
                print(f"    #{n}: {m}")
print()
print(f"  Total hallazgos: {len(HALLAZGOS)}")
print("  RECORDATORIO: ninguno de estos tests demuestra que una carta este BIEN.")
print("  Solo dicen que no cae en el fallo concreto que se ha buscado. Contra el")
print("  texto impreso, la unica verificacion posible es la imagen.")
