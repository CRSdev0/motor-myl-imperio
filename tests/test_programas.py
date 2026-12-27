"""Los primeros 6 programas de carta, probados END-TO-END contra la DB real.

Este archivo es el que cierra el circuito: en los anteriores se probaba la
MAQUINARIA (que el filtro distingue "mismo nombre" de "distinto nombre", que
"por cada" cuenta bien). Aqui se prueba que una CARTA REAL, jugada de verdad,
hace lo que su texto dice.

Y cada test compara el resultado CONTRA EL TEXTO IMPRESO de la carta, leido de
la base de datos. No contra el JSON de programas, que es lo que se quiere
verificar: un test que compara el programa contra si mismo no verifica nada.

Un dato que conviene tener presente: solo 1 de las 6 cartas de este lote tiene
el ETB completo. Las otras 5 tienen mas texto que este motor todavia no
ejecuta, y estan marcadas `completo: false` con el motivo. Un motor que
markara esas 5 como completas estaria mintiendo en las metricas de playtest.
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, GameError, Zone  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.game import EVENTOS_CONOCIDOS  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

DB = CardDb.load()
F.construir_grupos(DB)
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


def nueva(seed: int = 91) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"), construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 13, nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def por_numero(n: str):
    d = next(x for x in DB.all() if x.numero.lstrip("0") == n.lstrip("0"))
    return d

def elegir(g: Game, uids) -> None:
    """Resuelve la eleccion pendiente del jugador, si la hay.

    No falla si no hay ninguna: un efecto que dice "una" y solo encuentra una
    carta valida no genera eleccion, y el test debe poder seguir en los dos
    casos sin distinguirlo.
    """
    if not g.elecciones:
        return
    g.aplicar(Action.elegir_cartas(list(uids)))


def _mismo_etb(texto_json: str, texto_db: str) -> bool:
    """Comprueba que el texto del programa es el de la DB, no una parodia.

    El JSON puede anotaciones en parentesis, asi que se comparan solo las
    palabras SIGNIFICATIVAS: se quitan los parentesis y sus contenidos, y se
    compara el resto normalizado. Un programa con un texto inventado no
    sobrevive a esto.
    """
    import re

    def limpio(t: str) -> str:
        t = re.sub(r"\([^)]*\)", " ", t)          # fuera las anotaciones
        t = " ".join(t.split()).lower()
        return re.sub(r"[^a-z0-9áéíóúñü ]+", " ", t)

    a = limpio(texto_json)
    b = limpio(texto_db)
    # la parte del JSON tiene que ser un prefijo del texto real, o el texto real
    # un prefijo del JSON: en los dos casos uno describe al otro sin contradecirse
    return a in b or b in a


def en_mano(g: Game, jug: int, def_id: int) -> CardInst:
    """Mete una carta REAL en la mano del jugador, de forma controlada."""
    p = g.st.jugadores[jug]
    inst = CardInst(uid=g.st.nuevo_uid(), def_id=def_id, owner=jug, controller=jug,
                    zona=Zone.MANO, texto_flags=DB.get(def_id).texto_flags)
    p.mano.append(inst)
    return inst


def jugar(g: Game, inst: CardInst, objetivo: int | None = None) -> None:
    """Juega la carta, pagando su coste, y devuelve como quedo.

    OJO: el motor juega SIEMPRE desde la mano del jugador ACTIVO
    (``_jugar_carta`` usa ``st.activo``), no desde la del dueno de la carta. Es
    correcto: en MyL solo se juega en el turno propio.

    Y un caso aparte: los Oros NO se juegan, se PONEN en juego en la Reserva
    (DAR glosario). Tetramorfo y Libro de Enoc son Oros, y meterlos por
    ``jugar`` falla con GameError, que es justo lo que el motor debe hacer. Por
    eso esta funcion devuelve como quedo la carta y quien use un Oro tiene que
    pasar por ``poner_oro``.
    """
    st = g.st
    st.turno_de = inst.controller
    st.activo = inst.controller
    p = st.jugadores[inst.controller]
    p.reserva_oro.clear()
    p.oro_virtual = 0
    for _ in range(DB.get(inst.def_id).coste_oro or 0):
        st.oro_de_prueba(inst.controller)
    st.tp = TP.VIGILIA_LIBRE
    g.aplicar(Action.jugar(inst.uid, objetivo))
    return inst.zona


def poner_oro(g: Game, inst: CardInst) -> None:
    """Pone un Oro en juego en la Reserva (no es 'jugar' la carta).

    Es lo que hacen Tetramorfo (#212) y Libro de Enoc (#045): un Oro con
    "Cuando entra en juego" entra al PONERLO en la Reserva, y su ETB dispara
    en ese momento. Se usa el metodo del motor, no una simulacion, para que el
    test ejercite el camino real.
    """
    st = g.st
    st.turno_de = inst.controller
    st.activo = inst.controller
    p = st.jugadores[inst.controller]
    p.oro_puesto_este_turno = False
    p.ha_hecho_accion_en_vigilia = False
    st.tp = TP.PONER_ORO
    g._poner_oro(inst.controller, inst.uid)


# ==================================================================
hdr("P0  Los programas cargan y el JSON es coherente con la DB")
from myl.engine.catalogo import cargar_catalogo
PROGRAMAS = cargar_catalogo()
chk("hay programas escritos", len(PROGRAMAS["cartas"]) > 0, str(len(PROGRAMAS["cartas"])))
g = nueva()
chk("el motor los cargo todos", len(g.habilidades) == len(PROGRAMAS["cartas"]),
    f"{len(g.habilidades)} vs {len(PROGRAMAS['cartas'])}")
for clave, entrada in PROGRAMAS["cartas"].items():
    d = por_numero(clave)
    chk(f"#{d.numero} el nombre del programa coincide con la DB",
        entrada["nombre"] == d.nombre, f"{entrada['nombre']} vs {d.nombre}")
    chk(f"#{d.numero} el texto del programa COINCIDE con el de la DB",
        # Se comparan las palabras que el programa implementa, no el texto
        # entero: el JSON anota truncamientos explicitos ("los otros 2 efectos
        # NO son ETB") y comparar el string entero fallaria por el comentario.
        _mismo_etb(entrada["texto"], d.habilidad or ""),
        f"JSON={entrada['texto'][:60]!r} DB={(d.habilidad or '')[:60]!r}")
    chk(f"#{d.numero} si no es completo, dice POR QUE", entrada.get("completo") or entrada.get("pendiente"),
        "ni completo ni pendiente")
    # Cada paso con "evento" es un disparador, y su evento tiene que ser uno que
    # el motor sepa despachar. Esta asercion sustituye a la anterior, que exigia
    # un "etb" en todas las cartas, y el cambio es real: ahora hay cartas cuyo
    # unico disparador es de otro evento (#116 reacciona a una jugada gratis) o
    # que NO tienen ninguno porque su efecto entero son restricciones (#174).
    #
    # Exigir un etb a una carta que no lo tiene no hacia la carta mas correcta:
    # obligaba a mentir en el JSON. Lo que si importa es que ningun disparador
    # sea de un evento que el motor desconozca, porque ese si se pierde en
    # silencio con un aviso en el log.
    for p in entrada.get("programa") or ():
        if "evento" not in p:
            continue
        chk(f"#{d.numero} el disparador '{p.get('clave')}' usa un evento conocido",
            p.get("evento") in EVENTOS_CONOCIDOS,
            f"evento={p.get('evento')!r} conocidos={list(EVENTOS_CONOCIDOS)}")
    chk(f"#{d.numero} tiene al menos un disparador O es solo de restricciones",
        any("evento" in p for p in entrada.get("programa") or ()) or
        bool(entrada.get("restricciones")) or bool(entrada.get("activadas")) or
        bool(entrada.get("modificadores_coste")) or bool(entrada.get("coste_propio")) or
        bool(entrada.get("continuas")) or bool(entrada.get("resolucion_talisman")) or
        # Talisman parcial (F4): solo destino_final / inmunidades de carta.
        bool(entrada.get("destino_final")) or bool(entrada.get("inmunidades")) or
        entrada.get("sin_habilidades") is True,
        "ni disparadores, ni restricciones, ni activadas: el programa está vacío")

# ==================================================================
hdr("P1  Tetramorfo #212: 'Cuando entra en juego, Roba una carta'")
d = por_numero("212")
chk("el texto real lo dice", "Cuando entra en juego, Roba una carta" in " ".join((d.habilidad or "").split()),
    " ".join((d.habilidad or "").split())[:80])
g = nueva()
inst = en_mano(g, 0, d.id)
p = g.st.jugadores[0]
n_mano = len(p.mano)
n_cast = len(p.castillo)
poner_oro(g, inst)
chk("el Oro quedo en la Reserva (se PONE en juego, no se juega)",
    inst.zona is Zone.RESERVA_ORO, inst.zona.value)
chk("la mano subio en 1 (robo 1)", len(p.mano) == n_mano, f"{n_mano} -> {len(p.mano)}")
chk("el Castillo bajo en 1", len(p.castillo) == n_cast - 1, f"{n_cast} -> {len(p.castillo)}")
ev = [e for e in g.st.log.events if e.tipo == "etb_dispara"]
chk("se logueo el disparo ETB", bool(ev), "sin evento")
chk("y que la habilidad es COMPLETA", ev and ev[-1].datos.get("completa") is True,
    str(ev[-1].datos) if ev else "")

# ==================================================================
hdr("P2  Libro de Enoc #045: ETB 'Roba una carta' (los otros 2 efectos NO son ETB)")
d = por_numero("045")
texto = " ".join((d.habilidad or "").split())
chk("el texto tiene 3 frases", texto.count(".") >= 3, texto[:100])
chk("solo la primera es 'Cuando entra en juego'", texto.startswith("Cuando entra en juego, Roba una carta"),
    texto[:60])
chk("las otras dos son condicionales de ZONA, no ETB",
    "Si está en tu Reserva" in texto and "Si está en tu Oro Pagado" in texto, texto[:120])
g = nueva()
inst = en_mano(g, 0, d.id)
p = g.st.jugadores[0]
n_mano = len(p.mano)
poner_oro(g, inst)
chk("robo 1 (solo el ETB)", len(p.mano) == n_mano, f"{n_mano} -> {len(p.mano)}")
chk("el Oro quedo en la Reserva, no en el Oro Pagado: no costo nada",
    inst.zona is Zone.RESERVA_ORO, inst.zona.value)
chk("no hizo NADA de lo de la Reserva ni lo del Oro Pagado (son condicionales)",
    len(p.oro_pagado) == 0, f"oro_pagado={len(p.oro_pagado)}")
ev = [e for e in g.st.log.events if e.tipo == "etb_dispara"]
chk("y el log dice que el ETB esta COMPLETO", ev and ev[-1].datos.get("completa") is True,
    str(ev[-1].datos) if ev else "")
chk("y que la CARTA tambien: sus tres clausulas estan conectadas",
    ev and ev[-1].datos.get("completa_carta") is True, str(ev[-1].datos) if ev else "")

# ==================================================================
hdr("P3  Trono del Dragon #026: 'Baraja dos cartas de tu mano y Roba tres'")
d = por_numero("026")
texto = " ".join((d.habilidad or "").split())
chk("el ETB es exactamente eso", texto.startswith("Cuando entra en juego, Baraja dos cartas de tu mano y Roba tres cartas"),
    texto[:80])
g = nueva()
inst = en_mano(g, 0, d.id)
p = g.st.jugadores[0]
n_mano = len(p.mano)
n_cast = len(p.castillo)
# necesita al menos 2 cartas en la mano para barajar
while len(p.mano) < 3:
    p.mano.append(CardInst(uid=g.st.nuevo_uid(), def_id=d.id, owner=0, controller=0, zona=Zone.MANO))
# Trono del Dragon es un ORO: no se juega, se pone en juego. Por eso va por
# poner_oro y no por jugar.
chk("es un Oro (por eso no se 'juega')", DB.get(inst.def_id).tipo is CardType.ORO, "no es Oro")
poner_oro(g, inst)
# El Oro sale de la mano al ponerse en juego. "Baraja dos cartas de tu mano"
# ABRE ELECCION: el jugador elige cuales dos, porque los objetivos se selecionan
# al declararla (Paso A) y "al azar" es la unica variante ciega, que aqui no
# aparece. Asi que hasta que no elija, no se mueve ninguna carta.
chk("'Baraja dos cartas de tu mano' abre eleccion (no tira los dados)",
    bool(g.elecciones), "no abrio eleccion")
pend = g.elecciones[-1] if g.elecciones else None
chk("los candidatos son las cartas de la mano en el momento de declararla",
    pend is not None and len(pend.candidatos) == len(p.mano),
    f"{len(pend.candidatos) if pend else 0} candidatos vs {len(p.mano)} en mano")
chk("y son cartas que estan de verdad en la mano",
    pend is not None and bool(pend.candidatos) and
    all(any(c.uid == u for c in p.mano) for u in pend.candidatos),
    "algun candidato no esta en la mano")
# Y aqui esta lo importante, que antes estaba roto: mientras la eleccion esta
# abierta, la SEGUNDA PARTE del programa NO se ha ejecutado. "Baraja dos cartas
# de tu mano Y Roba tres" es una sola instruccion con dos pasos, y el paso de
# Robar no puede correr antes de que se haya elegido que cartas se barajan.
# Antes si corria: abrir la eleccion no pausaba el programa, "Roba tres" se
# ejecutaba igual, y en una partida eso robo la ultima carta del Castillo y
# decidio la partida con la eleccion todavia pendiente.
chk("'Roba tres' NO se ha ejecutado todavia: el programa esta EN PAUSA",
    len(p.mano) == n_mano - 1, f"{n_mano} -> {len(p.mano)} (esperado {n_mano - 1})")
elegidas = [c.uid for c in p.mano[:2]]
g.aplicar(Action.elegir_cartas(elegidas))
chk("la eleccion se resuelve y quedan 0 pendientes", not g.elecciones,
    str(g.elecciones))
# Y al resolver, el resto del programa se reanuda: ahora si, Roba tres.
# mano_final = mano_inicial - 1 (el Oro sale) - 2 (barajadas) + 3 (robadas)
chk("al resolver, el programa se REANUDA: mano = inicial -1 (el Oro) "
    "-2 (barajadas) +3 (robadas)",
    len(p.mano) == n_mano - 1 - 2 + 3,
    f"{n_mano} -> {len(p.mano)} (esperado {n_mano})")
chk("el Castillo bajo 3 (las 2 barajadas went al Castillo, no a la mano)",
    len(p.castillo) == n_cast - 3 + 2,
    f"{n_cast} -> {len(p.castillo)} (esperado {n_cast - 1})")


# ==================================================================
hdr("P4  Dagon #073: 'busca una carta DE NOMBRE Azi en tu Castillo'")
# REESCRITO tras el dictamen 03 (D21.1). Este bloque afirmaba que Dagon "se
# considera Azi", leido de la clausula "Se considera Azi en todas las Zonas".
# ESA CLAUSULA NO EXISTE EN NINGUNA DE LAS 302 CARTAS: era una invencion de la
# API de la que se copio la base, y verificada contra la imagen de las cuatro
# cartas que la tenian (Dagon, Canaan, Cush, Azazel).
d = por_numero("073")
texto = " ".join((d.habilidad or "").split())
chk("el ETB es una busqueda POR NOMBRE de Azi",
    "busca una carta de nombre Azi en tu Castillo" in texto, texto[:95])
chk("y NO dice 'Se considera Azi' (esa clausula no existe)",
    "Se considera" not in texto, texto[:95])
chk("su raza IMPRESA es dragon, y lo es de verdad", d.raza_slug == "dragon", d.raza_slug)
chk("Dagon NO es una carta Azi: busca una, no es una",
    not __import__("myl.engine.filtros", fromlist=["x"]).de_nombre("Azi")(
        d, __import__("myl.engine.filtros", fromlist=["x"]).Contexto(nombre_referencia="")), "")
g = nueva()
inst = en_mano(g, 0, d.id)
p = g.st.jugadores[0]
n_mano = len(p.mano)
# Tres Azi de VERDAD (#151, #152, #175), los tres del arquetipo segun el
# dictamen 03. Antes se metia uno solo y la busqueda se lo llevaba; ahora hay
# que ELEGIR, y para comprobar que la eleccion es real hace falta que haya mas
# de una candidata: con una sola no habria nada que decidir.
p.castillo.clear()
azicar = []
for num in ("151", "152", "175"):
    dd = por_numero(num)
    c = CardInst(uid=g.st.nuevo_uid(), def_id=dd.id, owner=0, controller=0,
                 zona=Zone.CASTILLO, texto_flags=dd.texto_flags)
    p.castillo.append(c)
    azicar.append(c)
jugar(g, inst)

chk("el ETB deja una ELECCION pendiente", len(g.elecciones) == 1, str(g.elecciones))
pend = g.elecciones[0]
chk("con las 3 candidatas", pend is not None and len(pend.candidatos) == 3,
    str(pend.candidatos) if pend else "sin eleccion")
chk("y se pide hasta 1, con fallo voluntario privado", pend is not None and (pend.minimo, pend.maximo) == (0, 1),
    f"{pend.minimo}..{pend.maximo}" if pend else "")
chk("mientras haya eleccion, NADAS mas se han movido",
    all(c.zona is Zone.CASTILLO for c in azicar),
    str([c.zona.value for c in azicar]))
# Las acciones legales son SOLO las de elegir. Si ademas salieran las de jugar
# un Aliado, el jugador podria seguir haciendo cosas en medio del efecto.
legales = g.acciones_legales()
chk("las acciones legales son SOLO elegir",
    all(str(a).startswith("elegir_cartas") for a in legales),
    str([str(a) for a in legales]))
chk("y no aparece ninguna de jugar carta",
    not any("jugar_carta" in str(a) for a in legales), str([str(a) for a in legales]))
# Un jugador que no sea el dueno de la eleccion no tiene nada que hacer.
chk("el rival no tiene acciones legales durante la eleccion",
    g.acciones_legales(1) == [], str(g.acciones_legales(1)))

# El jugador elige la TERCERA. Si el motor cogiera "la primera" el test falla.
elegida = azicar[2]
g.aplicar(Action.elegir_cartas([elegida.uid]))
chk("la ELEGIDA por el jugador fue a la mano",
    elegida.zona is Zone.MANO, elegida.zona.value)
chk("las otras dos se quedaron en el Castillo",
    all(c.zona is Zone.CASTILLO for c in azicar[:2]),
    str([c.zona.value for c in azicar[:2]]))
chk("no se movio ninguna de las que no se eligieron", len(p.mano) == n_mano,
    f"{n_mano} -> {len(p.mano)}")
chk("la eleccion queda resuelta", not g.elecciones, str(g.elecciones))
chk("Dagon se quedo en la Linea de Defensa (no en la mano)",
    inst.zona is Zone.LINEA_DEFENSA, inst.zona.value)
ev = [e for e in g.st.log.events if e.tipo == "etb_efecto"]
chk("sin errores en el disparo", ev and not ev[-1].datos.get("errores"), str(ev[-1].datos) if ev else "")
# Elegir una carta que NO era candidata tiene que ser un error claro.
g2 = nueva()
p2 = g2.st.jugadores[0]
p2.castillo.clear()
for num in ("151", "152"):
    dd = por_numero(num)
    p2.castillo.append(CardInst(uid=g2.st.nuevo_uid(), def_id=dd.id, owner=0, controller=0,
                                zona=Zone.CASTILLO, texto_flags=dd.texto_flags))
i2 = en_mano(g2, 0, d.id)
jugar(g2, i2)
try:
    g2.aplicar(Action.elegir_cartas([999999]))
    chk("elegir una carta que no es candidata debe fallar", False, "no fallo")
except GameError as e:
    chk("elegir una carta ausente da un error util",
        "no son candidatas" in str(e), str(e)[:90])
# Y el programa de Dagon ya NO esta incompleto por falta de eleccion.
chk("el ETB de Dagon esta completo de verdad",
    g.habilidades[d.id]["completo"] is True, str(g.habilidades[d.id].get("completo")))
chk("y su nota dice que la eleccion YA EXISTE, no que falta",
    "ya existe" in g.habilidades[d.id]["pendiente"],
    g.habilidades[d.id]["pendiente"][:80])

# ==================================================================
hdr("P5  El Bandido Egipcio #127: busca 2 Oros en el CASTILLO RIVAL a su Cementerio")
d = por_numero("127")
texto = " ".join((d.habilidad or "").split())
chk("busca en el Castillo OPONENTE", "busca dos Oros en el Castillo oponente" in texto, texto[:100])
g = nueva()
inst = en_mano(g, 0, d.id)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
oro_id = next(x.id for x in DB.by_type(CardType.ORO))
n_cem1 = len(p1.cementerio)
n_cem0 = len(p0.cementerio)
# dos Oros en el Castillo del RIVAL
mis_oros = []
for _ in range(2):
    c = CardInst(uid=g.st.nuevo_uid(), def_id=oro_id, owner=1, controller=1,
                 zona=Zone.CASTILLO)
    p1.castillo.append(c)
    mis_oros.append(c.uid)
n_cast1 = len(p1.castillo)
jugar(g, inst)
# Si el Castillo rival tenia mas Oros de los que pide el texto, la eleccion de
# cuales llevarselos es del JUGADOR, y el test la resuelve eligiendo los 2 que
# puso a proposito. Antes este test funcionaba solo porque el mazo de prueba no
# traia ningun Oro; en cuanto.trajo uno, el motor se llevaba el equivocado.
# ECL-025 U3: buscar en el Castillo del rival afecta al jugador oponente
# (CP-083), asi que su Transformacion (#280) de la mano puede responder en el
# Paso D. El test no es sobre esa respuesta: el rival decide no responder.
while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
    g.aplicar(Action.no_responder())
elegir(g, mis_oros)
chk("los 2 Oros del Castillo RIVAL fueron a su Cementerio",
    len(p1.cementerio) == n_cem1 + 2, f"{n_cem1} -> {len(p1.cementerio)}")
chk("el Castillo rival bajo 2", len(p1.castillo) == n_cast1 - 2, f"{n_cast1} -> {len(p1.castillo)}")
chk("y NO fueron a la mano de nadie",
    not any(c.def_id == oro_id and c.zona is Zone.MANO for c in p0.mano), "un Oro aparecio en la mano")
# El texto dice "ponlos en SU Cementerio": el del dueno del Castillo, que aqui
# es el rival. No es el del controlador del efecto (P0), y esa distincion es la
# que hace que la carta tenga sentido. Se comprueba con los dos Cementerios.
chk("los Oros fueron al Cementerio del DUENO del Castillo, no al del controlador",
    p1.cementerio and all(c.owner == 1 for c in p1.cementerio[-2:]), "owner equivocada")
chk("el Cementerio del controlador del efecto quedo intacto",
    len(p0.cementerio) == n_cem0, f"{n_cem0} -> {len(p0.cementerio)}")

# ==================================================================
hdr("P6  Mammon #069: 'Destruye todos los Aliados oponentes de coste 2 o menos'")
d = por_numero("069")
texto = " ".join((d.habilidad or "").split())
chk("el ETB es la destruccion en masa", "Cuando entra en juego, Destruye todos los Aliados oponentes de coste 2 o menos" in texto,
    texto[:90])
g = nueva()
inst = en_mano(g, 0, d.id)
p0, p1 = g.st.jugadores[0], g.st.jugadores[1]
# F3 etapa 8C-1: #041, #280 y #023/#059 son respuestas jugables en el Paso D;
# si la mano rival las trae, abren una ventana que este test no modela. El
# fixture las aparta al fondo del Castillo (la partida no es de respuestas).
for _c in [c for c in p1.mano if isinstance(
        ((g.habilidades.get(c.def_id) or {}).get("resolucion_talisman")),
        dict) and ("respuesta" in g.habilidades[c.def_id][
            "resolucion_talisman"] or "modos_declaracion" in g.habilidades[
            c.def_id]["resolucion_talisman"])]:
    g.st.mover(_c, Zone.CASTILLO, index="fondo", razon="fixture")
# 2 Aliados baratos del rival y 1 caro
barato_ids = [x.id for x in DB.by_type(CardType.ALIADO) if (x.coste_oro or 9) <= 2][:2]
caro_id = next(x.id for x in DB.by_type(CardType.ALIADO) if (x.coste_oro or 0) > 2)
for did in barato_ids:
    c = CardInst(uid=g.st.nuevo_uid(), def_id=did, owner=1, controller=1, zona=Zone.LINEA_DEFENSA)
    p1.linea_defensa.append(c)
    c.turno_entrada_juego = g.st.turno - 1
caro = CardInst(uid=g.st.nuevo_uid(), def_id=caro_id, owner=1, controller=1, zona=Zone.LINEA_DEFENSA)
p1.linea_defensa.append(caro)
caro.turno_entrada_juego = g.st.turno - 1
n_antes = len(p1.linea_defensa)
jugar(g, inst)
# F4 D.RESP: el rival puede tener en juego una respuesta (p. ej. el modo
# "cancelar" de #003 Rafael). Este test no es sobre respuestas.
while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
    g.aplicar(Action.no_responder())
chk("destruyo los 2 Aliados baratos", len(p1.linea_defensa) == n_antes - 2, f"{n_antes} -> {len(p1.linea_defensa)}")
chk("y fue al Cementerio del rival",
    len(p1.cementerio) == 2, str(len(p1.cementerio)))
chk("el Aliado CARO sobrevive (el filtro es 'coste 2 o menos')",
    caro.zona is Zone.LINEA_DEFENSA, caro.zona.value)
chk("los Aliados de P0 no se tocaron", all(c.zona is not Zone.CEMENTERIO for c in p0.linea_defensa), "")

hdr("P6b  Mammon respeta Indestructible (destruir en masa sigue siendo destruir)")
g = nueva()
inst = en_mano(g, 0, d.id)
p1 = g.st.jugadores[1]
ind_id = next(x.id for x in DB.by_type(CardType.ALIADO) if x.texto_flags & 0x4)  # KW_INDESTRUCTIBLE
ind = CardInst(uid=g.st.nuevo_uid(), def_id=ind_id, owner=1, controller=1,
               zona=Zone.LINEA_DEFENSA, texto_flags=DB.get(ind_id).texto_flags)
ind.turno_entrada_juego = g.st.turno - 1
p1.linea_defensa.append(ind)
jugar(g, inst)
chk("el Indestructible NO fue destruido por la destruccion en masa",
    ind.zona is Zone.LINEA_DEFENSA, ind.zona.value)
chk("y sigue en la Linea de Defensa", ind in p1.linea_defensa, "")

# ==================================================================
hdr("P8  Buscar: la ELECCION es del controlador, y el Castillo se baraja siempre")
from myl.engine.efectos import buscar_castillo  # noqa: E402
from myl.engine.filtros import filtro_por_nombre  # noqa: E402

g = nueva()
p0 = g.st.jugadores[0]
oro_id = next(x.id for x in DB.by_type(CardType.ORO))
# 3 Oros en el Castillo de P0, con nombres distintos para poder elegir
oros = [CardInst(uid=g.st.nuevo_uid(), def_id=oro_id, owner=0, controller=0, zona=Zone.CASTILLO)
         for _ in range(3)]
p0.castillo.extend(oros)
# Si el jugador ELIGE el ultimo, se lleva ese. Si el motor agarrara "el
# primero", se llevaria el primero. Distinguirlos es el punto del test.
elegido = oros[2].uid
res = buscar_castillo(g, 0, 1, destino="mano", filtro=filtro_por_nombre("oro"),
                      seleccion=(elegido,))
chk("la busqueda devolvio la carta ELEGIDA", res["movidas"] == [elegido], str(res))
chk("y no creo ninguna eleccion pendiente (la eleccion ya estaba hecha)",
    res["pendientes"] == [], str(res["pendientes"]))
chk("y no la primera de la zona", oros[0].zona is Zone.CASTILLO, oros[0].zona.value)
chk("la elegida fue a la mano del controlador", oros[2].zona is Zone.MANO, oros[2].zona.value)

# Una seleccion ILEGAL (una carta que no esta) debe ser error claro, no una
# busqueda alternativa silenciosa.
try:
    buscar_castillo(g, 0, 1, destino="mano", filtro=filtro_por_nombre("oro"),
                    seleccion=(999999,))
    chk("elegir una carta que no esta debe fallar", False, "no fallo")
except Exception as e:  # noqa: BLE001
    chk("elegir una carta ausente da un error util",
        "no es un candidato" in str(e), str(e)[:100])

# Sin seleccion previa NO se agarra la primera: se crea una eleccion para el
# jugador. Este bloque cambio de significado al implementar las elecciones, y
# el cambio es el punto: antes afirmaba que el motor cogia lo primero y lo
# anotaba en el log; ahora afirma que la decision se devuelve al jugador.
n_ev_antes = len(g.st.log.events)
res2 = buscar_castillo(g, 0, 1, destino="mano", filtro=filtro_por_nombre("oro"))
chk("sin seleccion, se crea UNA eleccion pendiente", len(res2["pendientes"]) == 1,
    str(res2["pendientes"]))
chk("y no se movio nada todavia", res2["movidas"] == [], str(res2["movidas"]))

# N=0 no inicia una búsqueda; fallar una búsqueda privada ya iniciada sí baraja.
g = nueva()
p0 = g.st.jugadores[0]
p0.castillo.extend(CardInst(uid=g.st.nuevo_uid(), def_id=oro_id, owner=0, controller=0,
                            zona=Zone.CASTILLO) for _ in range(4))
n_antes = len(p0.castillo)
buscar_castillo(g, 0, 0, destino="mano", filtro=filtro_por_nombre("oro"))
chk("buscar 0 cartas NO tira el Castillo ni lo baraja de forma destructiva",
    len(p0.castillo) == n_antes, f"{n_antes} -> {len(p0.castillo)}")
shuf = [e for e in g.st.log.events if e.tipo == "barajar_castillo"
        and e.datos.get("razon") == "buscar"]
chk("N=0 no interviene ni baraja el Castillo", not shuf, str(shuf))

# ==================================================================
hdr("P9  Honestidad: 'ETB completo' y 'carta completa' son cosas distintas")
# Estas 6 cartas tienen TODAS su ETB bien implementado, y eso es un merito
# real. Pero ninguna tiene la carta entera: a todas les falta una activada o
# una continua. El punto de este bloque es que el JSON no pueda decir "completo"
# de la carta cuando solo lo esta el ETB: una metrica de playtest que confunda
# las dos diria que el pool esta mas avanzado de lo que esta, y se tomarian
# decisiones de balance sobre datos falsos.
CARTAS_COMPLETAS = {"0232", "0194", "0242", "0100", "0099", "0073", "0150", "0227", "0225", "0281", "0072", "0257", "0226", "0251",
                    # #239 Don de Belial completa (2026-11-07): conversion C
                    # de la fuente pagada y condicional ?si lo haces?.
                    "0239",
                    # Revision de Vigilantes (2026-12-27); sus clausulas se
                    # prueban en test_vigilantes_revision.py.
                    "0021", "0040", "0062", "0075", "0255",
                    # Revision de Titanes (2026-12-27): ya no quedan parciales.
                    "0254", "0286", "0292",
                    # F4 lote I: #053 Noe, #091 Lilith, #111 Monte Meguido y
                    # #160 Martires completas (una prueba por clausula en
                    # tests/test_noe.py, test_lilith.py, test_monte_meguido.py
                    # y test_cartas_oleada3_hist.py).
                    "0053", "0091", "0111", "0160",
                    # F4 ECL-012: #171, #215, #016/#031, #051 y #249 completas
                    "0171", "0215", "0016", "0031", "0051", "0249",
                    # F3 etapas 1 y 2 (silenciar): #202, #234, #193; tras U1
                    # (ECL-013 Q1) tambien #212 y #134
                    "0202", "0234", "0193", "0212", "0134",
                    # F3 etapa 6 (convertir): #181, #180 y #090 completas
                    "0181", "0180", "0090",
                    # ECL-026 (P1/P2): #151 completa
                    "0151",
                    # F3 etapa 7B (habilidad concedida): #143 completa
                    "0143",
                    # ECL-027: P3 Satanas #009/#027 y P9 Golpe Solar #259
                    "0009", "0027", "0259",
                    # F3 etapa 7C (conversion al resolver): #289 completa
                    "0289",
                    # F3 etapa 8 (prevenir): #128, #008, #017, #035 completas
                    "0128", "0008", "0017", "0035",
                    # F3 etapa 8B (ventana de evento): #131 completa
                    "0131",
                    # ECL-024: #276/#291 Colapso Global completas
                    "0276", "0291",
                    # ECL-030: #095 (C1), #113 (C3), #014/#047 (C2) completas
                    "0095", "0113", "0014", "0047",
                    # F3 etapa 8C-1: #280 Transformación y #023/#059 Fuego
                    # Purificador completas (#041 sigue parcial)
                    "0280", "0023", "0059",
                    # F3 etapa 8C-2: #278/#295 Duelo Espacial y #136 Fin de
                    # Travesia completas
                    "0278", "0295", "0136", "0192",
                    # F3 etapa 8C-3: #245 Custodios completa
                    "0245", "0102",
                    # F4 oleada 3 / D.TRIGMOV: #004/#054, #006/#050, #041,
                    # #089, #156, #233, #235, #265 y #296 completas
                    "0004", "0054", "0006", "0050", "0041", "0089", "0156",
                    "0233", "0235", "0265", "0296",
                    # ECL-029: #300 Lucifer (P7), #114 (P8c), #004/#054 y
                    # #089 revisadas, #126 Arakiel (P3), #071 Camael (P8a) y
                    # #112 Diadema (P8b) completas
                    "0300", "0114", "0126", "0071", "0112",
                    # F3 etapas 3-4: #124 Castiel, #144 Magog, #190 Laboratorio
                    "0124", "0144", "0190",
                    # F3 etapa 5 (jugar sin coste): #133, #116, #208, #211, #094
                    "0133", "0116", "0208", "0211", "0094",
                    # F4 lote B (extensiones, base.json congelado): #025/#065
                    # Trono del Cielo, #046 Libro de Revelaciones y #174 Mar
                    # de Azufre completas.
                    "0025", "0065", "0046", "0174",
                    # F4 oleada 3 (D.CANT): #005/#078 Chamuel, #076 Metatron,
                    # #119, #142, #153, #184, #189 y #201 completas
                    "0005", "0078", "0076", "0119", "0142", "0153", "0184",
                    "0189", "0201",
                    # F4 oleada 3 (D.DANO 1B-2): #186 Carro Egipcio completa
                    "0186",
                    # F4 D.DANO + D.COSTE: #033 Enoc completa (coste, ETB,
                    # activada de daño y continua de Héroes)
                    "0033",
                    # F4 D.DANO 1C: #149 Guardián del Tiempo y #218 Guitarra
                    # Morisca completas (supresión del daño recibido)
                    "0149", "0218",
                    # F4 D.COMBATE: #241 Ardor Celestial completa (elige hasta
                    # dos efectos: cancelar ataques, desterrar, barajar/robar)
                    "0241",
                    # F4 D.COMBATE: #032 Cain y #052 Beleth completas
                    "0032", "0052",
                    # F4 oleada 3: #283 Quantum Megumi completa (D.COSTE/
                    # D.MOMENTOS)
                    "0283",
                    # F4 D.FILTRO: #079 Gadriel (Fuerza 0) y #145 Llave del
                    # Abismo (con Furia) completas; #217 Flor de Lis (D.COMBATE)
                    "0079", "0145", "0217",
                    # F4 D.CONTROL: #224 Abu Simbel completa (ETB de retorno
                    # de control, restricciones de perder habilidad y de ganar
                    # control de cartas ajenas), #209 Hervidero de Sangre
                    # (intercambio atómico), #137 Corromper (control por el
                    # turno + Furia) y #011/#049 Leviathan (control + barajado
                    # diferido, no barajable, sin daño de combate)
                    "0224", "0209", "0137", "0011", "0049",
                    # F4 D.RESP: #018/#036 Guerra Celestial completas
                    "0018", "0036",
                    # F4 lote R: #056 Marca de la Bestia y #220 Grimorio
                    # completas (una prueba por clausula en
                    # tests/test_marca_bestia.py y tests/test_grimorio.py).
                    "0056", "0220",
                    # F4 D.CONTROL/D.COSTE: #010/#055 Belcebú completa
                    "0010", "0055",
                    # F4 D.CONTROL/D.FASE: #002/#030 Ángel Gabriel completa
                    "0002", "0030",
                    # F4 D.CONTROL: #187 Hacha Danesa y #298 Paladín de la luz
                    "0187", "0298",
                    # F4 D.CONTCEM: #117 La Bestia
                    "0117",
                    # F4 D.CONTCEM: #058 El Dragón Emerge
                    "0058",
                    # F4 D.CONTCEM: #103 Ascenso de Enoc
                    "0103",
                    # F4 D.CONTCEM: #169 Primer Sello
                    "0169",
                    # F4 D.CONTCEM: #140 Segundo Sello
                    "0140",
                    # F4 D.NOMBRAR N3: #228 Serafín
                    "0228",
                    # F4 D.CONTCEM: #273 Pecado Original
                    "0273",
                    # F4 D.NOMBRAR N4: #243 Gehena
                    "0243",
                    # F4 D.ELIGERIVAL: #154 Abad?n, #104 Visi?n de No? y
                    # #020/#039 Ca?da del Alba
                    "0154", "0104", "0020", "0039",
                    # F4 D.NOMBRAR N3 + Mirar con a_mano: #261 Tesoro
                    "0261",
                    # F4 D.ELIGERIVAL: #077 Moloch
                    "0077",
                    # F4 D.FILTRO: #168 Purificar Alma
                    "0168",
                    # F4 D.TRIGMOV: #231 Espada del Orden
                    "0231",
                    # F4 D.COSTE: #240 Pozo Impuro
                    "0240",
                    # F4 D.COSTE: #098 Clamor de los Justos
                    "0098",
                    # F4 D.COSTE: #200 Stonehenge
                    "0200",
                    # F4 D.CANT: #068 Baphomet
                    "0068",
                    # F4 D.COSTE: #082 Gog
                    "0082",
                    # F4 D.FUERZA: #125 Turiel
                    "0125",
                    # F4 D.CANT: #164 Titan Abismal
                    "0164",
                    # F4 D.COND: #185 Morgana
                    "0185",
                    # F4 D.TRIGMOV: #179 Wyrm de la Plaga
                    "0179",
                    # F4 D.REST: #213 Salmon del Saber
                    "0213",
                    # F4 D.REST: #266 Jinete de la Peste
                    "0266",
                    # F4 D.CANT: #163 Nephilim Titanico
                    "0163",
                    # F4 D.REST: #061 Sexto Sello
                    "0061",
                    # F4 D.COSTE: #122 Valac
                    "0122",
                    # F4 D.REST: #299 Angel Miguel
                    "0299",
                    # F4 D.CANT: #269 Jinete de la Muerte
                    "0269",
                    # F4 D.CANT: #110 Monte Herman
                    "0110",
                    # E.MATUSALEN: #088 Matusalen
                    "0088",
                    # F4 D.COSTE: #146 Cuerno de Titan (duracion indefinida)
                    "0146",
                    # F4 D.REST: #197 Marcha sobre Versalles
                    "0197",
                    # F4 D.KWTEMP: #287 Espada Divina
                    "0287",
                    # F4 D.AURA2: #175 Escamas de Azi
                    "0175",
                    # F4 D.COSTE: #037 Juicio de Vigilantes (AMB-078 resuelta)
                    "0037",
                    # F4 D.REST: #258 Ciudad de los Cesares (AMB-082 resuelta)
                    "0258",
                    # F4 D.CANT: #270 Adan
                    "0270",
                    # F4 D.REST: #263 Serafurgia
                    "0263",
                    # F4 D.REST: #196 Manipular Destino
                    "0196",
                    # F4 D.REST: #250 La Ultima Bestia
                    "0250",
                    # F4 D.LIMITE/D.COSTE: #003 Rafael
                    "0003",
                    # F4 D.RESP/D.COSTE: #272 Sacrificio Solar
                    "0272",
                    # F4 D.CONVERTIR: #288 Lucha Celestial
                    "0288",
                    # Reimpresiones de las anteriores (#034 Rafael, #290
                    # Sacrificio Solar) generadas por el catalogo.
                    "0034", "0290",
                    # F4 D.MOMENTOS/D.RESP: #106 Cuarto Sello
                    "0106",
                    # F4 D.CONVERTIR: #084 Nimrod
                    "0084",
                    # ECL-004/005: #199 Voces de Hielo
                    "0199",
                    # F4 D.CONVERTIR: #083 Canaan (copia indefinida)
                    "0083",
                    # Remates del lote 2 (D.COSTE/D.KWTEMP): #123, #148, #279
                    "0123", "0148", "0279",
                    # CP-101 / ECL-009 D2: #147 Marchosias
                    "0147",
                    # Remates del lote 2 (2a tanda): #221, #216, #264, #252,
                    # #205, #267 y #067
                    "0216", "0264", "0252", "0205", "0267", "0067",
                    # F4 D.RESP: #166 Canto de los Serafin
                    "0166",
                    # F4 D.FILTRO/D.REST: #248 Paladin David y #064 El Abismo
                    "0248", "0064",
                    # F4 D.MOSTRAR/D.CANT: #172 Garras de Demonio
                    "0172",
                    # F4 D.COMPUESTA/D.CANT: #022 El Arca
                    "0022",
                    # F4 D.KWTEMP: #085 Cam (AMB-090 resuelta)
                    "0085",
                    # F4 D.MOSTRAR: #203 Arco del Triunfo
                    "0203",
                    # Reimpresion de #022 El Arca (generada por el catalogo).
                    "0044",
                    # F4 D.REST/D.KWTEMP: #157 Los Marcados y #238 Brujas de Belial
                    "0157", "0238",
                    # F4 D.RESP/D.FILTRO: #207 y #195
                    "0207", "0195",
                    # F4 D.COSTE: #178 Arturo de Bretana
                    "0178",
                    # F4 D.TRIGMOV/D.KWTEMP: #070 Danel
                    "0070",
                    # F4 D.DANO/D.CONVERTIR: #152 Azi del Abismo
                    "0152",
                    # F4 D.CANT/D.AURA2: #107 Tercer Sello
                    "0107",
                    # F4 D.COSTE: #074 Caos
                    "0074",
                    # F4 D.AUTOCOSTE/D.RESP: #141 Armadura Celestial
                    "0141",
                    # F4 D.COSTE/D.RESP: #167 Rugido de Titan
                    "0167",
                    # F4 D.EXHUMAR: #105 Conocimiento Prohibido
                    "0105",
                    # F4 D.CANT/D.MOSTRAR: #198 Ragnarok
                    "0198",
                    # F4 D.MOSTRAR: #277/#293 Acabar la Esperanza
                    "0277", "0293",
                    # F4 D.COSTE/D.FUERZA/D.DANO: #183 Heracles
                    "0183",
                    # F4 D.MOSTRAR: #165 Falso Profeta
                    "0165",
                    # ECL-026 P3 (reduccion_coste de jugar): #001/#015/#028
                    # Miguel completas
                    "0001", "0015", "0028",
                    # F4 oleada 3 (D.FUERZA): #043, #057, #173, #222 y #236
                    # completas (#087 Abel queda parcial)
                    "0043", "0057", "0173", "0222", "0236",
                    # F4 oleada 3 (D.KWTEMP): #132 Jared, #159 Jafet y #214
                    # Carro de Sol completas (#095, #113, #014/#047 y #024/#060
                    # parciales)
                    "0132", "0159", "0214",
                    # F4 oleada 3 (D.HIST): #080, #129, #155, #161, #176,
                    # #230 y #285 completas (#089, #120 y #160 parciales)
                    "0080", "0129", "0155", "0161", "0176", "0230", "0285",
                    # ECL-028 H1 (CP-092): #120 Raguel completa
                    "0120",
                    # F4 D.COMBATE/D.MOMENTOS: #086 Elias (AMB-127)
                    "0086",
                    # E.ESCRITURA: #301 Escritura Sagrada
                    "0301",
                    # Dictamen 2026-11-06: #204 Tunel de Madriguera
                    "0204",
                    # Dictamen 2026-11-06: #221 Was
                    "0221",
                    # Dictamen 2026-11-06: #092 Samael
                    "0092",
                    # Dictamen 2026-11-07: #130 Sem
                    "0130",
                    # Dictamen 2026-11-07: #170 Daga del Bandido
                    "0170",
                    # Dictamen 2026-11-07: #139 Rito del Bandido
                    "0139",
                    # Dictamen 2026-11-07: #167 Rugido de Titan
                    "0167",
                    "0012", "0013", "0069", "0093",
                    "0108", "0109", "0191", "0210",
                    "0206", "0223", "0244", "0246", "0162", "0177", "0182",
                    "0237", "0271", "0087", "0081", "0019", "0038", "0042", "0101", "0135",
                    "0138", "0260", "0275", "0302",
                    "0188", "0229", "0247",
                    "0256", "0294", "0262", "0268", "0274", "0282", "0297",
                    "0024", "0060",
                    # Lote batch A: permiso de origen desde el Cementerio y
                    # activadas de Oro (#219, #253, #284; AMB-131/134).
                    "0219", "0253", "0284",
                    # Lote batch E: #096 Expulsar el Mal, #121 Tanin,
                    # #127 El Bandido Egipcio y #158 Cush (AMB-147..150).
                    "0096", "0121", "0127", "0158",
                    # Lote batch D: #007/#048 Zadquiel, #063 Trompeta del
                    # Apocalipsis, #115 Libro de las Obras y #118 Furfur
                    # (AMB-143/146).
                    "0007", "0048", "0063", "0115", "0118",
                    # Lote batch M: #026/#066 Trono del Dragon, #029 Gran
                    # Dragon, #045 Libro de Enoc y #097 Pacto Sangriento
                    # (AMB-181..184).
                    "0026", "0066", "0029", "0045", "0097"}
for clave, e in PROGRAMAS["cartas"].items():
    chk(f"#{por_numero(clave).numero} declara por separado ETB y carta completa",
        "completo" in e and "completo_carta" in e,
        f"completo={e.get('completo')} completo_carta={e.get('completo_carta')}")
    # Las cartas que tienen mas de una clausula en su ETB solo estan completas
    # si todas esas clausulas funcionan. #053 quedo completa en el lote I (el
    # Mostrar al entrar y al bloquear, la decision de jugar con reduccion y la
    # activada de Furia); #234 sigue parcial porque le falta nombrar y silenciar
    # una carta.
    # "completo" habla del ETB, y hay cartas sin ETB: #174 es solo restricciones
    # y #116 dispara cuando el oponente juega una carta gratis. Para esas, lo
    # que se comprueba es que sean completas RESPECTO A LO QUE TIENEN.
    tiene_etb = any(p.get("evento") == "etb" for p in e.get("programa") or ())
    if tiene_etb:
        chk(f"#{por_numero(clave).numero} su ETB esta completo",
            e.get("completo") is True, str(e.get("completo")))
    elif any(p.get("evento") for p in e.get("programa") or ()):
        # Las cartas con eventos distintos de ETB también declaran la
        # completitud de ese disparador. #116 quedó completa en F3 etapa 5
        # (confirmación opcional); los disparadores nuevos de salida/descarte
        # están implementados por completo.
        chk(f"#{por_numero(clave).numero} declara el estado de su disparador",
            e.get("completo") is True and len(e.get("pendiente", "")) > 60,
            f"completo={e.get('completo')} pendiente={e.get('pendiente', '')[:40]!r}")
    elif e.get("sin_habilidades") is True:
        # Carta sin texto de habilidad (Oro sin texto): completa por definicion.
        chk(f"#{por_numero(clave).numero} sin texto de habilidad: completa y lo explica",
            e.get("completo") is True and len(e.get("pendiente", "")) > 60,
            f"completo={e.get('completo')}")
    elif e.get("resolucion_talisman"):
        # Talisman con resolucion declarada: completo o no, explica que falta.
        chk(f"#{por_numero(clave).numero} declara el estado de su resolucion",
            isinstance(e.get("completo"), bool) and len(e.get("pendiente", "")) > 60,
            f"completo={e.get('completo')} pendiente={e.get('pendiente', '')[:40]!r}")
    elif e.get("activadas"):
        chk(f"#{por_numero(clave).numero} declara el estado de su habilidad activada",
            isinstance(e.get("completo"), bool) and len(e.get("pendiente", "")) > 60,
            f"completo={e.get('completo')} pendiente={e.get('pendiente', '')[:40]!r}")
    elif (e.get("modificadores_coste") or e.get("limites")
          or e.get("coste_propio")):
        # Carta de coste/limite (#208): su estado se declara y se explica.
        chk(f"#{por_numero(clave).numero} declara el estado de su modificador de coste",
            isinstance(e.get("completo"), bool) and len(e.get("pendiente", "")) > 60,
            f"completo={e.get('completo')} pendiente={e.get('pendiente', '')[:40]!r}")
    else:
        chk(f"#{por_numero(clave).numero} sin ETB declara por que no es completa",
            e.get("completo") is False and len(e.get("pendiente", "")) > 60,
            f"completo={e.get('completo')} pendiente={e.get('pendiente', '')[:40]!r}")
    if clave in CARTAS_COMPLETAS:
        # #073: ETB + continua. F4 Lote 0: #150 (ETB opcional con coste) y #227
        # (Oro sin texto); su prueba por clausula esta en test_cartas_lote0.py.
        chk(f"#{clave} su carta completa esta completa", e.get("completo_carta") is True,
            str(e.get("completo_carta")))
    else:
        chk(f"#{por_numero(clave).numero} su carta NO esta completa",
            e.get("completo_carta") is False, str(e.get("completo_carta")))
    chk(f"#{por_numero(clave).numero} explica QUE falta", len(e.get("pendiente", "")) > 60,
        e.get("pendiente", "")[:70])

# Y el motor tiene que propagar los DOS campos al log, no solo uno: si el log
# solo dijera "completo", un test de partida real no podria distinguir una
# carta entera de una a medio hacer.
g = nueva()
# #282 Guerrillero Rodriguez (ETB conectado y carta completa desde el lote O)
# se juega para comprobar que el log propaga LOS DOS campos. Ya no queda
# ninguna carta parcial con ETB, asi que la coherencia se comprueba contra el
# JSON real de la carta: el log no puede inventar un valor distinto.
d282 = por_numero("282")
jugar(g, en_mano(g, 0, d282.id))
ev = [e for e in g.st.log.events if e.tipo == "etb_dispara"]
chk("el log lleva AMBOS campos", ev and "completa" in ev[-1].datos
    and "completa_carta" in ev[-1].datos, str(ev[-1].datos) if ev else "")
_entrada282 = (cargar_catalogo()["cartas"] if "cargar_catalogo" in globals()
               else {}) or {}
_entrada282 = _entrada282.get("0282", {})
chk("y son coherentes con el JSON",
    ev and ev[-1].datos.get("completa") is _entrada282.get("completo")
    and ev[-1].datos.get("completa_carta") is _entrada282.get("completo_carta"),
    str(ev[-1].datos) if ev else "")

# ==================================================================
# ==================================================================
hdr("P10  la partida decidida CORTA el programa")
# El estado se comprueba en todo momento (02_zonas.md:11): si un paso decide la
# partida, los pasos siguientes ya no existen. Sin este corte, "Roba una carta;
# Baraja una carta del Cementerio" con una sola carta en el mazo declara ganador
# y acto seguido devuelve una carta al Castillo del PERDEDOR. El resultado
# conserva un ganador, pero el estado ya es incoherente y todo lo que se ejecute
# despues (otra resolucion, un fin de turno, un test) opera sobre una partida
# muerta. Y es silencioso: no hay error, solo un mazo con una carta de mas.
from myl.engine.efectos import aplicar_programa  # noqa: E402

d74 = por_numero("074")


def _programa_roba_y_baraja(n_castillo=1):
    """P0 con una carta en el Castillo y una en su Cementerio, y el programa.

    Robar se lleva la unica carta del Castillo, asi que P0 pierde en el paso 1.
    """
    g = nueva()
    p0 = g.st.jugadores[0]
    p0.castillo.clear()
    for _ in range(n_castillo):
        p0.castillo.append(CardInst(uid=g.st.nuevo_uid(), def_id=d74.id, owner=0,
                                    controller=0, zona=Zone.CASTILLO,
                                    texto_flags=d74.texto_flags))
    p0.cementerio.clear()
    en_cem = CardInst(uid=g.st.nuevo_uid(), def_id=d74.id, owner=0, controller=0,
                      zona=Zone.CEMENTERIO, texto_flags=d74.texto_flags)
    p0.cementerio.append(en_cem)
    pasos = [{"v": "robar", "params": {"n": 1}},
             {"v": "barajar", "params": {"n": 1, "objetivo": "cementerio"}}]
    return g, p0, en_cem, pasos


# (1) El programa como lista plana, el camino de `aplicar_programa`
g, p0, en_cem, pasos = _programa_roba_y_baraja()
aplicar_programa(g, pasos, 0)
chk("el Robo vacia el Castillo y P0 pierde", g.st.ganador == 1, str(g.st.ganador))
chk("pero el Barajar NO se ejecuta: la carta sigue en el Cementerio",
    en_cem.zona is Zone.CEMENTERIO, en_cem.zona.value)
chk("y el Castillo del perdedor sigue a 0", len(p0.castillo) == 0,
    str(len(p0.castillo)))
corte = [e for e in g.st.log.events if e.tipo == "programa_interrumpido"]
chk("y queda registrado en que paso se corto", bool(corte), "sin registro")
chk("el corte fue en el paso 1 de 2", corte and corte[0].datos.get("paso") == 1,
    str(corte[0].datos) if corte else "")

# (2) El mismo programa dentro de una `secuencia`, que es como llegan de verdad
g, p0, en_cem, pasos = _programa_roba_y_baraja()
aplicar_programa(g, [{"op": "secuencia", "pasos": pasos}], 0)
chk("y tambien dentro de una secuencia, que es el camino real de los programas",
    g.st.ganador == 1 and en_cem.zona is Zone.CEMENTERIO and len(p0.castillo) == 0,
    f"ganador={g.st.ganador} zona={en_cem.zona.value} cast={len(p0.castillo)}")

# (3) Y sin decision NO corta: el programa entero se ejecuta
g, p0, en_cem, pasos = _programa_roba_y_baraja(n_castillo=5)
aplicar_programa(g, pasos, 0)
chk("si NADIE pierde, el programa entero se ejecuta",
    g.st.ganador is None and en_cem.zona is Zone.CASTILLO,
    f"ganador={g.st.ganador} zona={en_cem.zona.value}")
chk("y no se registra ningun corte",
    not [e for e in g.st.log.events if e.tipo == "programa_interrumpido"],
    "se corto sin que hubiera ganador")

print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print("  - " + f)
    sys.exit(1)
print("OK: los primeros programas de carta funcionan contra su texto real")
