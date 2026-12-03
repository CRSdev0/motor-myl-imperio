"""Parsea un .md de texto de habilidad y lo contrasta con la base.

Compara normalizando espacios y saltos de linea, porque la tarjeta viene con las
lineas como estan impresas y la base las tiene en otro formato. Lo que se
compara es la SECUENCIA DE PALABRAS, que es lo que importa para las reglas.

Clasifica cada diferencia porque no es lo mismo un fallo que otro:
  - FALTA   : lo que dice la transcripcion y no esta en la base -> la base
              perdio texto, que es el fallo que ya conocemos.
  - SOBRA   : lo que esta en la base y no en la transcripcion -> la base se
              invento texto.
  - CAMBIA  : mismo numero de frases aprox pero distinto contenido -> regla
              distinta, como el caso #127.

Solo informa. No escribe nada en la base.
"""
import json
import os
import re
import sqlite3
import sys
import unicodedata
from difflib import SequenceMatcher

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    RAIZ, 'datos', 'verificacion', 'texto', 'transcripcion_010_030.md')


def norm(t):
    t = unicodedata.normalize('NFC', t or '')
    return " ".join(t.split())


def texto_efectivo(c):
    """Reconstruye el texto como lo guarda la base: keywords en linea + texto.

    El agente es INCONSISTENTE con las keywords: en unas cartas las repite
    dentro del campo `texto` (Mammon, Guerra Celestial) y en otras solo las deja
    en su campo `keywords` (Trono del Cielo). La base las guarda siempre en
    linea, dentro de `habilidad`.

    Comparar solo `texto` contra `habilidad` producia un falso positivo en cada
    carta del segundo grupo, y dio lugar a acusar al agente de haberse comido
    "Única." del Trono del Cielo cuando lo habia puesto bien en su campo.

    Y al arreglar eso, anteponer las keywords a ciegas duplication las que ya
    estaban dentro de `texto`, que es el error contrario. Por eso se comprueba
    si el texto ya empieza por la keyword antes de anteponerla.
    """
    kw = (c.get('keywords') or '').strip()
    if kw and kw != 'ninguna' and not norm(c.get('texto', '')).startswith(norm(kw)):
        c = dict(c)
        c['texto'] = (kw + ' ' + (c.get('texto') or '')).strip()
    return norm(c.get('texto') or '')


def parse(path):
    """Lee el .md y devuelve {numero: {keywords, cursiva, texto}}.

    El truco esta en reconocer los PREFIJOS de campo en cualquier momento, no
    solo al principio de la carta. Sin eso, un bloque `cursiva: |-` con varias
    lineas se comia el campo `texto` entero, que es exactamente lo que paso en
    la primera version de este script: las 18 salian con 0 caracteres de texto y
    el diff decia que la base tenia texto de sobra en las 18. Un bug del parser
    que sale disfrazado de error de datos, que es lo peor.
    """
    texto = io_open(path)
    cartas = {}
    actual = None
    clave = None
    for linea in texto.splitlines():
        if linea.startswith('## '):
            # Seccion final (SIN LEER, CONTROL...). Aqui se acaba el bloque de
            # cartas. Sin esta linea esas lineas se pegaban al campo `texto` de
            # la ultima carta y Angeles Gabriel salia con 519 caracteres.
            actual = None
            clave = None
            continue
        m = re.match(r'^###\s+(\d{3})\s*$', linea)
        if m:
            actual = m.group(1)
            cartas[actual] = {'keywords': '', 'cursiva': '', 'texto': ''}
            clave = None
            continue
        if actual is None:
            continue
        # ¿esta linea abre un campo nuevo?
        nuevo = None
        for k in ('keywords', 'cursiva', 'texto'):
            if linea.startswith(k + ':'):
                nuevo = k
                break
        if nuevo is not None:
            clave = nuevo
            cartas[actual][nuevo] = linea[len(nuevo) + 1:].strip()
            continue
        if clave is None:
            continue
        if clave == 'cursiva':
            cartas[actual]['cursiva'] = (cartas[actual]['cursiva'] + ' ' + linea.strip()).strip()
        else:
            cartas[actual][clave] = (cartas[actual][clave] + ' ' + linea.strip()).strip()
    for c in cartas.values():
        for k in ('keywords', 'cursiva'):
            if c[k].strip() == 'ninguna':
                c[k] = ''
            c[k] = " ".join(c[k].split())
    return cartas


