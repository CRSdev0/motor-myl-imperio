from __future__ import annotations

import os
import sys
from copy import deepcopy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, CardType, Game, Zone
from myl.engine.cards import CardInst
from myl.engine.efectos import ErrorDeEfecto, mover_a_castillo, poner_en_castillo
from myl.engine.state import ErrorDeInvariante
from myl.engine.triggers import Disparador
from myl.engine.efectos import aplicar, aplicar_programa


DB = CardDb.load()
TOTAL = 0
FALLOS: list[str] = []


def chk(desc: str, ok: bool, extra: str = "") -> None:
    global TOTAL
    TOTAL += 1
    if not ok:
        FALLOS.append(f"{desc} [{extra}]")
        print(f"  [FALLA] {desc} [{extra}]")


def nueva(seed: int = 2201) -> Game:
    g = Game([construir_mazo(DB, seed=seed, nombre="A"),
              construir_mazo(DB, seed=seed + 1, nombre="B")],
             DB, seed=seed * 17, nombres=("A", "B"))
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    for p in g.st.jugadores:
        for zona in Zone:
            p.zona(zona).clear()
    g.elecciones.clear()
    g.st.log.clear()
    return g


def instancia(g: Game, def_id: int, owner: int, zone: Zone,
              controller: int | None = None,
              tenedor: int | None = None) -> CardInst:
    c = CardInst(
        uid=g.st.nuevo_uid(), def_id=def_id, owner=owner,
        controller=(owner if zone.en_juego and controller is None
                    else controller),
        zona=zone, texto_flags=DB.get(def_id).texto_flags,
    )
    fisico = c.controller if zone.en_juego else (
        owner if tenedor is None else tenedor
    )
    g.st.jugadores[fisico].zona(zone).append(c)
    return c


def def_tipo(tipo: CardType) -> int:
    return DB.by_type(tipo)[0].id


def def_numero(numero: str | int) -> int:
    clave = str(numero).zfill(3)
    return next(c.id for c in DB.all() if c.numero == clave)


def snapshot(g: Game):
    zonas = tuple(
        tuple((c.uid, c.owner, c.controller, c.zona, tuple(c.armas))
              for c in p.zona(z))
        for p in g.st.jugadores for z in Zone
    )
    eventos = deepcopy(g.st.log.events)
    return zonas, eventos, tuple(g.elecciones), g.rng.getstate()


# Reproducción previa al arreglo: un índice desconocido llegaba a deque.insert
# después de retirar la carta y la dejaba huérfana.
g = nueva()
c = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.MANO)
antes = (c.zona, list(g.st.jugadores[0].mano), list(g.st.jugadores[0].castillo),
         len(g.st.log.events), g.rng.getstate())
rechazado = False
try:
    g.st.mover(c, Zone.CASTILLO, index="extremo-invalido",
               barajar_castillo=False, razon="auditoria_poner_castillo")
except (TypeError, ValueError, ErrorDeInvariante):
    rechazado = True
despues = (c.zona, list(g.st.jugadores[0].mano), list(g.st.jugadores[0].castillo),
           len(g.st.log.events), g.rng.getstate())
chk("extremo inválido rechaza sin extraer ni mutar", rechazado and despues == antes,
    f"antes={antes[:4]}, despues={despues[:4]}")


# Ambas posiciones preservan todo el resto del Castillo y usan la carta
# identificada, sin revelar la decisión ni barajar.
for posicion in ("tope", "fondo"):
    g = nueva()
    viejas = [instancia(g, def_tipo(CardType.ALIADO), 0, Zone.CASTILLO)
              for _ in range(3)]
    carta = instancia(g, def_tipo(CardType.TOTEM), 0, Zone.MANO)
    rng_antes = g.rng.getstate()
    resultado = poner_en_castillo(g, 0, carta, posicion)
    esperado = [carta, *viejas] if posicion == "tope" else [*viejas, carta]
    chk(f"carta de Mano entra al {posicion} con el resto intacto",
        resultado["estado"] == "resuelto"
        and list(g.st.jugadores[0].castillo) == esperado
        and carta.controller is None and carta.owner == 0
        and g.rng.getstate() == rng_antes,
        f"castillo={[c.uid for c in g.st.jugadores[0].castillo]}")


