"""Importa el texto de habilidad transcrito desde las imagenes a la base.

POLITICA (decidida): la transcripcion manda. Donde discrepe de la base, gana la
transcripcion, sin pedir permiso carta por carta. La razon esta en los numeros:
10 de 10 cartas verificadas contra la imagen 결과 la transcripcion es correcta,
y las 15 fichas de `perfil_ok = 0` tambien. La base, en cambio, tiene la
habilidad de otra carta (#019), una coste inventado (#023), un "de distinto coste"
que no esta (#024) y una regla reescrita entera (#022).

Que se guarden TRES campos y no uno:

  habilidad          -> keywords en linea + cuerpo, como lo espera el motor.
                         Es el campo que leen el clasificador y los filtros.
  palabras_clave     -> las keywords sueltas. La columna existia vacia en las
                         302 cartas, asi que no se inventa nada: se llena.
  habilidad_cursiva  -> los tramos en cursiva, uno por linea. Columna NUEVA.

Por que hace falta la tercera: la cursiva es donde viven las restricciones
("No puede ser Anulado", "Esta habilidad no puede ser cancelada", "Este efecto no
puede ser prevenido"), que es justo la capa que el motor todavia no tiene
implementada. Si la cursiva se perdiera al pegar, se volveria a perder lo mismo
que se perdio la primera vez.

Uso:
    python tools/importar_texto.py <fichero.md> [...]      # informa, no escribe
    python tools/importar_texto.py --aplicar <fichero.md>   # escribe
"""
import argparse
import io
import os
import re
import shutil
import sqlite3
import sys
import time
import unicodedata
from datetime import datetime

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(RAIZ, 'myl_vigilantes.sqlite')
COPIAS = os.path.join(RAIZ, 'datos', 'copias')


def norm(t):
    return " ".join(unicodedata.normalize('NFC', t or '').split())


def parse(path):
    """Lee el .md y devuelve {numero: {keywords, cursiva, texto}}."""
    texto = io.open(path, encoding='utf-8').read()
    cartas, actual, clave = {}, None, None
    for linea in texto.splitlines():
        if linea.startswith('## '):
            actual, clave = None, None
            continue
        m = re.match(r'^###\s+(\d{3})\s*$', linea)
        if m:
            actual = m.group(1)
            cartas[actual] = {'keywords': '', 'cursiva': '', 'texto': ''}
            clave = None
            continue
        if actual is None:
            continue
        nuevo = next((k for k in ('keywords', 'cursiva', 'texto')
                      if linea.startswith(k + ':')), None)
        if nuevo is not None:
            clave = nuevo
            cartas[actual][nuevo] = linea[len(nuevo) + 1:].strip()
            continue
        if clave is not None:
            cartas[actual][clave] = (cartas[actual][clave] + ' ' + linea.strip()).strip()
    for c in cartas.values():
        for k in ('keywords', 'cursiva'):
            v = c[k]
            # El agente marca el bloque de cursiva con `|-` de YAML, y hay dos
            # formas: en su propia linea o pegado al `cursiva:`. En las dos se
            # colaba el marcador dentro del texto y la columna acababa guardando
            # "|- No puede ser Anulado...", que es basura como dato.
            v = re.sub(r'(?m)^\s*\|[-+]?\s*$', ' ', v)
            v = re.sub(r'^\s*\|[-+]?\s*', ' ', v)
            v = re.sub(r'(?<=\S)\s+\|\s*', ' | ', v)
            c[k] = '' if v.strip() == 'ninguna' else norm(v)
        # los tramos de cursiva se guardan separados por ' | ' en un unico campo
        c['cursiva'] = ' | '.join(t.strip() for t in c['cursiva'].split('|') if t.strip())
        c['texto'] = norm(c['texto'])
    return cartas


def habilidad_final(c):
    """Como queda `habilidad`: keywords en linea + cuerpo.

    El agente es inconsistente: a veces repite la keyword dentro de `texto` y a
    veces solo la deja en su campo `keywords`. Se comprueba antes de anteponerla
    para no duplicarla, que fue un error de la v1 de esta herramienta.
    """
    kw, txt = c.get('keywords', ''), c.get('texto', '')
    if kw and not norm(txt).startswith(norm(kw)):
        txt = (kw + ' ' + txt).strip()
    return norm(txt)


def frases(t):
    return [f.strip() for f in re.split(r'(?<=[a-z\)])\.\s+', norm(t)) if f.strip()]


def solo_en_base(a, b):
    """Frases que estan en `a` y no en `b`."""
    return [x for x in frases(a) if norm(x) not in norm(b)]


