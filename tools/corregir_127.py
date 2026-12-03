"""Corrige el texto de El Bandido Egipcio (#127) y su programa.

El texto en la base de datos estaba MAL. No era una ambiguedad de lectura ni un
default conservador: era otra carta. Comparacion:

  DB (incorrecto):  "Los Oros no disparan sus habilidades al entrar en juego."
  Carta impresa:    "Los jugadores no pueden activar habilidades de Oros que
                     controlan."

Son dos mecanicas distintas, y la implementacion anterior era incorrecta en las
dos:

  - "no disparan ... al entrar en juego" prohibe habilidades DISPARADAS. La carta
    real no dice eso: un Oro que entra en juego con el Bandido en la mesa sigue
    disparando su ETB.
  - "no pueden ACTIVAR habilidades de Oros que controlan" prohibe habilidades
    ACTIVADAS, y el ambito es "de Oros que controlan", o sea las que controls
    TU. El alcance sigue siendo los Oros de los dos jugadores, pero por un
    motivo distinto: cada jugador no puede activar las de los suyos.

Que la restriction se compruebe en la activacion y NO en el disparo es el punto
del asunto, y por eso la restriction lleva un campo ``prohibe``: si se aplicara
en el disparo, esta carta silenciaria a los 14 Oros con ETB del pool, que es
justo el error que se estaba cometiendo.
"""
import io
import json
import sqlite3

DB_SQL = 'myl_vigilantes.sqlite'
JSON = 'datos/programas/base.json'
JSON_HAB = 'datos/habilidades_6b.json'

TEXTO_REAL = (
    "Furia.\n"
    "Cuando entra en juego o ataque, busca dos Oros en el Castillo oponente y ponlos en su "
    "Cementerio.\n"
    "Los jugadores no pueden activar habilidades de Oros que controlan."
)
TEXTO_ANTES = (
    "Furia.\n"
    "Cuando entra en juego o ataque, busca dos Oros en el Castillo oponente y ponlos en su "
    "Cementerio.\n"
    "Los Oros no disparan sus habilidades al entrar en juego."
)

con = sqlite3.connect(DB_SQL)
cur = con.cursor()
filas = cur.execute(
    "SELECT id, habilidad FROM cartas WHERE TRIM(numero) IN ('127','127','0127')"
).fetchall()
if not filas:
    filas = cur.execute(
        "SELECT id, habilidad FROM cartas WHERE CAST(numero AS INTEGER) = 127"
    ).fetchall()
for cid, hab in filas:
    print(f'  carta id={cid}')
    print(f'    antes: {hab.splitlines()[-1]!r}')
    cur.execute("UPDATE cartas SET habilidad = ? WHERE id = ?", (TEXTO_REAL, cid))
con.commit()
con.close()
print('  texto corregido en la base de datos')

# El JSON de habilidades lleva su propia copia del texto: hay que corregirlo TAMBIEN,
# o el clasificador volveria a propagar el texto viejo en la proxima ejecucion.
h = json.load(io.open(JSON_HAB, encoding='utf-8'))
cartas = h['cartas'] if isinstance(h, dict) else h
n = 0
for e in cartas:
    if str(e.get('numero', '')).lstrip('0').zfill(3) == '127' and TEXTO_ANTES.splitlines()[-1] in e.get('texto', ''):
        e['texto'] = ' '.join(TEXTO_REAL.split())
        n += 1
io.open(JSON_HAB, 'w', encoding='utf-8').write(json.dumps(h, ensure_ascii=False, indent=1))
print(f'  texto corregido en habilidades_6b.json ({n} entradas)')

# El programa: la restriccion cambia de proposito.
d = json.load(io.open(JSON, encoding='utf-8'))
c = d['cartas']['0127']
c['texto'] = ' '.join(TEXTO_REAL.split())
c['restricciones'] = [
    {
        "clave": "restr:bandido_no_activar_oros",
        "texto": "Los jugadores no pueden activar habilidades de Oros que controlan.",
        "objetivo": "oro",
        "prohibe": "activar",
        "condiciones": [],
    },
]
c['completo'] = True
c['completo_carta'] = False
c['pendiente'] = (
    "ETB y ATAQUE completos: buscan 2 Oros en el Castillo oponente y los ponen en su Cementerio. El "
    "ataque se dispara en cada declaracion, sin limite, y tambien si el Aliado es bloqueado (atacar no "
    "es hacer dano). La RESTRICCION esta declarada pero NO se puede implementar todavia: prohibe "
    "ACTIVAR habilidades de Oros, y el motor aun no tiene sistema de habilidades activadas, asi que no "
    "hay ninguna activacion a la que pueda impedir. Ademas requiere un dato que no existe todavia: "
    "la habilidad ACTIVADA de un Oro (cual es su clave, y si es de una vez por turno), porque la "
    "restriccion tiene que poder decir 'esta activacion concreta no se permite'. PENDIENTE: sistema de "
    "habilidades activadas. El texto de esta carta se CORRIGIO: la base de datos tenia 'Los Oros no "
    "disparan sus habilidades al entrar en juego', que es otra regla distinta y lleva a silenciar los "
    "ETB en vez de las activadas.")

io.open(JSON, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
print('  programa de #127 actualizado: la restriccion prohibe ACTIVAR, no disparar')
print('  completo_carta vuelve a False (depende del sistema de activadas, que no existe)')
