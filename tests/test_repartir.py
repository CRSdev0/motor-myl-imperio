"""Baraja y/o Destierra comparte un presupuesto entre ambos cementerios."""

from __future__ import annotations

import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.efectos import aplicar_programa  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

DB = CardDb.load()
TOTAL = 0
FALLOS: list[str] = []


def chk(desc: str, cond: bool, extra: str = "") -> None:
    global TOTAL
    TOTAL += 1
    if not cond:
        FALLOS.append(f"{desc} [{extra}]")
        print(f"  [FALLA] {desc} {extra}")


def carta_numero(numero: str):
    return next(c for c in DB.all()
                if c.numero.lstrip("0") == numero.lstrip("0"))


def nueva(seed: int = 443) -> Game:
    g = Game([construir_mazo(DB, seed=seed, nombre="A"),
              construir_mazo(DB, seed=seed + 1, nombre="B")],
             DB, seed=seed * 13, nombres=("A", "B"))
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def poner_en_cementerio(g: Game, jugador: int, numero: str = "074") -> CardInst:
    d = carta_numero(numero)
    c = CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=jugador,
                 controller=None, zona=Zone.CEMENTERIO,
                 texto_flags=d.texto_flags)
    g.st.jugadores[jugador].cementerio.append(c)
    return c


def programa_repartir(n: int = 4) -> dict:
    return {
        "op": "repartir",
        "n": n,
        "zonas": ["cementerio"],
        "verbos": [
            {"v": "barajar", "params": {"n": 1, "objetivo": "cementerio"}},
            {"v": "desterrar", "params": {"n": 1, "zonas": ["cementerio"]}},
        ],
    }


print("\n# Repartir el presupuesto de Barajar y/o Desterrar")

# Caso real que motiva el constructor: #194 Fantasma del Puente. Se conserva
# como carta incompleta; aquí se prueba el verbo compuesto, no sus otros textos.
fantasma = carta_numero("194")
chk("#194 contiene el texto impreso del presupuesto compartido",
    "Destierra hasta cuatro cartas de los Cementerios" in fantasma.habilidad
    and "Baraja" in fantasma.habilidad,
    fantasma.habilidad)

g = nueva()
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
p0.cementerio.clear(); p1.cementerio.clear(); g.st.log.clear()
mano_p0 = [poner_en_cementerio(g, 0) for _ in range(3)]
mano_p1 = [poner_en_cementerio(g, 1) for _ in range(3)]
programa = [programa_repartir(4), {"v": "robar", "params": {"n": 1}}]
aplicar_programa(g, programa, 0)
primera = g.elecciones[0]
chk("la primera elección ofrece los Cementerios de ambos dueños",
    primera.maximo == 4 and primera.n == 4 and primera.minimo == 0
    and set(primera.candidatos) == {c.uid for c in mano_p0 + mano_p1},
    str(primera.candidatos))

# Se elige una carta, se agrega otra y se confirma «seguir» con la lista actual.
# La confirmación no reejecuta la primera fase.
a, b = mano_p0[0], mano_p1[0]
g.aplicar(Action.elegir_cartas([a.uid]))
chk("la elección parcial todavía no mueve la primera carta",
    a.zona is Zone.CEMENTERIO and len(g.elecciones) == 1)
g.aplicar(Action.elegir_cartas([a.uid, b.uid]))
chk("la selección acumulada todavía permite agregar o confirmar",
    len(g.elecciones) == 1 and a.zona is Zone.CEMENTERIO
    and b.zona is Zone.CEMENTERIO)
g.aplicar(Action.elegir_cartas([a.uid, b.uid]))
segunda = g.elecciones[0]
chk("al confirmar Barajar, abre Desterrar solo con el presupuesto restante",
    segunda.clave.endswith(":desterrar") and segunda.maximo == 2
    and segunda.n == 2 and a.uid not in segunda.candidatos
    and b.uid not in segunda.candidatos,
    f"clave={segunda.clave}, max={segunda.maximo}, candidatos={segunda.candidatos}")
chk("las dos cartas seleccionadas van al Castillo de sus dueños",
    a.zona is Zone.CASTILLO and b.zona is Zone.CASTILLO
    and a in p0.castillo and b in p1.castillo,
    f"a={a.zona.value}, b={b.zona.value}")
revelaciones = [e for e in g.st.log.events if e.tipo == "mostrar_carta"]
movimientos = [e for e in g.st.log.events if e.tipo == "mover"
               and e.datos.get("razon") == "barajada"]
mezclas = [e for e in g.st.log.events if e.tipo == "barajar_castillo"
           and e.datos.get("razon") == "barajada"]
