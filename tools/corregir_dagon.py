"""Reescribe el programa de Dagon (#073) segun el dictamen 03.

La version anterior estaba construida sobre una premisa que el dictamen 03
revoco (D21.1). decia:

  - que Dagon "se considera Azi"  -> NO. Dagon es Dragon, y no existe ninguna
    carta con la clausula "Se considera X en todas las Zonas".
  - que su ETB buscaba "una carta Azi" por RAZA -> NO. Dice "una carta **de
    nombre** Azi", que es concordancia lexica (DAR Furia 4.9).
  - que su continua contaba "Oro Azi" por RAZA -> NO, y ademas el dictamen 02
    (D10.2) queda anulado entero.

Ademas se marcaba como carta inerte, y no lo es: hay tres Oros Azi imprimidos
(#175) y dos Allies que se convierten en Oro conservando su nombre (#151, #152).
"""
import io
import json

P = 'datos/programas/base.json'
d = json.load(io.open(P, encoding='utf-8'))
c = d['cartas']['0073']

import sqlite3
con = sqlite3.connect('myl_vigilantes.sqlite')
con.row_factory = sqlite3.Row
# El numero se guarda con ceros ('073'), y TRIM no quita ceros. Por eso el
# CAST: comparar con '73' a pelo no encontraba nada y devolvia None.
fila = con.execute("SELECT habilidad FROM cartas WHERE CAST(numero AS INTEGER) = 73").fetchone()
con.close()
if fila is None:
    raise SystemExit('no se encontro la carta 73 en la base')

c['texto'] = " ".join((fila['habilidad'] or '').split())
c['programa'] = [
    {"evento": "etb", "clave": "etb:busca_de_nombre_azi",
     "op": "secuencia", "pasos": [
         {"v": "buscar", "params": {"n": 1, "destino": "mano",
                                    "filtro": "nombre_azi", "castillo": "propio"}}]},
]
c['continuas'] = [
    {"clave": "cont:dagon_oro_azi",
     "texto": "Gana 2 de Fuerza por cada Oro Azi de DISTINTO NOMBRE que controles.",
     "ambito": "solo_fuente",
     "condiciones": [],
     "efectos": [{"tipo": "fuerza_por", "valor": 2,
                  "contar": {"tipo": "oro_azi", "raiz": "azi",
                            "zonas": ["Reserva de Oro", "Oro pagado"]}}]},
]
c['completo'] = False
c['completo_carta'] = False
c['pendiente'] = (
    "NO es inerte (corregido). El dictamen 03 (D21.1) revoco D10.2 del dictamen 02: la clausula "
    "'Se considera X en todas las Zonas' NO existe en ninguna de las 302 cartas y era una invencion de "
    "la API de la que se copio la base. Dagon es de Raza DRAGON, no Azi. Su ETB busca 'una carta DE "
    "NOMBRE Azi', que es concordancia lexica de nombre (DAR Furia Extendido 4.9), no un filtro de "
    "raza. PENDIENTE: (1) registrar el filtro 'nombre_azi' en el mini-lenguaje de filtros, que es un "
    "arquetipo por lista explicita y no una regex sobre el nombre, porque la regla lexical no "
    "reproduce la clasificacion real (Nephilim TITANICO y Los Siete SELLOS son miembros aunque no "
    "tengan el token exacto, y Angel RAZIEL y Aniquilar TITANES no lo son aunque lo tengan); "
    "(2) implementar el renombre por instancia de #075 Valefor, que al convertirse pasa a llamarse "
    "'Azi' (D17.3) y necesita CardInst.nombre_efectivo; (3) el efecto de buscar pide eleccion de "
    "carta, que todavia no existe.")

io.open(P, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
print('#073 Dagon reescrito segun el dictamen 03')
print('  texto:', c['texto'][:100])
print('  continuo:', c['continuas'][0]['texto'])