# Parámetros y referencias inválidos se rechazan antes de alterar cartas,
# elecciones, eventos o RNG.
g = nueva()
valida = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
bad_ref = CardInst(
    uid=valida.uid, def_id=valida.def_id, owner=0, controller=0,
    zona=Zone.LINEA_DEFENSA,
)
for posicion in (None, "castillo", "medio", True):
    antes = snapshot(g)
    rechazo = False
    try:
        poner_en_castillo(g, 0, valida.uid, posicion)
    except ErrorDeEfecto:
        rechazo = True
    chk(f"posición inválida {posicion!r} no muta", rechazo and snapshot(g) == antes)
for carta in (True, 1.5, str(valida.uid), 999999, bad_ref):
    antes = snapshot(g)
    rechazo = False
    try:
        poner_en_castillo(g, 0, carta, "tope")
    except (ErrorDeEfecto, ErrorDeInvariante):
        rechazo = True
    chk(f"identidad inválida {carta!r} no muta",
        rechazo and snapshot(g) == antes)


# Orígenes cubiertos por el alcance de esta etapa. Solo las cinco zonas en
# juego generan notificación de salida; Mano y Cementerio son zonas externas.
origenes = (
    Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO,
    Zone.RESERVA_ORO, Zone.ORO_PAGADO, Zone.MANO, Zone.CEMENTERIO,
)
for indice, origen in enumerate(origenes):
    g = nueva(seed=2300 + indice)
    carta = instancia(g, def_tipo(CardType.ALIADO), 0, origen)
    g.registro.registrar(
        carta.uid, Disparador("salida", "prueba_salida", [], params={}),
    )
    resultado = poner_en_castillo(g, 0, carta.uid, "fondo")
    notificada = len([
        e for e in g.st.log.events
        if e.tipo == "salida_dispara" and e.datos.get("carta") == carta.uid
    ])
    chk(f"origen {origen.value} llega al Castillo correcto",
        resultado["estado"] == "resuelto"
        and carta in g.st.jugadores[0].castillo
        and carta.controller is None
        and notificada == (1 if origen.en_juego else 0),
        f"estado={resultado['estado']}, salidas={notificada}")


# La zona de destino corresponde al owner aunque la carta esté bajo control o
# en una colección física del rival.
g = nueva()
controlada = instancia(
    g, def_tipo(CardType.ALIADO), owner=0, zone=Zone.LINEA_ATAQUE,
    controller=1,
)
res = poner_en_castillo(g, 1, controlada.uid, "tope")
chk("carta propia controlada por el rival va al Castillo de su dueño",
    res["estado"] == "resuelto"
    and controlada in g.st.jugadores[0].castillo
    and controlada not in g.st.jugadores[1].castillo
    and controlada.controller is None)
g = nueva()
mano_ajena = instancia(
    g, def_tipo(CardType.ALIADO), owner=1, zone=Zone.MANO, tenedor=0,
)
res = poner_en_castillo(g, 0, mano_ajena.uid, "fondo")
chk("carta ajena en Mano física del actor va al Castillo de su dueño",
    res["estado"] == "resuelto"
    and mano_ajena in g.st.jugadores[1].castillo
    and mano_ajena not in g.st.jugadores[0].castillo
    and mano_ajena.controller is None)


# Indestructible e Indesterrable no protegen contra este movimiento. En cambio,
# no poder salir del juego, una inmunidad y jugandose sí bloquean.
from myl.engine.keywords import KW_INDESTRUCTIBLE, KW_INDESTERRABLE