def io_open(p):
    return open(p, encoding='utf-8').read()


cartas = parse(MD)
con = sqlite3.connect(os.path.join(RAIZ, 'myl_vigilantes.sqlite'))
con.row_factory = sqlite3.Row

print("=" * 78)
print(f"PARSEADO: {len(cartas)} cartas desde {os.path.basename(MD)}")
print("=" * 78)

iguales, faltan, sobran, cambian = [], [], [], []
for num, c in sorted(cartas.items()):
    fila = con.execute('SELECT nombre, habilidad FROM cartas WHERE TRIM(numero) = ?',
                       (num,)).fetchone()
    if fila is None:
        print(f"  #{num}: NO ESTA EN LA BASE")
        continue
    base = norm(fila['habilidad'])
    transc = texto_efectivo(c)
    if base == transc:
        iguales.append(num)
        continue
    sm = SequenceMatcher(None, base, transc)
    comunes = sum(b.size for b in sm.get_matching_blocks())
    # frases (puntos) de cada uno
    fb = [x for x in re.split(r'(?<=[a-z\)])\.\s+', base) if x.strip()]
    ft = [x for x in re.split(r'(?<=[a-z\)])\.\s+', transc) if x.strip()]
    if len(ft) > len(fb):
        faltan.append((num, fila['nombre'], base, transc, fb, ft))
    elif len(ft) < len(fb):
        sobran.append((num, fila['nombre'], base, transc, fb, ft))
    else:
        cambian.append((num, fila['nombre'], base, transc, fb, ft))

print(f"  identicas: {len(iguales)}  -> {iguales}")
print(f"  FALTAN texto en la base: {len(faltan)}")
print(f"  SOBRA texto en la base:  {len(sobran)}")
print(f"  CAMBIA el texto:         {len(cambian)}")

for etiqueta, grupo in (("FALTA", faltan), ("SOBRA", sobran), ("CAMBIA", cambian)):
    for num, nombre, base, transc, fb, ft in grupo:
        print()
        print("-" * 78)
        print(f"[{etiqueta}] #{num} {nombre}   (base {len(base)} ch / transc {len(transc)} ch)")
        print(f"  frases: base={len(fb)} transc={len(ft)}")
        print("  --- BASE ---")
        print(f"  {base}")
        print("  --- TRANSCRIPCION ---")
        print(f"  {transc}")
        solo_base = [x for x in fb if norm(x) not in transc]
        solo_trans = [x for x in ft if norm(x) not in base]
        if solo_base:
            print("  SOLO EN LA BASE:")
            for x in solo_base:
                print(f"    - {x.strip()}")
        if solo_trans:
            print("  SOLO EN LA TRANSCRIPCION:")
            for x in solo_trans:
                print(f"    + {x.strip()}")

# Cursivas declaradas
print()
print("=" * 78)
print("CURSIVAS DECLARADAS (donde la base pierde texto, segun la muestra previa)")
print("=" * 78)
for num, c in sorted(cartas.items()):
    if c['cursiva']:
        fila = con.execute('SELECT habilidad FROM cartas WHERE TRIM(numero) = ?',
                           (num,)).fetchone()
        base = norm(fila['habilidad'] if fila else '')
        dentro = [t for t in c['cursiva'].split('\n') if t.strip() and norm(t) in base]
        estado = 'dentro' if len(dentro) == len([t for t in c['cursiva'].split('\n') if t.strip()]) else 'FUERA'
        print(f"  #{num} [{estado}] {c['cursiva'][:90]}")
con.close()