chk("las cartas se muestran públicamente antes de ocultarse",
    {e.datos.get("uid") for e in revelaciones} == {a.uid, b.uid}
    and all(e.datos.get("publica") and e.datos.get("destinatarios") == [0, 1]
            and e.datos.get("motivo") == "barajada_desde_cementerio"
            for e in revelaciones)
    and max(e.tick for e in revelaciones) < min(e.tick for e in movimientos),
    f"mostrar={[e.datos for e in revelaciones]}, mover={[e.tick for e in movimientos]}")
chk("se baraja exactamente una vez cada Castillo intervenido",
    len(mezclas) == 2 and {e.jugador for e in mezclas} == {0, 1},
    str([e.datos for e in mezclas]))
chk("la carta que sigue en el programa espera a completar ambas fases",
    not [e for e in g.st.log.events if e.tipo == "robar"],
    "Robar se ejecutó antes de elegir las cartas a Desterrar")

c, d = mano_p1[1], mano_p0[1]
g.aplicar(Action.elegir_cartas([c.uid]))
chk("la segunda fase también conserva su selección parcial",
    c.zona is Zone.CEMENTERIO and len(g.elecciones) == 1)
g.aplicar(Action.elegir_cartas([c.uid, d.uid]))
chk("Desterrar usa el dueño de cada carta y completa las cuatro",
    c.zona is Zone.DESTIERRO and d.zona is Zone.DESTIERRO
    and c in p1.destierro and d in p0.destierro
    and sum(x.zona in (Zone.CASTILLO, Zone.DESTIERRO)
            for x in mano_p0 + mano_p1) == 4,
    f"P0={[(x.uid, x.zona.value) for x in mano_p0]}, "
    f"P1={[(x.uid, x.zona.value) for x in mano_p1]}")
chk("la fase Desterrar no agrega barajados ni supera el presupuesto",
    len([e for e in g.st.log.events if e.tipo == "barajar_castillo"
         and e.datos.get("razon") == "barajada"]) == 2
    and len([e for e in g.st.log.events if e.tipo == "mover"
             and e.datos.get("razon") == "desterrada"]) == 2,
    "se barajaron más Castillos o se movieron más de cuatro cartas")
chk("el resto del programa continúa después de la segunda elección",
    len([e for e in g.st.log.events if e.tipo == "robar" and e.jugador == 0]) == 1,
    "no se reanudó el programa bajo el controlador original")

# Elegir 0 para Barajar deja todo el presupuesto para Desterrar; elegir menos
# de ese máximo requiere confirmación, pero no provoca un barajado incidental.
g = nueva(449)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
p0.cementerio.clear(); p1.cementerio.clear(); g.st.log.clear()
solo = poner_en_cementerio(g, 1)
otra = poner_en_cementerio(g, 0)
aplicar_programa(g, [programa_repartir(3)], 0)
g.aplicar(Action.elegir_cartas([]))
segunda = g.elecciones[0]
chk("elegir cero en Barajar habilita el máximo completo para Desterrar",
    segunda.maximo == 2 and solo.uid in segunda.candidatos
    and otra.uid in segunda.candidatos
    and solo.zona is Zone.CEMENTERIO,
    f"max={segunda.maximo} candidatos={segunda.candidatos}")
g.aplicar(Action.elegir_cartas([solo.uid]))
chk("una selección parcial en la segunda fase no se mueve antes de confirmar",
    solo.zona is Zone.CEMENTERIO and len(g.elecciones) == 1)
g.aplicar(Action.elegir_cartas([solo.uid]))
chk("el Destierro elegido se resuelve sin barajar ningún Castillo",
    solo.zona is Zone.DESTIERRO and not g.elecciones
    and not [e for e in g.st.log.events if e.tipo == "barajar_castillo"],
    f"zona={solo.zona.value}")

# Presupuesto cero ni siquiera abre la primera selección aunque existan cartas.
g = nueva(457)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
p0.cementerio.clear(); p1.cementerio.clear(); g.st.log.clear()
presentes = [poner_en_cementerio(g, 0), poner_en_cementerio(g, 1)]
r = aplicar_programa(g, [programa_repartir(0)], 0)
chk("repartir cero no abre elección ni altera los Cementerios",
    not g.elecciones and all(c.zona is Zone.CEMENTERIO for c in presentes)
    and not [e for e in g.st.log.events if e.tipo == "barajar_castillo"],
    str(r))

# Uso real del constructor por un disparador disponible. #121 Tanin tiene un
# ETB soportado; su máximo dinámico se valida como diferencia de Oros, sin
# generalizar la fórmula a #155 ni a otras cantidades calculadas.
g = nueva(463)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
p0.reserva_oro.clear(); p0.oro_pagado.clear()
p1.reserva_oro.clear(); p1.oro_pagado.clear()
for _ in range(4):
    g.st.oro_de_prueba(0)
for _ in range(2):
    g.st.oro_de_prueba(1)