g = nueva()
marcada = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
marcada.texto_flags |= KW_INDESTRUCTIBLE | KW_INDESTERRABLE
res = poner_en_castillo(g, 0, marcada.uid, "tope")
chk("Indestructible e Indesterrable no bloquean poner_en_castillo",
    res["estado"] == "resuelto" and marcada in g.st.jugadores[0].castillo)

for atributo in ("jugandose", "no_puede_salir_hasta_turno"):
    g = nueva()
    carta = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
    if atributo == "jugandose":
        carta.jugandose = True
    else:
        carta.no_puede_salir_hasta_turno = g.st.turno + 1
    antes_zona = carta.zona
    res = poner_en_castillo(g, 0, carta.uid, "fondo")
    chk(f"{atributo} bloquea el movimiento efectivo",
        res["estado"] == "bloqueado" and carta.zona is antes_zona
        and carta not in g.st.jugadores[0].castillo)

g = nueva()
azufre = instancia(g, def_numero(174), 1, Zone.LINEA_APOYO)
coste_uno = next(
    d for d in DB.by_type(CardType.ALIADO) if d.coste_oro == 1
)
fuente = instancia(g, coste_uno.id, 0, Zone.LINEA_DEFENSA)
res = poner_en_castillo(g, 0, azufre.uid, "tope", fuente=fuente)
chk("la inmunidad aplicable bloquea el movimiento y conserva el objetivo",
    res["estado"] == "bloqueado" and azufre.zona is Zone.LINEA_APOYO
    and azufre in g.st.jugadores[1].linea_apoyo
    and g.st.log.of_type("inmune_afectado"))


# Un Arma de otro dueño va al mismo extremo de su propio Castillo sin abrir
# elección si su grupo solo tiene una carta.
g = nueva()
existente_p0 = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.CASTILLO)
existente_p1 = instancia(g, def_tipo(CardType.ALIADO), 1, Zone.CASTILLO)
portador = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
arma = instancia(
    g, def_tipo(CardType.ARMA), 1, Zone.LINEA_DEFENSA, controller=0,
)
portador.armas.append(arma.uid)
rng_antes = g.rng.getstate()
res = poner_en_castillo(g, 0, portador.uid, "tope")
chk("dueños distintos llegan al mismo extremo sin elección",
    res["estado"] == "resuelto" and not g.elecciones
    and list(g.st.jugadores[0].castillo) == [portador, existente_p0]
    and list(g.st.jugadores[1].castillo) == [arma, existente_p1]
    and not portador.armas and g.rng.getstate() == rng_antes)

# El dueño de un bloque con alternativas elige en privado también para fondo.
g = nueva()
fondo_existente = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.CASTILLO)
portador = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
arma = instancia(g, def_tipo(CardType.ARMA), 0, Zone.LINEA_DEFENSA)
portador.armas.append(arma.uid)
res = poner_en_castillo(g, 0, portador.uid, "fondo")
chk("alternativa de orden suspende el movimiento y es privada",
    res["estado"] == "pendiente_orden" and len(g.elecciones) == 1
    and g.elecciones[0].jugador == 0 and g.elecciones[0].privada
    and portador.zona is Zone.LINEA_DEFENSA
    and arma.zona is Zone.LINEA_DEFENSA)
g.aplicar(Action.elegir_orden(portador.uid))
g.aplicar(Action.elegir_orden(arma.uid))
chk("fondo usa orden confirmado y conserva el resto",
    list(g.st.jugadores[0].castillo) == [fondo_existente, portador, arma])
chk("el log de la elección no se publica",
    all(e.destinatarios_privados == (0,)
        for e in g.st.log.of_type("eleccion_resuelta")))


