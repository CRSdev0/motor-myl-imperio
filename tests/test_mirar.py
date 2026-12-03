"""Pruebas de Mirar privado, orden del Castillo y suspensión del programa."""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo
from myl.engine import Action, CardDb, Game, GameError, Zone
from myl.engine.actions import ActionType
from myl.engine.cards import CardInst
from myl.engine.efectos import EFECTOS, aplicar, aplicar_programa, mirar
from myl.engine.state import ErrorDeInvariante
from myl.engine.triggers import Disparador

DB = CardDb.load()
TOTAL = 0
FALLOS: list[str] = []


def chk(desc: str, ok: bool, extra: str = "") -> None:
    global TOTAL
    TOTAL += 1
    if not ok:
        FALLOS.append(f"{desc} [{extra}]")
        print(f"  [FALLA] {desc} [{extra}]")


def hdr(t: str) -> None:
    print(f"\n{t}")


def por_numero(n: str | int):
    clave = str(n).zfill(3)
    return next(c for c in DB.all() if c.numero == clave)


def nueva(seed: int = 431) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB,
        seed=seed * 13,
        nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    for p in g.state.jugadores:
        for zona in Zone:
            p.zona(zona).clear()
    g.elecciones.clear()
    g.state.log.clear()
    return g


def poner(g: Game, jugador: int, numero: str | int, zona: Zone) -> CardInst:
    d = por_numero(numero)
    c = CardInst(
        uid=g.state.nuevo_uid(),
        def_id=d.id,
        owner=jugador,
        controller=jugador if zona.en_juego else None,
        zona=zona,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(c)
    return c


def resolver_orden(g: Game, orden: list[CardInst], jugador: int = 0) -> None:
    for carta in orden:
        g.aplicar(Action.elegir_orden(carta.uid))


def serial(eventos) -> str:
    return json.dumps(eventos, ensure_ascii=False)


hdr("M1  Mirar el Castillo y devolver las cartas en orden elegido")
g = nueva()
a = poner(g, 0, 53, Zone.CASTILLO)
b = poner(g, 0, 234, Zone.CASTILLO)
no_mirada = poner(g, 0, 56, Zone.CASTILLO)
otra_no_mirada = poner(g, 0, 277, Zone.CASTILLO)
a.habilidades_usadas["prueba"] = (3, Zone.CASTILLO.value)
antes_rng = g.rng.getstate()
r = mirar(g, 0, n=2)
chk("Mirar entrega identidades al controlador vía eventos privados",
    [e.datos.get("uid") for e in g.log.of_type("mirar_carta")] == [a.uid, b.uid]
    and all(e.destinatarios_privados == (0,)
            for e in g.log.of_type("mirar_carta")))
chk("Mirar abre una elección de orden, sin retirar cartas", r["orden_pendiente"]
    and len(g.elecciones) == 1
    and list(g.state.jugadores[0].castillo) == [a, b, no_mirada, otra_no_mirada])
chk("la elección es del jugador autorizado; el rival no recibe acciones",
    g.acciones_legales(0) == [Action.elegir_orden(a.uid), Action.elegir_orden(b.uid)]
    and g.acciones_legales(1) == [] and not g.elecciones_para(1)
    and len(g.elecciones_para(0)) == 1)
chk("no enumera permutaciones: ofrece solo la siguiente carta",
    len(g.acciones_legales(0)) == 2 and all(
        x.tipo is ActionType.ELEGIR_ORDEN for x in g.acciones_legales(0)))
g.aplicar(Action.elegir_orden(b.uid))
chk("la elección sucesiva no reordena prematuramente el Castillo",
    list(g.state.jugadores[0].castillo) == [a, b, no_mirada, otra_no_mirada]
    and len(g.acciones_legales(0)) == 1)
g.aplicar(Action.elegir_orden(a.uid))
chk("el primer UID elegido queda arriba y será el próximo robo",
    list(g.state.jugadores[0].castillo) == [b, a, no_mirada, otra_no_mirada])
chk("las cartas no miradas conservan su orden relativo",
    list(g.state.jugadores[0].castillo)[2:] == [no_mirada, otra_no_mirada])
chk("la reordenación conserva zonas, dueño, controlador y estado de copia",
    all(c.zona is Zone.CASTILLO and c.owner == 0 and c.controller is None
        for c in (a, b, no_mirada, otra_no_mirada))
    and a.habilidades_usadas == {"prueba": (3, Zone.CASTILLO.value)})
chk("no se registran movimientos ni se consume RNG",
    not g.log.of_type("mover", "barajar_castillo") and g.rng.getstate() == antes_rng)

top_robo = g.state.robar(0, 1, g.rng)[0]
chk("el siguiente robo corresponde a la primera carta del orden elegido",
    top_robo is b)

privado_p0 = serial(g.eventos_para(0))
privado_p1 = serial(g.eventos_para(1))
vista_publica = serial(g.eventos_publicos())
chk("el controlador ve nombre, UID, atributos y el orden privado",
    por_numero(53).nombre in privado_p0 and str(a.uid) in privado_p0
    and '"tipo_carta": "Aliado"' in privado_p0 and '"orden": [' in privado_p0)
chk("el rival y el público no reciben cartas miradas, selecciones ni orden",
    all(x not in privado_p1 and x not in vista_publica for x in
        (por_numero(53).nombre, por_numero(234).nombre,
         str(a.uid), str(b.uid)))
    and "mirar_carta" not in privado_p1 and "mirar_orden" not in vista_publica
    and "eleccion_resuelta" not in vista_publica)
chk("las exportaciones de log aplican las mismas vistas filtradas",
    json.loads(g.log.to_json_publico()) == g.eventos_publicos()
    and json.loads(g.log.to_json_para(1)) == g.eventos_para(1)
    and por_numero(53).nombre not in g.log.render_publico())
chk("robar conserva el UID en la traza interna pero no lo expone en vistas",
    any(e.tipo == "robar" and top_robo.uid in e.datos.get("cartas", [])
        for e in g.log)
    and '"cartas": [' not in vista_publica
    and str(top_robo.uid) not in vista_publica)
chk("los eventos de elección y resolución quedan para el controlador",
    any(e.get("tipo") == "eleccion_resuelta"
        for e in g.eventos_para(0))
    and not any(e.get("tipo") == "eleccion_resuelta"
                for e in g.eventos_publicos()))


hdr("M2  El programa espera el orden antes de continuar y Robar")
g = nueva(433)
primera = poner(g, 0, 53, Zone.CASTILLO)
segunda = poner(g, 0, 234, Zone.CASTILLO)
resto = poner(g, 0, 56, Zone.CASTILLO)
mano_antes = len(g.state.jugadores[0].mano)
programa = [
    {"v": "mirar", "n": 2},
    {"v": "robar", "n": 1},
]
r = aplicar_programa(g, programa, 0)
chk("el intérprete ejecuta el verbo y suspende el resto",
    "mirar" in EFECTOS and len(g.elecciones) == 1 and r["pendientes"])
g.aplicar(Action.elegir_orden(segunda.uid))
chk("una elección parcial no ejecuta Robar",
    len(g.state.jugadores[0].mano) == mano_antes and len(g.elecciones) == 1)
g.aplicar(Action.elegir_orden(primera.uid))
chk("al terminar el orden, se reanuda el programa y roba lo elegido primero",
    len(g.elecciones) == 0 and len(g.state.jugadores[0].mano) == mano_antes + 1
    and g.state.jugadores[0].mano[-1] is segunda and resto.zona is Zone.CASTILLO)
chk("el intérprete del programa no duplica el verbo posterior",
    len(g.log.of_type("robar")) == 1)
chk("la carta que queda debajo conserva posición y no se baraja",
    list(g.state.jugadores[0].castillo) == [primera, resto]
    and not g.log.of_type("barajar_castillo"))
vista = serial(g.eventos_publicos())
chk("la reanudación no publica el UID robado ni la orden privada",
    str(primera.uid) not in vista and str(segunda.uid) not in vista
    and "mirar_orden" not in vista and "mirar_carta" not in vista)


hdr("M2L  aplicar suspende la lista de verbos y reanuda una sola vez")
g = nueva(435)
lista_castillo = [poner(g, 0, x, Zone.CASTILLO) for x in (53, 234, 56)]
mano_antes = len(g.state.jugadores[0].mano)
r = aplicar(g, ["mirar", "robar"], 0, n=2)
chk("la lista directa abre Mirar y no roba antes de elegir",
    len(g.elecciones) == 1 and r["pendientes"]
    and len(g.state.jugadores[0].mano) == mano_antes)
g.aplicar(Action.elegir_orden(lista_castillo[1].uid))
chk("una elección parcial no ejecuta el verbo siguiente",
    len(g.elecciones) == 1 and len(g.state.jugadores[0].mano) == mano_antes)
try:
    g.aplicar(Action.elegir_orden(lista_castillo[0].uid))
    reordenamiento_rechazado = False
except ErrorDeInvariante:
    reordenamiento_rechazado = True
chk("el orden elegido se completa antes del robo",
    not reordenamiento_rechazado and not g.elecciones
    and len(g.state.jugadores[0].mano) == mano_antes + 2
    and g.state.jugadores[0].mano[-2:] == [lista_castillo[1], lista_castillo[0]])
chk("la continuación de la lista directa roba exactamente una vez",
    len(g.log.of_type("robar")) == 1)


hdr("M2T  un disparador registrado usa la suspensión de la lista")
g = nueva(437)
disparador_real = poner(g, 0, 53, Zone.LINEA_DEFENSA)
trigger_castillo = [poner(g, 0, x, Zone.CASTILLO) for x in (53, 234, 56)]
g.registro.registrar(disparador_real.uid, Disparador(
    "etb", "prueba:mirar-y-robar", ["mirar", "robar"], {"n": 2}
))
mano_antes = len(g.state.jugadores[0].mano)
resultado_trigger = g.disparar_etb(disparador_real)
chk("el disparador real deja pendiente la elección de Mirar",
    len(g.elecciones) == 1 and resultado_trigger["disparadores"]
    and len(g.state.jugadores[0].mano) == mano_antes)
g.aplicar(Action.elegir_orden(trigger_castillo[1].uid))
chk("el disparador no continúa con una elección parcial",
    len(g.elecciones) == 1 and len(g.state.jugadores[0].mano) == mano_antes)
try:
    g.aplicar(Action.elegir_orden(trigger_castillo[0].uid))
    trigger_reordenamiento_rechazado = False
except ErrorDeInvariante:
    trigger_reordenamiento_rechazado = True
chk("el disparador reanuda y roba después del orden, una sola vez",
    not trigger_reordenamiento_rechazado and len(g.elecciones) == 0
    and len(g.state.jugadores[0].mano) == mano_antes + 2
    and g.state.jugadores[0].mano[-2:] == [trigger_castillo[1], trigger_castillo[0]]
    and len(g.log.of_type("robar")) == 1)


hdr("M2N  una continuación puede abrir una segunda elección")
g = nueva(438)
nested_castillo = [poner(g, 0, 53, Zone.CASTILLO) for _ in range(4)]
mano_antes = len(g.state.jugadores[0].mano)
r = aplicar(g, ["mirar", "buscar", "robar"], 0,
            n=2, filtro="aliado")
chk("la primera elección detiene toda la lista",
    len(g.elecciones) == 1 and len(g.state.jugadores[0].mano) == mano_antes)
g.aplicar(Action.elegir_orden(nested_castillo[1].uid))
try:
    g.aplicar(Action.elegir_orden(nested_castillo[0].uid))
    nested_reordenamiento_rechazado = False
except ErrorDeInvariante:
    nested_reordenamiento_rechazado = True
chk("al resolver Mirar, Buscar abre y conserva su propia elección",
    not nested_reordenamiento_rechazado and len(g.elecciones) == 1
    and g.elecciones[0].clave.startswith("buscar:")
    and len(g.state.jugadores[0].mano) == mano_antes)
if g.elecciones and g.elecciones[0].clave.startswith("buscar:"):
    elegibles_busqueda = list(g.elecciones[0].candidatos[:2])
    g.aplicar(Action.elegir_cartas(elegibles_busqueda))
chk("la segunda elección termina Buscar y luego continúa Robar una vez",
    not g.elecciones and len(g.state.jugadores[0].mano) == mano_antes + 4
    and len(g.log.of_type("robar")) == 1)


hdr("M8  las vistas del log copian los datos mutables anidados")
g = nueva(469)
priv = g.log.add_privado(
    "mirar_orden", 0, destinatarios=(0,), orden=[101, 102],
    detalle={"anidado": {"ids": [201, 202]}},
)
pub = g.log.add("evento_publico_prueba", 0,
                detalle={"anidado": {"etiquetas": ["a", "b"]}})
vista_p0 = g.eventos_para(0)
vista_p0_otra = g.eventos_para(0)
vista_p1 = g.eventos_para(1)
vista_publica = g.eventos_publicos()
vista_publica_otra = g.eventos_publicos()
export_p0 = json.loads(g.log.to_json_para(0))
export_publica = json.loads(g.log.to_json_publico())
priv_vista = next(e for e in vista_p0 if e["tipo"] == "mirar_orden")
pub_vista = next(e for e in vista_publica if e["tipo"] == "evento_publico_prueba")
priv_vista["orden"].reverse()
priv_vista["detalle"]["anidado"]["ids"].append(999)
pub_vista["detalle"]["anidado"]["etiquetas"].reverse()
chk("editar listas y diccionarios de una vista no modifica el registro crudo",
    priv.datos["orden"] == [101, 102]
    and priv.datos["detalle"] == {"anidado": {"ids": [201, 202]}}
    and pub.datos["detalle"] == {"anidado": {"etiquetas": ["a", "b"]}})
chk("las vistas separadas no comparten contenedores mutables",
    next(e for e in vista_p0_otra if e["tipo"] == "mirar_orden")["orden"] == [101, 102]
    and next(e for e in vista_p0_otra if e["tipo"] == "mirar_orden")["detalle"]
        == {"anidado": {"ids": [201, 202]}}
    and next(e for e in vista_publica_otra
             if e["tipo"] == "evento_publico_prueba")["detalle"]
        == {"anidado": {"etiquetas": ["a", "b"]}})
chk("las vistas no autorizadas siguen ocultando identidad y orden privados",
    all(e["tipo"] != "mirar_orden" for e in vista_p1 + vista_publica)
    and "orden" not in json.dumps(vista_p1, ensure_ascii=False)
    and "101" not in json.dumps(vista_publica, ensure_ascii=False))
chk("las exportaciones filtradas conservan sus datos originales",
    next(e for e in export_p0 if e["tipo"] == "mirar_orden")["orden"] == [101, 102]
    and next(e for e in export_publica
             if e["tipo"] == "evento_publico_prueba")["detalle"]
        == {"anidado": {"etiquetas": ["a", "b"]}})


hdr("M3  Cantidad cero, mazo corto y Castillo rival")
g = nueva(439)
cero = poner(g, 0, 53, Zone.CASTILLO)
rng_antes = g.rng.getstate()
r = mirar(g, 0, n=0)
chk("N=0 no mira, no mueve, no elige ni baraja",
    r["cantidad"] == 0 and not r["orden_pendiente"] and not g.elecciones
    and cero.zona is Zone.CASTILLO and not g.log.of_type("mirar_carta", "mover", "barajar_castillo")
    and g.rng.getstate() == rng_antes)

g = nueva(443)
cortas = [poner(g, 0, x, Zone.CASTILLO) for x in (53, 234, 56)]
mirar(g, 0, n=9)
chk("si N supera el tamaño, se miran solo las disponibles",
    [e.datos["uid"] for e in g.log.of_type("mirar_carta")] == [c.uid for c in cortas])
resolver_orden(g, [cortas[2], cortas[0], cortas[1]])
chk("el mazo corto mantiene exactamente sus cartas y no mezcla",
    list(g.state.jugadores[0].castillo) == [cortas[2], cortas[0], cortas[1]]
    and not g.log.of_type("mover", "barajar_castillo"))

g = nueva(449)
propia = poner(g, 0, 53, Zone.CASTILLO)
rival1 = poner(g, 1, 234, Zone.CASTILLO)
rival2 = poner(g, 1, 56, Zone.CASTILLO)
mirar(g, 0, n=2, de="rival")
resolver_orden(g, [rival2, rival1])
chk("Mirar Castillo rival devuelve las cartas a ese mismo Castillo",
    list(g.state.jugadores[1].castillo) == [rival2, rival1]
    and list(g.state.jugadores[0].castillo) == [propia]
    and all(c.owner == 1 and c.zona is Zone.CASTILLO
            for c in (rival1, rival2)))
chk("el jugador rival no ve las identidades privadas que miró P0",
    por_numero(234).nombre not in serial(g.eventos_para(1))
    and por_numero(56).nombre not in serial(g.eventos_publicos()))


hdr("M4  Mirar la Mano rival no la mueve ni la muestra")
g = nueva(457)
mano = [poner(g, 1, 234, Zone.MANO), poner(g, 1, 53, Zone.MANO)]
castillo_antes = list(g.state.jugadores[1].castillo)
r = mirar(g, 0, zona="mano", de="rival", todas=True)
chk("se miran todas las cartas de la mano rival sin abrir elección",
    r["cantidad"] == len(mano) and not g.elecciones)
chk("la mano y el Castillo permanecen sin cambios",
    g.state.jugadores[1].mano == mano
    and list(g.state.jugadores[1].castillo) == castillo_antes
    and all(c.zona is Zone.MANO for c in mano))
chk("Mirar Mano no crea Mostrar, movimiento ni barajado",
    not g.log.of_type("mostrar_carta", "mover", "barajar_castillo"))
chk("solo P0 accede a nombres y UID de la Mano mirada",
    all(por_numero(n).nombre in serial(g.eventos_para(0)) for n in (234, 53))
    and all(por_numero(n).nombre not in serial(g.eventos_para(1))
            and por_numero(n).nombre not in serial(g.eventos_publicos())
            for n in (234, 53)))


hdr("M5  UID inválido o duplicado se rechaza antes de alterar el estado")
g = nueva(461)
x = poner(g, 0, 53, Zone.CASTILLO)
y = poner(g, 0, 234, Zone.CASTILLO)
mirar(g, 0, n=2)
pend = g.elecciones[0]
mazo_antes = list(g.state.jugadores[0].castillo)
log_antes = len(g.log)
contexto_mirar = g.state._capturar_contexto_mirar_castillo(
    0, 0, (x, y),
)
try:
    g.aplicar(Action.elegir_orden(999999))
    invalida_rechazada = False
except GameError:
    invalida_rechazada = True
chk("se rechaza una carta ajena a la elección sin cambiar estado ni log",
    invalida_rechazada and list(g.state.jugadores[0].castillo) == mazo_antes
    and pend.eleccion_uids == () and len(g.log) == log_antes)
for orden_invalido in ((x.uid,), (x.uid, x.uid), (x.uid, 999999)):
    try:
        g.state.reordenar_tope_castillo(
            contexto_mirar, orden_invalido, jugador=0
        )
        rechazo_atomo = False
    except ErrorDeInvariante:
        rechazo_atomo = True
    chk("la API atómica rechaza omisión, duplicado o carta ajena sin mutar",
        rechazo_atomo and list(g.state.jugadores[0].castillo) == mazo_antes
        and len(g.log) == log_antes,
        str(orden_invalido))
g.aplicar(Action.elegir_orden(x.uid))
log_antes = len(g.log)
try:
    g.aplicar(Action.elegir_orden(x.uid))
    duplicada_rechazada = False
except GameError:
    duplicada_rechazada = True
chk("se rechaza duplicar un UID antes de cambiar prefijo, orden o log",
    duplicada_rechazada and list(g.state.jugadores[0].castillo) == mazo_antes
    and pend.eleccion_uids == (x.uid,) and len(g.log) == log_antes)
g.aplicar(Action.elegir_orden(y.uid))


hdr("M6  Reordenar no pierde, duplica ni cambia control o dueño")
g = nueva(467)
cartas = [poner(g, 0, x, Zone.CASTILLO) for x in (53, 234, 56)]
for j, n in ((1, 227), (1, 163)):
    cartas.append(poner(g, j, n, Zone.MANO))
cartas[0].habilidades_usadas["persistente"] = (1, "prueba")
antes = {
    c.uid: (c, c.owner, c.controller, c.zona, dict(c.habilidades_usadas))
    for c in cartas
}
mirar(g, 0, n=2)
resolver_orden(g, [cartas[1], cartas[0]])
actuales = [c for p in g.state.jugadores for c in p.todas()]
chk("todas las cartas físicas siguen presentes exactamente una vez",
    len(actuales) == len(cartas)
    and len({c.uid for c in actuales}) == len(cartas)
    and {c.uid for c in actuales} == set(antes))
chk("dueño, controlador, zona e historial de copia no cambian por ordenar",
    all((c, c.owner, c.controller, c.zona, dict(c.habilidades_usadas)) == estado
        for uid, estado in antes.items()
        for c in [next(x for x in actuales if x.uid == uid)])
    and not g.log.of_type("mover", "barajar_castillo"))


hdr("M7  EFECTOS registra Mirar y #025 usa su operación genérica")
chk("el registro EFECTOS apunta al verbo genérico", EFECTOS.get("mirar") is mirar)
from myl.engine.catalogo import cargar_catalogo
_programas = cargar_catalogo()["cartas"]
chk("#025 declara el ETB real de Mirar con destinos", 
    "0025" in _programas
    and _programas["0025"]["programa"][0]["evento"] == "etb"
    and _programas["0025"]["programa"][0]["pasos"][0]["v"] == "mirar")


hdr("M8  destinos Mano/Cementerio/Fondo conservan sus reglas de privacidad")
g = nueva(479)
al_cementerio = poner(g, 0, 53, Zone.CASTILLO)
resto = poner(g, 0, 234, Zone.CASTILLO)
mirar(g, 0, n=1, destinos=["cementerio"])
mov = next(e for e in g.log.of_type("mover")
           if e.datos.get("carta") == al_cementerio.uid)
chk("el destino Cementerio publica UID, nombre e identidad_publica",
    al_cementerio in g.state.jugadores[0].cementerio
    and mov.datos.get("a") == Zone.CEMENTERIO.value
    and mov.datos.get("nombre") == por_numero(53).nombre
    and mov.datos.get("identidad_publica") is True)
chk("la identidad mirada sigue privada antes del movimiento abierto",
    not any(e["tipo"].startswith("mirar_") for e in g.eventos_publicos())
    and any(e["tipo"] == "mirar_carta" for e in g.eventos_para(0)))

g = nueva(487)
a_mano = poner(g, 0, 234, Zone.CASTILLO)
mirar(g, 0, n=1, destinos=["mano"])
chk("el movimiento a Mano solo entrega UID e identidad al controlador",
    a_mano in g.state.jugadores[0].mano
    and str(a_mano.uid) not in serial(g.eventos_publicos())
    and por_numero(234).nombre not in serial(g.eventos_para(1))
    and any(e.get("uid") == a_mano.uid for e in g.eventos_para(0)))

g = nueva(491)
arriba, fondo, sufijo = [poner(g, 0, n, Zone.CASTILLO)
                         for n in (56, 277, 64)]
mirar(g, 0, n=2, destinos=["fondo"])
g.aplicar(Action.elegir_cartas([fondo.uid]))
chk("Fondo se reordena in situ, sin mover ni revelar identidades",
    list(g.state.jugadores[0].castillo) == [arriba, sufijo, fondo]
    and not g.log.of_type("mover", "barajar_castillo")
    and not any(e["tipo"].startswith("mirar_")
                for e in g.eventos_publicos()))

chk("los textos de #075 y #230 requieren el destino Cementerio",
    "cementerio" in por_numero(75).habilidad.lower()
    and "cementerio" in por_numero(230).habilidad.lower())


hdr("M9  Terminal P-12 bloquea Mirar zonas propias del controlador")
g = nueva(499)
terminal = poner(g, 0, 262, Zone.RESERVA_ORO)
protegida_castillo = poner(g, 0, 53, Zone.CASTILLO)
protegida_mano = poner(g, 0, 234, Zone.MANO)
propia_p1 = poner(g, 1, 163, Zone.CASTILLO)
tp_antes = g.state.tp
r = aplicar_programa(g, [
    {"v": "mirar", "params": {"n": 1, "de": "rival"}},
    {"v": "robar", "params": {"n": 1}},
], 1)
r_mano = mirar(g, 1, zona="mano", de="rival", todas=True)
chk("Terminal activa la restricción desde su Reserva",
    bool(g.restricciones_declaradas.get(terminal.def_id)))
chk("P1 no mira el Castillo de P0 y el programa no ejecuta el paso siguiente",
    r.get("abortar") is True and protegida_castillo.zona is Zone.CASTILLO
    and propia_p1.zona is Zone.CASTILLO)
chk("P1 tampoco recibe identidades de la Mano de P0 ni elecciones pendientes",
    r_mano.get("bloqueado") is True and not g.log.of_type("mirar_carta")
    and not g.elecciones and g.state.tp is tp_antes
    and len(g.log.of_type("mirar_bloqueado")) == 2
    and por_numero(53).nombre not in serial(g.eventos_para(1))
    and por_numero(234).nombre not in serial(g.eventos_para(1)))

print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for fallo in FALLOS:
        print(f"  - {fallo}")
    raise SystemExit(1)
print("OK: Mirar privado, secuencial, ordenado y sin barajar")