tanin_def = carta_numero("121")
tanin = CardInst(uid=g.st.nuevo_uid(), def_id=tanin_def.id, owner=0,
                 controller=0, zona=Zone.MANO,
                 texto_flags=tanin_def.texto_flags)
p0.mano.append(tanin)
candidatas_etb = [poner_en_cementerio(g, 0), poner_en_cementerio(g, 0),
                  poner_en_cementerio(g, 1), poner_en_cementerio(g, 1)]
g.st.activo = g.st.turno_de = 0
g.st.inactivo = 1
g.st.tp = TP.VIGILIA_LIBRE
g.st.log.clear()
g.aplicar(Action.jugar(tanin.uid))
# #121 declara «reduce su coste por cada carta que Botes»: el Paso B1 abre una
# elección opcional antes de la entrada. Aquí se prueba el constructor del ETB,
# no la reducción, así que se Bota 0.
if g.elecciones and g.elecciones[0].clave.startswith("jugar_botar:"):
    assert "0" in g.elecciones[0].opciones, g.elecciones[0].opciones
    g.aplicar(Action.elegir_opcion("0"))
entrada_tanin = g.habilidades[tanin_def.id]
etb = [e for e in g.st.log.events if e.tipo == "etb_dispara"
       and e.datos.get("carta") == tanin.uid]
cantidad = [e for e in g.st.log.events if e.tipo == "repartir_cantidad"]
pend = g.elecciones[0] if g.elecciones else None
chk("#121 tiene conectado el ETB de su cláusula compuesta y la reducción por Botar",
    len(entrada_tanin["programa"]) == 1
    and entrada_tanin["programa"][0].get("evento") == "etb"
    and entrada_tanin["programa"][0].get("op") == "repartir"
    and entrada_tanin.get("completo_carta") is True
    and entrada_tanin.get("reduccion_por_botar") == {"minimo": 1},
    str(entrada_tanin))
chk("jugar el Tanin real dispara ETB y calcula cuatro menos dos Oros",
    tanin.zona is Zone.LINEA_DEFENSA and bool(etb)
    and cantidad and cantidad[-1].datos.get("propios") == 4
    and cantidad[-1].datos.get("rival") == 2
    and cantidad[-1].datos.get("resultado") == 2,
    f"zona={tanin.zona.value}, ETB={bool(etb)}, calc="
    f"{cantidad[-1].datos if cantidad else None}")
chk("la primera elección real ofrece las cuatro cartas de ambos Cementerios",
    pend is not None and pend.maximo == 2
    and set(pend.candidatos) == {c.uid for c in candidatas_etb},
    str(pend))

# Se confirma una selección parcial de Barajar, lo que abre la segunda elección
# con el presupuesto restante. La última carta se elige y confirma; al terminar
# queda resuelto el ETB y no reaparece la primera fase.
barajada_etb, desterrada_etb = candidatas_etb[0], candidatas_etb[2]
g.aplicar(Action.elegir_cartas([barajada_etb.uid]))
chk("la selección de Barajar espera confirmación y aún no mueve",
    barajada_etb.zona is Zone.CEMENTERIO and len(g.elecciones) == 1,
    f"zona={barajada_etb.zona.value}, pendientes={len(g.elecciones)}")
g.aplicar(Action.elegir_cartas([barajada_etb.uid]))
pend = g.elecciones[0] if g.elecciones else None
chk("confirmar Barajar abre Desterrar con el presupuesto de una carta",
    pend is not None and ":1:desterrar" in pend.clave
    and pend.maximo == 1 and desterrada_etb.uid in pend.candidatos
    and barajada_etb.uid not in pend.candidatos
    and barajada_etb.zona is Zone.CASTILLO,
    str(pend))
g.aplicar(Action.elegir_cartas([desterrada_etb.uid]))
chk("el ETB real finaliza las dos elecciones con una carta en cada destino",
    not g.elecciones and barajada_etb in p0.castillo
    and desterrada_etb in p1.destierro
    and tanin.zona is Zone.LINEA_DEFENSA,
    f"pendientes={len(g.elecciones)}, destinos="
    f"{barajada_etb.zona.value}/{desterrada_etb.zona.value}")
chk("la continuación del ETB no vuelve a ejecutar la primera elección",
    len([e for e in g.st.log.events if e.tipo == "etb_dispara"
         and e.datos.get("carta") == tanin.uid]) == 1
    and len([e for e in g.st.log.events if e.tipo == "eleccion_resuelta"
             and e.datos.get("clave", "").startswith("repartir:0:")]) == 2,
    "se duplicó el disparador o no se resolvieron las dos fases")

print(f"\n{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print(f"  - {f}")
    raise SystemExit(1)
print("OK: presupuesto común, dueños, Mostrar previo y reanudación")