# El objetivo y las Armas se revalidan al confirmar un orden suspendido.
g = nueva()
portador = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
arma = instancia(g, def_tipo(CardType.ARMA), 0, Zone.LINEA_DEFENSA)
portador.armas.append(arma.uid)
pendiente = poner_en_castillo(g, 0, portador.uid, "tope")
movimientos_antes = len(g.st.log.of_type("mover"))
rng_antes = g.rng.getstate()
portador.jugandose = True
g.aplicar(Action.elegir_orden(arma.uid))
g.aplicar(Action.elegir_orden(portador.uid))
chk("pérdida de interacción durante la espera rechaza el bloque completo",
    pendiente["estado"] == "pendiente_orden"
    and portador in g.st.jugadores[0].linea_defensa
    and arma in g.st.jugadores[0].linea_defensa
    and len(g.st.log.of_type("mover")) == movimientos_antes
    and g.rng.getstate() == rng_antes
    and not g.elecciones)


# Reproducción de revisión independiente: una UID puede volver a la misma zona
# tras cambiar de copia mientras sigue abierta la elección antigua.
for cambio in ("portador", "arma", "ambos"):
    g = nueva(seed=2400 + ("portador", "arma", "ambos").index(cambio))
    portador = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
    arma = instancia(g, def_tipo(CardType.ARMA), 0, Zone.LINEA_DEFENSA)
    portador.armas.append(arma.uid)
    identidad_portador = g.st.identidad_copia(portador)
    identidad_arma = g.st.identidad_copia(arma)
    reserva_robo = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.CASTILLO)
    exterior = aplicar_programa(
        g,
        [
            {"v": "poner_en_castillo",
             "params": {"carta": portador.uid, "posicion": "tope"}},
            {"v": "robar", "params": {"n": 1}},
        ],
        0,
    )
    if len(g.elecciones) == 1:
        g.aplicar(Action.elegir_orden(portador.uid))
    if cambio == "portador":
        g.st.mover(portador, Zone.LINEA_ATAQUE, razon="prueba_cambio_copia")
        g.st.mover(portador, Zone.LINEA_DEFENSA, razon="prueba_reentrada_copia")
    elif cambio == "arma":
        g.st.mover(arma, Zone.LINEA_ATAQUE, razon="prueba_cambio_copia")
        g.st.mover(arma, Zone.LINEA_DEFENSA, razon="prueba_reentrada_copia")
    else:
        g.st.mover(portador, Zone.MANO, razon="prueba_salida_copia")
        g.st.mover(portador, Zone.LINEA_DEFENSA, controlador=0,
                   razon="prueba_reentrada_copia")
        g.st.mover(arma, Zone.LINEA_DEFENSA, controlador=0,
                   razon="prueba_reentrada_copia")
        portador.armas.append(arma.uid)
    rng_antes = g.rng.getstate()
    g.aplicar(Action.elegir_orden(arma.uid))
    identidades_cambiadas = (
        (portador.identidad_copia != identidad_portador)
        == (cambio in ("portador", "ambos"))
        and (arma.identidad_copia != identidad_arma)
        == (cambio in ("arma", "ambos"))
    )
    chk(f"cambio de copia del {cambio} invalida la orden pendiente completa",
        exterior["pendientes"] and not g.elecciones
        and identidades_cambiadas
        and portador in g.st.jugadores[0].linea_defensa
        and arma in g.st.jugadores[0].linea_defensa
        and portador not in g.st.jugadores[0].castillo
        and arma not in g.st.jugadores[0].castillo
        and reserva_robo in g.st.jugadores[0].castillo
        and not g.st.jugadores[0].mano
        and g.rng.getstate() == rng_antes,
        f"salida={exterior}, evento_robar={g.st.log.of_type('robar')}")


