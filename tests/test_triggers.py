"""Test del esqueleto de disparos ETB (Fase 6b).

Que prueba y que NO prueba
--------------------------
Prueba que la MAQUINARIA funciona: el registro, el limite por instancia, el
orden de disparo, que las habilidades siguen a la carta cuando se va, y que un
disparador de una carta no se dispara con los datos de otra.

NO prueba que las cartas hagan lo que dicen. Eso todavia no existe: el JSON
tiene la CLASIFICACION (que verbos necesita cada carta) pero no el programa
ejecutable con sus parametros. Este archivo construye disparadores a mano para
poder probar la maquinaria sin depender de ese trabajo pendiente.

Cuando el JSON tenga los programas, este archivo se convierte en el test de que
la maquinaria ejecuta los programas correctos.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine.triggers import Disparador, Registro  # noqa: E402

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


def nueva(seed: int = 51) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"), construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB,
        seed=seed * 5,
        nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def una_aliada(g: Game, jug: int) -> CardInst:
    p = g.st.jugadores[jug]
    a = next((c for c in p.castillo if DB.get(c.def_id).tipo is CardType.ALIADO), None)
    if a is None:
        a = p.castillo[0]
    # No se quita del Castillo a mano: `mover` lo hace, y quitarlo antes dejaba la
    # carta declarando una zona en la que ya no estaba.
    g.st.mover(a, Zone.LINEA_DEFENSA, razon="test")
    a.turno_entrada_juego = g.st.turno
    return a


def n_cartas_zona(p, zona: Zone) -> int:
    return len(p.zona(zona))


# ------------------------------------------------------------------
hdr("T1  El registro indexa por carta y por clave")
r = Registro()
r.registrar(1, Disparador("etb", "etb:1", ["robar"]))
r.registrar(1, Disparador("activada", "1pt:1", ["barajar"]))
r.registrar(2, Disparador("etb", "etb:2", ["robar"]))
chk("dos cartas con disparadores", len(r) == 3, str(len(r)))
chk("la carta 1 tiene 2", len(r.de(1)) == 2, str(len(r.de(1))))
chk("la carta 2 tiene 1", len(r.de(2)) == 1, str(len(r.de(2))))
chk("una carta sin disparadores devuelve lista vacia", r.de(99) == [], str(r.de(99)))
r.quitar(1)
chk("tras quitar, la carta 1 no tiene nada", r.de(1) == [], str(r.de(1)))
chk("y la carta 2 no se vio afectada", len(r.de(2)) == 1, str(len(r.de(2))))

# ------------------------------------------------------------------
hdr("T2  Dos habilidades 'una vez por turno' de la MISMA carta son independientes")
g = nueva()
c = una_aliada(g, 0)
# se registra sobre la carta REAL, no sobre un uid inventado: si el registro
# y la carta no coinciden, el test pasa probando otra cosa.
g.registro.registrar(c.uid, Disparador("activada", "A", ["robar"]))
g.registro.registrar(c.uid, Disparador("activada", "B", ["robar"]))
for d in g.registro.de(c.uid):
    g.marcar_habilidad_usada(c, d.clave)
chk("se marcaron las dos", set(c.habilidades_usadas) == {"A", "B"}, str(c.habilidades_usadas))
puede_a, _ = g.puede_activar_habilidad(c, "A")
puede_b, _ = g.puede_activar_habilidad(c, "B")
chk("A bloqueada", not puede_a, "A")
chk("B bloqueada", not puede_b, "B")
chk("pero C (que no se ha usado) esta libre", g.puede_activar_habilidad(c, "C")[0], "C")
chk("las claves distintas no se pisan entre si",
    set(c.habilidades_usadas) == {"A", "B"}, str(c.habilidades_usadas))

# ------------------------------------------------------------------
hdr("T3  El ETB se dispara al jugar, y la mano crece")
g = nueva()
st = g.st
p = st.jugadores[st.turno_de]
# El pool conectado crece: se exige un Aliado SIN entrada, para que el unico
# disparador ETB sea el que registra el test (si no, `n_reg` no seria 0).
aliado = next((c for c in p.mano if DB.get(c.def_id).tipo is CardType.ALIADO
               and c.def_id not in g.habilidades), None)
if aliado is None:
    # El pool «sin entrada» puede agotarse al completar el catalogo: se usa un
    # Aliado real y se deja INERTE para que `registrar_habilidades_de` de 0.
    d_libre = next(x for x in DB.all() if x.tipo is CardType.ALIADO)
    g.habilidades[d_libre.id] = {"nombre": d_libre.nombre, "texto": ""}
    g.continuas_declaradas.pop(d_libre.id, None)
    g.restricciones_declaradas.pop(d_libre.id, None)
    aliado = CardInst(uid=st.nuevo_uid(), def_id=d_libre.id,
                      owner=st.turno_de, controller=st.turno_de,
                      zona=Zone.MANO)
    p.mano.append(aliado)
if aliado is not None:
    coste = DB.get(aliado.def_id).coste_oro
    p.reserva_oro.clear()
    for _ in range(coste):
        st.oro_de_prueba(st.turno_de)
    n_mano_antes = len(p.mano)
    n_castillo_antes = len(p.castillo)
    # disparador ETB de "robar 2" sobre esa carta concreta
    g.registro.registrar(aliado.uid, Disparador("etb", "etb:test", ["robar"], {"n": 2}))
    n_reg = g.registrar_habilidades_de(aliado)
    chk("el JSON aun no trae programas, asi que registrar_habilidades_de da 0", n_reg == 0, str(n_reg))
    st.tp = __import__("myl.engine.timing", fromlist=["TP"]).TP.VIGILIA_LIBRE
    g.aplicar(__import__("myl.engine", fromlist=["Action"]).Action.jugar(aliado.uid))
    # F4 D.RESP (#272 Sacrificio Solar): con respuestas de coste 0 en el pool la
    # ventana de Paso D se abre aunque no se juegue nada; hay que pasarla.
    while g.elecciones and g.elecciones[0].tipo.value == "respuesta":
        g.aplicar(__import__("myl.engine", fromlist=["Action"]).Action.no_responder())
    chk("la carta entro en juego", aliado.zona is Zone.LINEA_DEFENSA, aliado.zona.value)
    ev = [e for e in st.log.events if e.tipo == "etb_dispara"]
    chk("se logueo el disparo ETB", len(ev) == 1, f"{len(ev)} eventos")
    chk("el disparo nombra la habilidad", ev and ev[0].datos.get("habilidades") == ["etb:test"], str(ev[0].datos) if ev else "")
    # medicion real: la mano sube lo que se roba, menos la carta jugada
    esperado = n_mano_antes - 1 + 2
    chk("mano = antes - 1 (la jugada) + 2 (lo robado)", len(p.mano) == esperado,
        f"{n_mano_antes} -> {len(p.mano)}, esperado {esperado}")
    chk("el Castillo bajo en 1 (solo el robo de 2 cartas)", len(p.castillo) == n_castillo_antes - 2,
        f"{n_castillo_antes} -> {len(p.castillo)}")
else:
    print("  (sin Aliado en la mano, caso no ejercitado)")

# ------------------------------------------------------------------
hdr("T4  Un disparador NO sigue a la carta cuando sale del juego")
g = nueva()
c = una_aliada(g, 0)
g.registro.registrar(c.uid, Disparador("etb", "etb:x", ["robar"]))
chk("tiene disparador mientras esta en juego", len(g.registro.de(c.uid)) == 1, str(len(g.registro.de(c.uid))))
g.st.mover(c, Zone.CEMENTERIO, razon="test")   # sale de juego
g.registro.limpiar_zona(c)
chk("al salir de juego se olvida", len(g.registro.de(c.uid)) == 0, str(len(g.registro.de(c.uid))))
# y si vuelve a entrar, es copia distinta: se registra de nuevo
g.st.mover(c, Zone.LINEA_DEFENSA, raison="test") if False else g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")
g.registro.limpiar_zona(c)
chk("al volver a entrar, limpiar_zona ya no toca nada (esta en juego)",
    len(g.registro.de(c.uid)) == 0, str(len(g.registro.de(c.uid))))
n = g.registrar_habilidades_de(c)
chk("registrar_habilidades_de la vuelve a registrar (copia distinta)",
    len(g.registro.de(c.uid)) == n, f"{n} vs {len(g.registro.de(c.uid))}")

# ------------------------------------------------------------------
hdr("T5  El ETB no se dispara si la carta no tiene esa habilidad")
g = nueva()
c = una_aliada(g, 0)
n_mano = len(g.st.jugadores[0].mano)
res = g.disparar_etb(c)
chk("sin disparadores, disparar_etb no hace nada", res == {}, str(res))
chk("y no roba", len(g.st.jugadores[0].mano) == n_mano, str(n_mano))

# ------------------------------------------------------------------
hdr("T6  La red de seguridad limpia los disparadores de cartas fuera de juego")
g = nueva()
c = una_aliada(g, 0)
g.registro.registrar(c.uid, Disparador("etb", "etb:y", ["robar"]))
g.st.mover(c, Zone.CEMENTERIO, razon="test")  # movimiento directo, sin limpiar
chk("el disparador sobrevive al movimiento (a proposito)", len(g.registro.de(c.uid)) == 1, "")
quitados = g.registro.limpiar_no_en_juego(g)
chk("la red de seguridad lo recoge", quitados == 1, str(quitados))
chk("y el registro queda limpio", len(g.registro.de(c.uid)) == 0, str(len(g.registro.de(c.uid))))

# ------------------------------------------------------------------
hdr("T7  Los efectos declarados pero no implementados no rompen el efecto")
from myl.engine.efectos import EFECTOS, ErrorDeEfecto, aplicar  # noqa: E402

chk("robar esta implementado", "robar" in EFECTOS, str(sorted(EFECTOS)))
chk("barajar esta implementado", "barajar" in EFECTOS, str(sorted(EFECTOS)))
chk("botar esta implementado (28 cartas lo usan)", "botar" in EFECTOS, str(sorted(EFECTOS)))
chk("generar_oro esta implementado como Oro VIRTUAL, no como carta",
    "generar_oro" in EFECTOS, str(sorted(EFECTOS)))
chk("buscar esta implementado", "buscar" in EFECTOS, str(sorted(EFECTOS)))
g = nueva()
n_mano = len(g.st.jugadores[0].mano)
res = aplicar(g, ["robar", "verbo_inventado", "buscar"], 0, n=1, destino="mano")
chk("el implementado (robar) se ejecuto", bool(res["hecho"].get("robar")), str(res["hecho"]))
chk("el inventado queda anotado, no lanza", res["sin_implementar"] == ["verbo_inventado"], str(res["sin_implementar"]))
chk("buscar tambien se ejecuto", "buscar" in res["hecho"], str(res["hecho"]))
chk("ningun error exception", res["errores"] == {}, str(res["errores"]))
chk("el efecto NO se aborta por verbos que faltan (DAR Anexo 2)", len(res["hecho"]) == 2, str(res))

# ------------------------------------------------------------------
hdr("T8  Un parametro de mas para un verbo se IGNORA, no es error ni crash")
# Una carta con dos verbos tiene una sola lista de parametros, y cada verbo
# entiende un subconjunto. Antes de _params_para, pasar "destino" a "robar"
# producia TypeError y el efecto se perdia entero.
g = nueva()
n_mano = len(g.st.jugadores[0].mano)
res = aplicar(g, ["robar"], 0, n=1, destino="mano", filtro="Armas", lo_que_sea=99)
chk("robar se ejecuta igualmente", bool(res["hecho"].get("robar")), str(res))
chk("sin errores", res["errores"] == {}, str(res["errores"]))
chk("la mano subio 1", len(g.st.jugadores[0].mano) == n_mano + 1, str(len(g.st.jugadores[0].mano)))
chk("y el juego sigue vivo", g.st.ganador is None, str(g.st.ganador))
# y el filtro SÍ se aplica cuando el verbo lo entiende
g = nueva()
g.st.generar_oro_virtual(0, 3, filtro="Armas")
res = aplicar(g, ["generar_oro"], 0, n=1, destino="mano")
chk("generar_oro recibe su filtro aunque 'destino' no le sirva",
    g.st.jugadores[0].oro_virtual == 4, str(g.st.jugadores[0].oro_virtual))
chk("las restricciones de los creditos siguen independientes",
    g.st.jugadores[0].oro_virtual_filtro is None,
    str(g.st.jugadores[0].oro_virtual_filtro))
chk("el credito Armas conserva su disponibilidad",
    g.st.jugadores[0].oro_virtual_disponible("Armas") == 4,
    str(g.st.jugadores[0].oro_virtual_disponible("Armas")))
chk("la nueva generacion libre tambien queda disponible",
    g.st.jugadores[0].oro_virtual_disponible() == 1,
    str(g.st.jugadores[0].oro_virtual_disponible()))

# ------------------------------------------------------------------
print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print("  - " + f)
    sys.exit(1)
print("OK: la maquinaria de disparos funciona")
print()
print("PENDIENTE: el JSON aun no tiene los PROGRAMAS de las cartas (solo la")
print("clasificacion de verbos). Por eso registrar_habilidades_de devuelve 0")
print("para todas. Ese es el siguiente paso, y depende de resolver las dudas de")
print("reglas que estan en el prompt al especialista.")