def solo_en_nuevo(a, b):
    """Frases que estan en `b` y no en `a`."""
    return [x for x in frases(b) if norm(x) not in norm(a)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ficheros', nargs='+')
    ap.add_argument('--aplicar', action='store_true',
                    help='escribe en la base. Sin esto solo informa.')
    args = ap.parse_args()

    cartas = {}
    for f in args.ficheros:
        if not os.path.exists(f):
            print(f"  NO EXISTE: {f}")
            continue
        for k, v in parse(f).items():
            cartas.setdefault(k, v)
    print("=" * 78)
    print(f"LOTES: {len(args.ficheros)}  CARTAS TRANSCRITAS: {len(cartas)}")
    print("=" * 78)
    if not cartas:
        print("  nada que importar")
        return 1

    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row

    # Una transcripcion vacia NO significa "la carta no tiene texto": significa
    # que no se leyo. Borrar la habilidad por un marcador de exclusion seria un
    # dano silencioso y dificil de detectar, porque el resultado es una carta
    # sin habilidad que parece correcta.
    #
    # Casos reales: 015, 016 y 017 (arte conceptual) llegan con la linea
    # "(excluida, no transcribir)". Su texto en la base es una copia de la carta
    # base (#001, #031, #008) y no se ha tocado. Borrarlo es otra decision, y no
    # se toma por accidente al importar.
    vacias, cambios, iguales, no_encontradas = [], [], [], []
    solo_estilo = []
    for num, c in sorted(cartas.items()):
        fila = con.execute('SELECT id, nombre, habilidad, palabras_clave, habilidad_cursiva '
                           'FROM cartas WHERE TRIM(numero) = ?', (num,)).fetchone()
        if fila is None:
            no_encontradas.append(num)
            continue
        if not c['texto'].strip():
            vacias.append((num, fila['nombre']))
            continue
        nuevo = habilidad_final(c)
        antes = norm(fila['habilidad'])
        if antes == nuevo:
            iguales.append(num)
        else:
            cambios.append({
                'num': num, 'id': fila['id'], 'nombre': fila['nombre'],
                'antes': antes, 'despues': nuevo,
                'cursiva': c['cursiva'], 'keywords': c['keywords'],
            })
        # Las columnas de ESTILO se escriben SIEMPRE, aunque el texto no haya
        # cambiado. La primera version de este script solo las escribia dentro
        # del bucle de `cambios`, y por eso 180 cartas se quedaron sin keywords
        # ni cursiva: su texto era identico al que ya habia, y se las saltaba.
        # El resultado era que el 88% de las cartas no tenian nada en
        # `palabras_clave`, y 50 de ellas empiezan el texto por "Furia." o
        # "Exhumar." con la columna vacia. Parecia un fallo de la transcripcion
        # y era del importador.
        if (c['keywords'] or c['cursiva']) and (
                (fila['palabras_clave'] or '') != c['keywords']
                or (fila['habilidad_cursiva'] or '') != c['cursiva']):
            solo_estilo.append({
                'num': num, 'id': fila['id'], 'nombre': fila['nombre'],
                'keywords': c['keywords'], 'cursiva': c['cursiva'],
            })

    print(f"  sin cambio de texto:   {len(iguales)}")
    print(f"  con cambio de texto:   {len(cambios)}")
    print(f"  solo cambian keywords/cursiva: {len(solo_estilo)}")
    print(f"  no en la base: {len(no_encontradas)}  {no_encontradas}")
    if vacias:
        print(f"  SIN TEXTO en la transcripcion, NO se tocan: {len(vacias)}")
        for n, nombre in vacias:
            print(f"      #{n} {nombre}   (queda como estaba)")
    graves = 0
    for c in cambios:
        fb, fd = frases(c['antes']), frases(c['despues'])
        if len(fb) != len(fd) or len(solo_en_base(c['antes'], c['despues'])) >= 2:
            graves += 1
    print(f"  de los cambios, {graves} son de texto estructurado (frases distintas)")

    if cambios:
        print()
        print("-" * 78)
        for c in cambios[:6]:
            print(f"[{c['num']}] {c['nombre']}")
            print(f"  - {c['antes'][:150]}")
            print(f"  + {c['despues'][:150]}")
            if c['cursiva']:
                print(f"  * cursiva: {c['cursiva'][:110]}")
        if len(cambios) > 6:
            print(f"  ... y {len(cambios) - 6} mas")

    if not args.aplicar:
        print()
        print("SOLO INFORME. No se ha escrito nada. Anade --aplicar para escribir.")
        con.close()
        return 0

    os.makedirs(COPIAS, exist_ok=True)
    marca = datetime.now().strftime('%Y%m%d_%H%M%S')
    copia = os.path.join(COPIAS, f'cartas_antes_{marca}.sqlite')
    shutil.copy2(DB, copia)
    print()
    print(f"COPIA DE SEGURIDAD: {copia}")

    columnas = {r['name'] for r in con.execute('PRAGMA table_info(cartas)')}
    if 'habilidad_cursiva' not in columnas:
        con.execute('ALTER TABLE cartas ADD COLUMN habilidad_cursiva TEXT')
        print("columna habilidad_cursiva creada")

    for c in cambios:
        con.execute('UPDATE cartas SET habilidad = ?, palabras_clave = ?, '
                    'habilidad_cursiva = ? WHERE id = ?',
                    (c['despues'], c['keywords'], c['cursiva'], c['id']))
    for c in solo_estilo:
        con.execute('UPDATE cartas SET palabras_clave = ?, habilidad_cursiva = ? '
                    'WHERE id = ?', (c['keywords'], c['cursiva'], c['id']))
    con.commit()
    print(f"ESCRITAS {len(cambios)} de habilidad y {len(solo_estilo)} de keywords/cursiva.")
    con.close()
    print()
    print("Ahora hay que reejecutar el clasificador, que deriva de la base:")
    print("  python tools\\clasificar_habilidades.py")
    print("  python tools\\validar_habilidades.py")
    print("  python tests\\run_all.py")
    return 0


if __name__ == '__main__':
    sys.exit(main())