# Una carta en Mano bloqueada por jugandose no autoriza revelar su identidad.
g = nueva()
oculta = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.MANO)
oculta.jugandose = True
nombre_oculto = DB.get(oculta.def_id).nombre
rng_antes = g.rng.getstate()
bloqueo = poner_en_castillo(g, 0, oculta.uid, "tope")
evento_interno = next(
    e for e in g.st.log.events if e.tipo == "poner_en_castillo_bloqueado"
)
vistas = {
    "pública": g.eventos_publicos(),
    "propia": g.eventos_para(0),
    "rival": g.eventos_para(1),
}
publica_json = repr(vistas["pública"])
propia_json = repr(vistas["propia"])
rival_json = repr(vistas["rival"])
chk("el bloqueo de Mano conserva detalle solo en el evento interno y vista propia",
    bloqueo["estado"] == "bloqueado"
    and evento_interno.datos.get("carta") == oculta.uid
    and evento_interno.datos.get("nombre") == nombre_oculto
    and evento_interno.datos.get("protege") == nombre_oculto
    and evento_interno.destinatarios_privados == (0,)
    and any(e["tipo"] == "poner_en_castillo_bloqueado"
            and e.get("carta") == oculta.uid for e in vistas["propia"])
    and str(oculta.uid) not in publica_json
    and nombre_oculto not in publica_json
    and "poner_en_castillo_bloqueado" not in publica_json
    and str(oculta.uid) not in rival_json
    and nombre_oculto not in rival_json
    and "poner_en_castillo_bloqueado" not in rival_json
    and oculta in g.st.jugadores[0].mano
    and not g.st.log.of_type("mover")
    and g.rng.getstate() == rng_antes,
    f"pública={vistas['pública']}, propia={vistas['propia'][-1:]}, rival={vistas['rival']}")

# Desde una zona pública, el bloqueo y la identidad siguen visibles para todos.
g = nueva()
publica = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
publica.no_puede_salir_hasta_turno = g.st.turno + 1
nombre_publico = DB.get(publica.def_id).nombre
poner_en_castillo(g, 0, publica.uid, "fondo")
evento_publico = next(
    e for e in g.eventos_publicos()
    if e["tipo"] == "poner_en_castillo_bloqueado"
)
chk("el bloqueo de una zona pública conserva su identidad pública",
    evento_publico.get("carta") == publica.uid
    and evento_publico.get("nombre") == nombre_publico
    and str(publica.uid) in repr(g.eventos_para(1)))


# Cada transición real de zona renueva la identidad de copia aunque alguna
# rutina interna no use GameState.mover(). El ordenamiento dentro del Castillo
# no cambia de copia.
g = nueva()
c = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_ATAQUE)
identidad = g.st.identidad_copia(c)
g.st.mover(c, Zone.LINEA_DEFENSA, razon="prueba_identidad_copia")
chk("mover renueva la identidad de copia", c.identidad_copia != identidad)

g = nueva()
c = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.CASTILLO)
instancia(g, def_tipo(CardType.ALIADO), 0, Zone.CASTILLO)
identidad = g.st.identidad_copia(c)
g.st.robar(0, 1, g.rng)
chk("robar renueva la identidad de copia", c.identidad_copia != identidad)

g = nueva()
c = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.CASTILLO)
instancia(g, def_tipo(CardType.ALIADO), 0, Zone.CASTILLO)
identidad = g.st.identidad_copia(c)
g.st.botar_castillo(0, 1, destino=Zone.CEMENTERIO, es_dano=False)
chk("botar renueva la identidad de copia", c.identidad_copia != identidad)

g = nueva()
c = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.CASTILLO)
instancia(g, def_tipo(CardType.ALIADO), 0, Zone.CASTILLO)
identidad = g.st.identidad_copia(c)
g.st.danar_castillo(0, 1, destino=Zone.CEMENTERIO)
chk("daño al Castillo renueva la identidad de copia",
    c.identidad_copia != identidad)

g = nueva()
aliado = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_ATAQUE)
oro = instancia(g, def_tipo(CardType.ORO), 0, Zone.ORO_PAGADO)
identidad_aliado = g.st.identidad_copia(aliado)
identidad_oro = g.st.identidad_copia(oro)
g.st.agrupar(0)
chk("agrupar renueva la identidad de copia en ambas zonas",
    aliado.identidad_copia != identidad_aliado
    and oro.identidad_copia != identidad_oro)

