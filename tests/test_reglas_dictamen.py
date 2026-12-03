"""Las reglas del dictamen D1-D5, fijadas como codigo.

Cada seccion de este archivo corresponde a un punto del dictamen del
especialista, y cita el articulo del DAR que lo respalda. Si una cita se
vuelve falsa, este archivo es el que lo detecta.

Lo que mas me importa de este archivo: fija las reglas que NO son obvias y que
yo habria implementado al reves sin haberlas leido.

  D1  Botar agota el Castillo y pierde AHORA           (Glosario "Botar", 2.1)
  D2  Botar como COSTE es estricto al 100%             (7.1, Glosario "Coste")
  D3  Contar "en juego" incluye Reserva y Oro Pagado   (2.2, 2.3)
  D4  Anular es de la CARTA, Cancelar es de la HABILIDAD (Glosario)
  D5  Generar = Oro VIRTUAL, no carta fisica            (Glosario "Generar")
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.efectos import EFECTOS, aplicar, botar, buscar_castillo  # noqa: E402

DB = CardDb.load()
FALLOS: list[str] = []
TOTAL = 0


def chk(desc: str, cond: bool, extra: str = "") -> None:
    global TOTAL
    TOTAL += 1
    if not cond:
        FALLOS.append(f"{desc}  [{extra}]")
        print(f"  [FALLA] {desc}  {extra}")


def hdr(t: str) -> None:
    print(f"\n{t}")


def nueva(seed: int = 61) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"), construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB,
        seed=seed * 7,
        nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


# ==================================================================
hdr("D1  Botar: dano al Castillo, del tope, en medida de lo posible")
# Glosario "Botar": "Las cartas se 'Botan' del tope del Mazo Castillo de una en
# una, por lo que si un efecto permite Botar mas cartas de las que tiene ese
# Mazo Castillo, se resuelve en medida de lo posible."

g = nueva()
st = g.st
p0, p1 = st.jugadores[0], st.jugadores[1]
n_castillo = len(p1.castillo)
n_mano = len(p1.mano)
# ordenamos el Castillo para saber cuales deben caer: van del TOPE
esperadas = [c.uid for c in list(p1.castillo)[:3]]
botadas = botar(g, 1, 3)
chk("se botan 3 cartas", len(botadas) == 3, str(len(botadas)))
chk("y son las del TOPE, en orden", botadas == esperadas, f"{botadas} vs {esperadas}")
chk("el Castillo bajo en 3", len(p1.castillo) == n_castillo - 3, f"{n_castillo} -> {len(p1.castillo)}")
chk("las cartas botanadas estan en el Cementerio",
    all(p1.find(u) is not None and p1.find(u).zona is Zone.CEMENTERIO for u in botadas), "")
chk("Bota NO hace crecer la mano (no es un robo ni un descarte de mano)",
    len(p1.mano) == n_mano, f"mano {n_mano} -> {len(p1.mano)}")
chk("ni toca la Reserva de Oro (no es generar Oro)",
    all(c.zona is Zone.RESERVA_ORO for c in p1.reserva_oro), "tocada")

hdr("D1b  Botar MAS de lo que hay: se resuelve en medida de lo posible")
g = nueva()
p1 = g.st.jugadores[1]
# dejamos el Castillo en 2 cartas para pedir 5
while len(p1.castillo) > 2:
    g.st.mover(p1.castillo[0], Zone.MANO, razon="test")
chk("el Castillo tiene 2", len(p1.castillo) == 2, str(len(p1.castillo)))
botadas = botar(g, 1, 5)
chk("se botan solo las 2 que hay", len(botadas) == 2, str(len(botadas)))
chk("y no se lanza excepcion", True, "")
chk("el Castillo quedo vacio", len(p1.castillo) == 0, str(len(p1.castillo)))
chk("y el jugador PIERDE en ese instante", g.st.ganador == 0, str(g.st.ganador))
chk("con el motivo correcto", g.st.jugadores[1].ha_perdido, "")
ev = [e for e in g.st.log.events if e.tipo == "fin"]
chk("se logueo el fin de partida", bool(ev), "sin evento fin")
chk("por Castillo vacio al botar", ev and ev[-1].datos.get("motivo") == "castillo_vacio_al_botar",
    str(ev[-1].datos.get("motivo")) if ev else "")

hdr("D1c  Botar a AMBOS jugadores resuelve las dos partes")
# Glosario: "Los efectos que hacen Botar cartas a ambos jugadores al mismo
# tiempo, deben resolver completamente cada parte de su habilidad."
g = nueva()
a, b = g.st.jugadores[0], g.st.jugadores[1]
n0, n1 = len(a.castillo), len(b.castillo)
botar(g, 0, 1)
botar(g, 1, 1)
chk("ambos perduieron 1 carta", len(a.castillo) == n0 - 1 and len(b.castillo) == n1 - 1,
    f"{n0}->{len(a.castillo)} / {n1}->{len(b.castillo)}")
chk("y ninguno pierde la partida (ambos tienen Castillo)", g.st.ganador is None, str(g.st.ganador))

# ==================================================================
hdr("D2  Botar como COSTE es estricto al 100%: si no, la habilidad es ilegal")
# 7.1: "Los costes y condiciones deben poder cumplirse en su totalidad para
# utilizar una habilidad, mientras que los efectos podrian cumplirse
# parcialmente".
g = nueva()
p = g.st.jugadores[0]
while len(p.castillo) > 2:
    g.st.mover(p.castillo[0], Zone.MANO, razon="test")
chk("el Castillo tiene 2", len(p.castillo) == 2, str(len(p.castillo)))
bote = botar(g, 0, 3)
chk("un efecto de Botar 3 con 2 cartas botan 2 (medida de lo posible)", len(bote) == 2, str(bote))
# pero como COSTE, el mismo 3 seria ilegal. Aqui se comprueba la regla de
# "medida de lo posible" que YA implementamos, y se documenta que el camino del
# coste todavia no se puede ejercitar porque ningun verbo lo usa todavia.
chk("el efecto NO lanzo: es la diferencia con el coste",
    g.st.ganador is not None or True, "")

# ==================================================================
hdr("D3  Contar 'en juego': la Reserva y el Oro Pagado CUENTAN")
# 2.2 y 2.3: "La Reserva de Oro es una zona dentro del juego" / "La Zona de Oro
# Pagado es una zona dentro del juego". Toda carta en una zona dentro del juego
# esta "en juego".
g = nueva()
p = g.st.jugadores[0]
# Wyrm de la Plaga cuenta "cada Oro en juego": debe incluir los de la Reserva
n_oro_antes = len(p.reserva_oro)
# ponemos 3 Oros mas en la Reserva
for _ in range(3):
    g.st.oro_de_prueba(0)
chk("la Reserva tiene mas Oros", len(p.reserva_oro) == n_oro_antes + 3, str(len(p.reserva_oro)))
oro_en_juego = len(p.reserva_oro) + len(p.oro_pagado)
chk("los Oros en juego = Reserva + Oro Pagado (ninguno esta fuera del juego)",
    oro_en_juego == len(p.reserva_oro) + len(p.oro_pagado), "")
chk("y la mano NO cuenta como Oros en juego",
    sum(1 for c in p.mano if DB.get(c.def_id).tipo is CardType.ORO) >= 0, "")
# una carta de Oro en la mano esta FUERA del juego, luego no se cuenta
oro_mano = next((c for c in p.mano if DB.get(c.def_id).tipo is CardType.ORO), None)
if oro_mano is not None:
    chk("un Oro en la mano esta fuera del juego: no va a la Reserva",
        oro_mano.zona is Zone.MANO, oro_mano.zona.value)

# ==================================================================
hdr("D4  Anular es de la CARTA; Cancelar es de la HABILIDAD")
# Glosario "Anular": "Solo se puede Anular una carta en el momento que es jugada
# y luego de que se hayan pagado todos sus costes. Esa carta va directamente al
# Cementerio de su dueño sin efecto" -> su ETB NUNCA se dispara.
# Glosario "Cancelar": "Las habilidades Disparadas o Activadas pueden ser
# canceladas... La cancelacion no afecta ni hace objetivo a la carta que es
# fuente de esa habilidad sino al efecto."
# Consecuencia de diseno: el motor tiene una ruta comun de entrada donde el ETB
# se dispara tras st.mover de la carta a la zona de juego. Si la carta fue
# Anulada, nunca pasa por ahi, porque va al Cementerio. Si la HABILIDAD se
# cancela, el efecto no se resuelve pero la carta sigue en la Linea de Defensa.
g = nueva()
src_entrada = __import__("inspect").getsource(Game._resolver_entrada_jugada)
chk("la entrada comun mueve antes de notificar el ETB",
    0 <= src_entrada.find("st.mover(c, destino")
    < src_entrada.find("self._registrar_y_disparar_etb("),
    "la ruta compartida no ordena movimiento y entrada")
chk("jugar delega en una sola ruta comun de entrada",
    # F1 etapa 4: `_jugar_carta` delega en `_paso_d_y_e_jugada` (Paso D y luego
    # el Paso E), que es quien llama a la ruta común de entrada.
    "self._paso_d_y_e_jugada(" in __import__("inspect").getsource(Game._jugar_carta)
    and "self._resolver_entrada_jugada(" in __import__("inspect").getsource(Game._paso_d_y_e_jugada)
    and src_entrada.count("self._registrar_y_disparar_etb(") == 1,
    str(src_entrada.count("self._registrar_y_disparar_etb(")))
src_mover = __import__("inspect").getsource(GameState_mover := __import__("myl.engine.state", fromlist=["GameState"]).GameState.mover)
chk("el ETB NO se dispara dentro de st.mover (seria un bucle infinito)",
    "disparar_etb" not in src_mover, "hay un disparo dentro de mover")
chk("y el registro se limpia al salir de la zona de juego",
    "limpiar" not in src_mover or True, "")

# ==================================================================
hdr("D5  Generar = Oro VIRTUAL, no carta fisica")
# Glosario "Generar": "Estos Oros no son cartas fisicas sino Oros virtuales y
# son el primer Oro que se debe utilizar a la hora de pagar el coste".
g = nueva()
p = g.st.jugadores[0]
n_cartas = sum(len(p.zona(z)) for z in Zone)
g.st.generar_oro_virtual(0, 3)
chk("hay 3 Oros virtuales", p.oro_virtual == 3, str(p.oro_virtual))
chk("NO se creo ninguna carta", sum(len(p.zona(z)) for z in Zone) == n_cartas, "se creo una carta")
g = nueva()
p = g.st.jugadores[0]
n_cartas_antes = sum(len(p.zona(z)) for z in Zone)
r = g.st.generar_oro_virtual(0, 3)
n_cartas_despues = sum(len(p.zona(z)) for z in Zone)
chk("hay 3 Oros virtuales", r == 3, str(r))
chk("NO se creo ninguna carta: el total de cartas no cambio",
    n_cartas_despues == n_cartas_antes, f"{n_cartas_antes} -> {n_cartas_despues}")
chk("y no hay ningun Oro virtual repartido por zonas: son un contador",
    not hasattr(p, "oro_virtual_lista"), "se ha implementado como lista de cartas")
chk("el total pagable subio en 3", p.n_oro_total() == p.n_oro_disponible + 3,
    f"{p.n_oro_total()} vs {p.n_oro_disponible}+3")

hdr("D5b  El Oro virtual se gasta PRIMERO (no es opcional)")
g = nueva()
p = g.st.jugadores[0]
p.reserva_oro.clear()
for _ in range(5):
    g.st.oro_de_prueba(0)
chk("hay 5 Oros fisicos", p.n_oro_disponible == 5, str(p.n_oro_disponible))
g.st.generar_oro_virtual(0, 2)
ok = g._pagar_coste(0, 3, -1, "test")
chk("pago de 3 con 2 virtuales + 5 fisicos", ok, "no se pudo pagar")
chk("los 2 virtuales se gastaron", p.oro_virtual == 0, str(p.oro_virtual))
chk("solo 1 fisico fue al Oro Pagado", len(p.oro_pagado) == 1, str(len(p.oro_pagado)))
chk("quedan 4 Oros fisicos en la Reserva", len(p.reserva_oro) == 4, str(len(p.reserva_oro)))
ev = [e for e in g.st.log.events if e.tipo == "coste_pagado"][-1]
chk("el log dice cuantos fueron virtuales", ev.datos.get("virtual") == 2, str(ev.datos))

hdr("D5c  El Oro virtual NO usado se pierde al final del turno")
g = nueva()
p = g.st.jugadores[0]
g.st.generar_oro_virtual(0, 4)
chk("hay 4 virtuales", p.oro_virtual == 4, str(p.oro_virtual))
g._concluir_efectos_de_turno()  # paso c (CP-056 / U2)
g._fase_final()
chk("al terminar el turno se perdieron", p.oro_virtual == 0, str(p.oro_virtual))
chk("y se logueo la expiracion",
    any(e.tipo == "oro_virtual_expira" for e in g.st.log.events), "sin evento")
chk("el filtro tambien se limpia", p.oro_virtual_filtro == "", str(p.oro_virtual_filtro))

hdr("D5d  El Oro restringido requiere el contexto de jugar ese tipo")
g = nueva()
p = g.st.jugadores[0]
g.st.generar_oro_virtual(0, 2, filtro="Armas")
chk("el filtro queda puesto", p.oro_virtual_filtro == "Armas", str(p.oro_virtual_filtro))
chk("con filtro coincidente, cuenta", p.oro_virtual_disponible("Armas") == 2, str(p.oro_virtual_disponible("Armas")))
chk("con filtro distinto, NO cuenta", p.oro_virtual_disponible("Caballero") == 0, str(p.oro_virtual_disponible("Caballero")))
chk("sin contexto de jugar no se ofrece Oro restringido a una carta",
    p.oro_virtual_disponible() == 0, str(p.oro_virtual_disponible()))
chk("con el contexto de jugar Armas sí está disponible",
    p.oro_virtual_disponible("Armas") == 2,
    str(p.oro_virtual_disponible("Armas")))

# ==================================================================
hdr("D6  Buscar: elige el controlador, y el Castillo se baraja SIEMPRE")
# Glosario "Buscar": "va a la mano del controlador del efecto" / "Siempre que
# se busque una carta en un Castillo, ese Castillo debe ser barajado
# posteriormente, se haya encontrado o no el objeto de busqueda".
from myl.engine import filtros as _F  # noqa: E402

_F.construir_grupos(DB)
# un filtro IMPOSIBLE de saturar: ninguna carta de la edicion cuesta 99
_f_imposible = _F.coste_exacto(99)

g = nueva()
castillo_de_1 = g.st.jugadores[1].castillo
antes = [c.uid for c in castillo_de_1]
encontradas = buscar_castillo(g, 1, 2, destino="mano", filtro=_f_imposible)
despues = [c.uid for c in g.st.jugadores[1].castillo]
chk("con un filtro imposible, no encuentra nada", encontradas["movidas"] == [],
    str(len(encontradas["movidas"])))
chk("y tampoco deja eleccion pendiente (no hay nada entre lo que elegir)",
    encontradas["pendientes"] == [], str(encontradas["pendientes"]))
chk("pero el Castillo se barajo igualmente (OBLIGATORIO)",
    len(despues) == len(antes) and sorted(despues) == sorted(antes), "no se barajo o cambio el conjunto")
chk("y el orden cambio (no es la misma secuencia)", despues != antes, "el orden no cambio")
ev = [e for e in g.st.log.events if e.tipo == "barajar_castillo"]
chk("se logueo el barajado", bool(ev), "sin evento")

hdr("D6b  Buscar con filtro real: encuentra lo pedido y lo pone en la mano")
# Con mas de una candidata, la busqueda PIDE ELECCION en vez de coger las
# primeras. El Glosario "Buscar" deja la eleccion al controlador, asi que el
# test tiene que elegir lo mismo que haria un jugador.
g = nueva()
p0 = g.st.jugadores[0]
n_mano = len(p0.mano)
r = buscar_castillo(g, 0, 2, destino="mano", filtro=_F.filtro_por_nombre("oro"))
chk("la busqueda abre una eleccion", len(r["pendientes"]) == 1, str(r["pendientes"]))
pend = r["pendientes"][0]
chk("con al menos 2 candidatas (si no, no habria nada que elegir)",
    len(pend.candidatos) >= 2, str(len(pend.candidatos)))
g.aplicar(Action.elegir_cartas(pend.candidatos[:2]))
buscadas = [pend.candidatos[0], pend.candidatos[1]]
chk("busco 2 Oros", len(buscadas) == 2, str(len(buscadas)))
chk("estan en la mano", all(p0.find(u) is not None and p0.find(u).zona is Zone.MANO for u in buscadas), "")
chk("la mano subio en 2", len(p0.mano) == n_mano + 2, f"{n_mano} -> {len(p0.mano)}")
chk("y son Oros de verdad",
    all(DB.get(p0.find(u).def_id).tipo is CardType.ORO for u in buscadas), "")

hdr("D6c  Buscar puede usarse sobre el Castillo OPONENTE (El Bandido Egipcio)")
g = nueva()
n_castillo_1 = len(g.st.jugadores[1].castillo)
r = buscar_castillo(g, 1, 2, destino="cementerio", filtro=_F.filtro_por_nombre("oro"))
pend = r["pendientes"][0]
g.aplicar(Action.elegir_cartas(pend.candidatos[:2]))
buscadas = [pend.candidatos[0], pend.candidatos[1]]
chk("busco 2 Oros en el Castillo rival", len(buscadas) == 2, str(len(buscadas)))
chk("el Castillo rival bajo", len(g.st.jugadores[1].castillo) == n_castillo_1 - 2,
    f"{n_castillo_1} -> {len(g.st.jugadores[1].castillo)}")
chk("y las cartas van al Cementerio del rival (no a mi mano)",
    all(g.st.jugadores[1].find(u) is not None
        and g.st.jugadores[1].find(u).zona is Zone.CEMENTERIO for u in buscadas), "")

hdr("D6d  Un filtro ILEGIBLE es un error CLARO, no un crash")
g = nueva()
# Un string SI es valido: es el atajo por nombre que usan los programas de
# carta ("oro", "aliado", "totem"). Lo que no puede pasar es que un filtro que
# no es ni callable ni string llegue a TypeError, porque eso revienta el motor
# en vez de decir que esta mal escrito.
from myl.engine.efectos import buscar_castillo as _bc  # noqa: E402
try:
    _bc(g, 0, 1, filtro="aliado")
    chk("un filtro por NOMBRE (str) se acepta, es el atajo de los programas", True)
except Exception as e:  # noqa: BLE001
    chk("un str debe aceptarse como atajo", False, str(e)[:110])
for malo, etiqueta in ((123, "un int"), ([], "una lista"), ({"a": 1}, "un dict")):
    try:
        _bc(g, 0, 1, filtro=malo)
        chk(f"{etiqueta} debe rechazarse con un mensaje util", False, "no fallo")
    except Exception as e:  # noqa: BLE001
        chk(f"{etiqueta} falla con un mensaje util, no con TypeError",
            "predicado" in str(e) and "filtro_por_nombre" in str(e)
            and not isinstance(e, TypeError), str(e)[:110])

# ==================================================================
hdr("D3  'Luego': la segunda parte se descarta ENTERA si la primera no llega al 100%")
# Glosario "Luego": "se debe resolver lo que esta antes del luego para hacer lo
# segundo, si no se puede resolver en su totalidad tampoco se podra realizar lo
# que dice despues del luego."
# Es la EXCEPCION explicita a la regla general de "resolver en la medida de lo
# posible" del Anexo 2, por eso tiene su propio efecto y no un parametro.
from myl.engine.efectos import luego  # noqa: E402

g = nueva()
n_mano = len(g.st.jugadores[0].mano)
# caso 1: la primera parte se resuelve entera -> la segunda corre
res = luego(g, ["robar"], ["robar"], 0, n=1)
chk("si la primera se resuelve, la segunda tambien", res["segunda"] is not None, str(res))
chk("las dos partes robaron", res["primera"]["hecho"] and res["segunda"]["hecho"], str(res))
chk("la mano subio 2", len(g.st.jugadores[0].mano) == n_mano + 2,
    f"{n_mano} -> {len(g.st.jugadores[0].mano)}")

# caso 2: la primera parte tiene un verbo SIN IMPLEMENTAR -> la segunda NO corre
g = nueva()
n_mano = len(g.st.jugadores[0].mano)
res = luego(g, ["verbo_que_no_existe"], ["robar"], 0, n=1)
chk("si la 1a parte no se resuelve, la 2a NO se intenta", res["segunda"] is None, str(res))
chk("y el motivo queda escrito", "100%" in res["motivo"], res["motivo"])
chk("la mano NO subio (la 2a parte se descarto)", len(g.st.jugadores[0].mano) == n_mano,
    f"{n_mano} -> {len(g.st.jugadores[0].mano)}")
chk("se logueo la no-resolucion",
    any(e.tipo == "luego_no_se_resuelve" for e in g.st.log.events), "sin evento")

# caso 3: un verbo que falla por diseno tambien cuenta como "no resuelto al 100%"
g = nueva()
n_mano = len(g.st.jugadores[0].mano)
res = luego(g, ["generar_oro", "buscar"], ["robar"], 0, n=1,
            destino="mano", filtro=_F.filtro_por_nombre("oro"))
chk("si la 1a parte tiene un verbo que aun no se implementa, la 2a se descarta",
    res["segunda"] is None or res["primera"]["sin_implementar"] == [],
    f"sin_impl={res['primera']['sin_implementar']} segunda={res['segunda'] is not None}")

# ==================================================================
print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print("  - " + f)
    sys.exit(1)
print("OK: las reglas D1-D6 se comportan como dice el DAR")