g = nueva()
bloque = [
    instancia(g, def_tipo(CardType.ALIADO), 0, Zone.CASTILLO),
    instancia(g, def_tipo(CardType.ARMA), 0, Zone.CASTILLO),
]
identidades = [g.st.identidad_copia(c) for c in bloque]
g.st.colocar_bloque_castillo(0, list(reversed(bloque)), "tope")
contexto_mirar = g.st._capturar_contexto_mirar_castillo(
    0, 0, tuple(list(g.st.jugadores[0].castillo)[:len(bloque)]),
)
g.st.reordenar_tope_castillo(
    contexto_mirar, [c.uid for c in reversed(bloque)], jugador=0,
)
chk("reordenar dentro del Castillo conserva la identidad de copia",
    [c.identidad_copia for c in bloque] == identidades)

g = nueva()
c = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
c.habilidades_usadas["auditoria"] = (g.st.turno, Zone.LINEA_DEFENSA.value)
identidad = g.st.identidad_copia(c)
res = poner_en_castillo(g, 0, c.uid, "tope")
chk("poner_en_castillo crea copia nueva y limpia usos de la copia anterior",
    res["estado"] == "resuelto"
    and g.st.identidad_copia(c) != identidad
    and not c.habilidades_usadas and c.controller is None
    and sum(c in jugador.zona(zona)
            for jugador in g.st.jugadores for zona in Zone) == 1)


# Arma directa se desvincula sin arrastrar al portador.
g = nueva()
portador = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
arma = instancia(g, def_tipo(CardType.ARMA), 0, Zone.LINEA_DEFENSA)
portador.armas.append(arma.uid)
res = poner_en_castillo(g, 0, arma.uid, "tope")
chk("Arma directa se desvincula y el portador permanece",
    res["estado"] == "resuelto" and arma in g.st.jugadores[0].castillo
    and portador in g.st.jugadores[0].linea_defensa
    and not portador.armas)


# El bloque se mueve entero antes de notificar. Portador y Arma tienen cada
# uno su propia salida, despachada una sola vez con el snapshot de origen.
g = nueva()
portador = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
arma = instancia(g, def_tipo(CardType.ARMA), 0, Zone.LINEA_DEFENSA)
portador.armas.append(arma.uid)
for carta in (portador, arma):
    g.registro.registrar(
        carta.uid, Disparador("salida", "una_salida", [], params={}),
    )
res = poner_en_castillo(g, 0, portador.uid, "tope")
g.aplicar(Action.elegir_orden(arma.uid))
g.aplicar(Action.elegir_orden(portador.uid))
for carta in (portador, arma):
    salidas = [
        e for e in g.st.log.of_type("salida_dispara")
        if e.datos.get("carta") == carta.uid
    ]
    datos = g.datos_origen_salida(carta)
    chk(f"salida única y origen capturado para {carta.uid}",
        len(salidas) == 1 and datos is not None
        and datos["zona"] is Zone.LINEA_DEFENSA
        and carta.zona is Zone.CASTILLO)
chk("la invocación conserva por separado los UID directos y arrastrados",
    res["pendientes"] and portador.uid in res["pendientes"][0].candidatos
    and res["movidas"] == [] and res["arrastradas"] == [arma.uid],
    f"resultado={res}")


# ECL-017 Q1: un disparador de salida que pide orden se declara al terminar el
# programa completo, así que el paso posterior (robar) ya corrió. Al confirmar
# el orden, la carta no se vuelve a poner y el robo no se repite.
g = nueva()
vieja_a = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.CASTILLO)
vieja_b = instancia(g, def_tipo(CardType.TOTEM), 0, Zone.CASTILLO)
objetivo = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
g.registro.registrar(
    objetivo.uid,
    Disparador(
        "salida", "mirar_al_salir", [],
        params={"programa": [{
            "v": "mirar",
            "params": {"n": 2, "zona": "castillo", "de": "propio"},
        }]},
    ),
)
resultado_programa = aplicar_programa(
    g,
    [
        {"v": "poner_en_castillo",
         "params": {"carta": objetivo.uid, "posicion": "tope"}},
        {"v": "robar", "params": {"n": 1}},
    ],
    0,
)
chk("la salida se declara tras el programa completo: el robo exterior ya corrió",
    len(g.elecciones) == 1
    and g.elecciones[0].clave.startswith("mirar_orden:")
    and len(g.st.jugadores[0].mano) == 1
    and len(g.st.log.of_type("robar")) == 1
    and resultado_programa["pendientes"],
    f"resultado={resultado_programa}, elecciones={g.elecciones}, "
    f"mano={[c.uid for c in g.st.jugadores[0].mano]}, "
    f"castillo={[c.uid for c in g.st.jugadores[0].castillo]}")
while g.elecciones:
    pendiente = g.elecciones[0]
    g.aplicar(Action.elegir_orden(next(
        u for u in pendiente.candidatos if u not in pendiente.eleccion_uids)))
chk("reanudar completa la salida sin repetir el robo exterior ni el movimiento",
    not g.elecciones
    and len(g.st.log.of_type("robar")) == 1
    and len([e for e in g.st.log.of_type("mover")
             if e.datos.get("carta") == objetivo.uid
             and e.datos.get("a") == Zone.CASTILLO.value]) == 1)


# El error de una salida aborta el programa posterior, pero no revierte el
# movimiento legítimo que ya ocurrió.
g = nueva()
objetivo = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
despues = instancia(g, def_tipo(CardType.TOTEM), 0, Zone.MANO)
g.registro.registrar(
    objetivo.uid,
    Disparador("salida", "salida_fallida", ["mirar"],
               params={"zona": "zona_desconocida"}),
)
res = aplicar_programa(
    g,
    [
        {"v": "poner_en_castillo",
         "params": {"carta": objetivo.uid, "posicion": "fondo"}},
        {"v": "poner_en_castillo",
         "params": {"carta": despues.uid, "posicion": "tope"}},
    ],
    0,
)
chk("error en salida se propaga sin revertir (ECL-017 Q1: el paso posterior ya corrió)",
    res.get("abortar") and res.get("errores")
    and objetivo in g.st.jugadores[0].castillo
    and despues in g.st.jugadores[0].castillo)


# La derrota durante una salida no revierte los movimientos del programa, que
# ya terminó (ECL-017 Q1: las salidas se declaran al final del programa).
g = nueva()
objetivo = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
ultima = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.CASTILLO)
despues = instancia(g, def_tipo(CardType.TOTEM), 0, Zone.MANO)
g.registro.registrar(
    objetivo.uid,
    Disparador("salida", "derrota_al_salir", ["robar"], params={"n": 99}),
)
res = aplicar_programa(
    g,
    [
        {"v": "poner_en_castillo",
         "params": {"carta": objetivo.uid, "posicion": "tope"}},
        {"v": "poner_en_castillo",
         "params": {"carta": despues.uid, "posicion": "tope"}},
    ],
    0,
)
chk("derrota en salida no revierte los movimientos ya hechos por el programa",
    g.st.ganador == 1
    and len([e for e in g.st.log.of_type("mover")
             if e.datos.get("a") == Zone.CASTILLO.value]) >= 2)


# El uso posicional no cambia el barajado requerido por las rutas históricas
# que siguen usando directamente la primitiva con su valor por defecto.
g = nueva()
for _ in range(5):
    instancia(g, def_tipo(CardType.ALIADO), 0, Zone.CASTILLO)
c = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
rng_antes = g.rng.getstate()
g.st.mover(c, Zone.CASTILLO, index="fondo", razon="barajar_compatibilidad")
chk("GameState.mover conserva el barajado automático de Barajar",
    g.st.log.of_type("barajar_castillo") and g.rng.getstate() != rng_antes)


# El adaptador histórico sigue resolviendo una única posibilidad sin RNG, pero
# n múltiple queda fuera de esta primera etapa.
g = nueva()
unica = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.MANO)
rng_antes = g.rng.getstate()
res = aplicar(g, ["mover_castillo"], 0, n=1, extremo="fondo")
chk("alias histórico compatible cuando la candidata es única",
    res["errores"] == {} and unica in g.st.jugadores[0].castillo
    and g.rng.getstate() == rng_antes)
g = nueva()
dos = [instancia(g, def_tipo(CardType.ALIADO), 0, Zone.MANO)
       for _ in range(2)]
antes = snapshot(g)
res = aplicar(g, ["mover_castillo"], 0, n=2, extremo="fondo")
chk("alias histórico rechaza cantidad múltiple sin selección general",
    res["abortar"] and res["errores"]
    and snapshot(g) == antes and all(c in g.st.jugadores[0].mano for c in dos))


# La ruta posicional suprime el barajado sin cambiar el contrato global de la
# primitiva, que sigue mezclando cuando se usa para Barajar.
g = nueva()
viejas = [instancia(g, def_tipo(CardType.ALIADO), 0, Zone.CASTILLO)
          for _ in range(4)]
c = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
rng_antes = g.rng.getstate()
resultado = poner_en_castillo(g, 0, c.uid, "tope")
chk("poner desde juego al tope conserva el resto y no consume RNG",
    resultado["estado"] == "resuelto"
    and list(g.st.jugadores[0].castillo) == [c, *viejas]
    and not g.st.log.of_type("barajar_castillo")
    and g.rng.getstate() == rng_antes,
    f"eventos={[e.tipo for e in g.st.log.events]}")


# Reproducción previa al arreglo: el arrastre común siempre pone el Arma al
# fondo aunque el portador se haya enviado al tope.
g = nueva()
existente = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.CASTILLO)
portador = instancia(g, def_tipo(CardType.ALIADO), 0, Zone.LINEA_DEFENSA)
arma = instancia(g, def_tipo(CardType.ARMA), 0, Zone.LINEA_DEFENSA)
portador.armas.append(arma.uid)
resultado = poner_en_castillo(g, 0, portador.uid, "tope")
chk("mismo dueño puede elegir el orden privado del bloque",
    resultado["estado"] == "pendiente_orden" and len(g.elecciones) == 1
    and g.elecciones[0].privada
    and portador.zona is Zone.LINEA_DEFENSA
    and arma.zona is Zone.LINEA_DEFENSA)
g.aplicar(Action.elegir_orden(arma.uid))
g.aplicar(Action.elegir_orden(portador.uid))
chk("Arma y portador llegan al mismo extremo en el orden elegido",
    list(g.st.jugadores[0].castillo) == [arma, portador, existente],
    f"castillo={[c.uid for c in g.st.jugadores[0].castillo]}")


# Reproducción previa al arreglo: la ruta histórica elige silenciosamente una
# carta de entre varias mediante RNG.
g = nueva()
mano = [instancia(g, def_tipo(CardType.ALIADO), 0, Zone.MANO) for _ in range(2)]
rng_antes = g.rng.getstate()
error = None
try:
    mover_a_castillo(g, 0, n=1, extremo="fondo")
except (TypeError, ValueError, RuntimeError, ErrorDeEfecto) as exc:
    error = exc
chk("ruta histórica no sustituye una selección ambigua por azar",
    error is not None and all(c in g.st.jugadores[0].mano for c in mano)
    and g.rng.getstate() == rng_antes,
    f"error={error!r}, mano={[c.uid for c in g.st.jugadores[0].mano]}")


print(f"\nResumen: {TOTAL - len(FALLOS)}/{TOTAL} verificaciones pasaron")
if FALLOS:
    print("\nFALLOS:")
    for f in FALLOS:
        print(f" - {f}")
    raise SystemExit(1)
