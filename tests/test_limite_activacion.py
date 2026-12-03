"""El limite de "una vez por turno", verificado contra el DAR antes de usarlo.

Este archivo existe porque la regla se entendio mal una vez. El DAR 8 Glosario
"Copia" (tercer punto) dice, literal:

    "Cuando una carta entra o sale del juego, para disparar las habilidades de
     entrada o salida se consideran las caracteristicas que tenia la carta en su
     zona de origen. Sin embargo, **al cambiar de zona se considera una copia
     distinta por lo que podria volver a utilizar una habilidad que ya utilizo
     ese mismo turno**."

La primera lectura fue "el limite es global por jugador" y la segunda fue "la
cita no existe". Las dos eran falsas: el limite lo lleva la INSTANCIA y se
reinicia al cambiar de zona. Estas pruebas fijan el comportamiento correcto para
que la ambiguedad no vuelva a colarse.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402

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


def nueva(seed: int = 41) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"), construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB,
        seed=seed * 3,
        nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def carta_real(g: Game, jug: int) -> CardInst:
    """Una carta real del mazo del jugador, colocada donde le digamos."""
    p = g.st.jugadores[jug]
    return p.castillo[0]


K = "habilidad_de_prueba"

# ------------------------------------------------------------------
hdr("L1  El limite lo lleva la INSTANCIA, no el jugador")
g = nueva()
p = g.st.jugadores[g.st.turno_de]
c = carta_real(g, g.st.turno_de)
g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")
chk("la carta empieza sin habilidades usadas", not c.habilidades_usadas, str(c.habilidades_usadas))
puede, _ = g.puede_activar_habilidad(c, K)
chk("primera vez: se puede activar", puede)
g.marcar_habilidad_usada(c, K)
puede, motivo = g.puede_activar_habilidad(c, K)
chk("segunda vez en la MISMA zona: no", not puede, motivo)
chk("y el motivo dice que ya se uso", "ya se utiliz" in motivo.lower(), motivo)
chk("el estado esta en la carta, no en el jugador",
    not hasattr(p, "habilidades_usadas") or K not in getattr(p, "habilidades_usadas", set()),
    "el jugador lleva el contador")

# ------------------------------------------------------------------
hdr("L2  Al cambiar de zona se REINICIA (DAR 8 'Copia', tercer punto)")
for zona_destino, etiqueta in [
    (Zone.MANO, "a la mano"),
    (Zone.CEMENTERIO, "al Cementerio"),
    (Zone.DESTIERRO, "al Destierro"),
    (Zone.CASTILLO, "al Castillo"),
]:
    g = nueva()
    c = carta_real(g, g.st.turno_de)
    g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")
    g.marcar_habilidad_usada(c, K)
    chk(f"usada en la Linea de Defensa ({etiqueta})",
        not g.puede_activar_habilidad(c, K)[0], "no deberia poder")
    g.st.mover(c, zona_destino, index=("fondo" if zona_destino is Zone.CASTILLO else None),
            razon="test")
    chk(f"al salir {etiqueta} el contador se reinicia", not c.habilidades_usadas, str(c.habilidades_usadas))

# volver a entrar: la regla completa dice que SI puede volver a usarla
g = nueva()
c = carta_real(g, g.st.turno_de)
g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")
g.marcar_habilidad_usada(c, K)
no_puede = not g.puede_activar_habilidad(c, K)[0]
g.st.mover(c, Zone.CEMENTERIO, razon="test")
g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")
puede, motivo = g.puede_activar_habilidad(c, K)
chk("sale y vuelve a entrar: la habilidad ES utilizable de nuevo", puede and no_puede, motivo)

# ------------------------------------------------------------------
hdr("L3  Salir del juego sin volver: ya no se puede activar (DAR 7.3)")
g = nueva()
c = carta_real(g, g.st.turno_de)
g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")
g.marcar_habilidad_usada(c, K)
g.st.mover(c, Zone.CEMENTERIO, razon="test")
puede, motivo = g.puede_activar_habilidad(c, K)
chk("en el Cementerio NO se activa (no esta en juego)", not puede, motivo)
chk("el motivo menciona la zona, no el limite de usos",
    "cementerio" in motivo.lower(), motivo)
# y sigue sin estar en juego aunque el contador este vacio
g = nueva()
c = carta_real(g, g.st.turno_de)
g.st.mover(c, Zone.CEMENTERIO, razon="test")
puede, motivo = g.puede_activar_habilidad(c, K)
chk("una carta que nunca estuvo en juego tampoco se activa", not puede, motivo)
for z, nombre in [(Zone.MANO, "la mano"), (Zone.CASTILLO, "el Castillo"), (Zone.DESTIERRO, "el Destierro")]:
    g = nueva()
    c = carta_real(g, g.st.turno_de)
    g.st.mover(c, z, razon="test")
    chk(f"tampoco se activa desde {nombre}", not g.puede_activar_habilidad(c, K)[0], nombre)
# las zonas de juego si permiten
for z, nombre in [(Zone.LINEA_DEFENSA, "Linea de Defensa"), (Zone.LINEA_APOYO, "Linea de Apoyo")]:
    g = nueva()
    c = carta_real(g, g.st.turno_de)
    g.st.mover(c, z, razon="test")
    chk(f"si se activa desde {nombre}", g.puede_activar_habilidad(c, K)[0], nombre)

# ------------------------------------------------------------------
hdr("L4  Habilidades DISTINTAS de la misma carta son independientes")
g = nueva()
c = carta_real(g, g.st.turno_de)
g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")
g.marcar_habilidad_usada(c, "A")
g.marcar_habilidad_usada(c, "B")
chk("A queda bloqueada", not g.puede_activar_habilidad(c, "A")[0], "A")
chk("B queda bloqueada", not g.puede_activar_habilidad(c, "B")[0], "B")
chk("una tercera habilidad sigue libre", g.puede_activar_habilidad(c, "C")[0], "C")
g.st.mover(c, Zone.CEMENTERIO, razon="test")
g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")
chk("al cambiar de zona se liberan TODAS, no solo la ultima",
    all(g.puede_activar_habilidad(c, k)[0] for k in "ABC"),
    str(sorted(c.habilidades_usadas)))

# ------------------------------------------------------------------
hdr("L5  Un 'no-movimiento' NO consume el limite")
g = nueva()
c = carta_real(g, g.st.turno_de)
g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")
g.marcar_habilidad_usada(c, K)
g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")  # mover a la misma zona
chk("mover a la MISMA zona conserva el contador (no se reinicia solo)",
    set(c.habilidades_usadas) == {K}, str(c.habilidades_usadas))
chk("y la habilidad sigue bloqueada", not g.puede_activar_habilidad(c, K)[0], "K")

# ------------------------------------------------------------------
hdr("L6  El reinicio pasa por g.st.mover y no se puede saltarse")
# La garantia de diseno: el reset vive en el unico punto por el que pasa todo
# cambio de zona. Si alguien mete un movimiento a una zona nueva por la lista,
# el contador se limpia igual. Se comprueba con las tres vias de movimiento que
# usa el motor hoy.
g = nueva()
p = g.st.jugadores[g.st.turno_de]
c = carta_real(g, g.st.turno_de)
g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")
g.marcar_habilidad_usada(c, K)
g.destruir(c, razon="test")
chk("via destruir(): el contador se limpio", not c.habilidades_usadas, str(c.habilidades_usadas))
chk("y la carta fue al Cementerio", c.zona is Zone.CEMENTERIO, c.zona.value)

g = nueva()
c = carta_real(g, g.st.turno_de)
g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")
g.marcar_habilidad_usada(c, K)
g.desterrar(c, razon="test")
chk("via desterrar(): el contador se limpio", not c.habilidades_usadas, str(c.habilidades_usadas))

g = nueva()
c = carta_real(g, g.st.turno_de)
g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")
g.marcar_habilidad_usada(c, K)
g.st.mover(c, Zone.LINEA_ATAQUE, razon="atacante")
chk("via Lnea de Ataque: el contador se limpio", not c.habilidades_usadas, str(c.habilidades_usadas))

# ------------------------------------------------------------------
hdr("L7  Cada instancia lleva su propio contador")
g = nueva()
p = g.st.jugadores[g.st.turno_de]
aliado = next((c for c in p.castillo if DB.get(c.def_id).tipo is CardType.ALIADO), None)
if aliado is not None:
    g.st.mover(aliado, Zone.LINEA_DEFENSA, razon="test")
    # segunda copia de la MISMA carta (dos copias en juego son copias distintas)
    copia = CardInst(
        uid=g.st.nuevo_uid(), def_id=aliado.def_id, owner=aliado.controller,
        controller=aliado.controller, zona=Zone.LINEA_DEFENSA, texto_flags=aliado.texto_flags,
    )
    p.linea_defensa.append(copia)
    g.marcar_habilidad_usada(aliado, K)
    chk("la primera copia esta bloqueada", not g.puede_activar_habilidad(aliado, K)[0], "1a")
    chk("la segunda copia de la MISMA carta esta libre",
        g.puede_activar_habilidad(copia, K)[0],
        "dos copias del mismo nombre son copias distintas")
    chk("y no comparten el conjunto de usadas",
        aliado.habilidades_usadas != copia.habilidades_usadas, "comparten estado")
else:
    print("  (sin Aliado en el Castillo, caso no ejercitado)")

# ------------------------------------------------------------------
hdr("L8  Se marca en la DECLARACION, no al resolver")
# Si se marcara al resolver, dos activaciones encadenadas en respuesta pasarian
# el limite. Se comprueba que marcar es idempotente dentro de la zona y que el
# estado no depende del orden de resolucion.
g = nueva()
c = carta_real(g, g.st.turno_de)
g.st.mover(c, Zone.LINEA_DEFENSA, raison="test") if False else g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")
g.marcar_habilidad_usada(c, K)
g.marcar_habilidad_usada(c, K)  # doble declaracion
chk("marcar dos veces no rompe nada", set(c.habilidades_usadas) == {K}, str(c.habilidades_usadas))
chk("sigue bloqueada", not g.puede_activar_habilidad(c, K)[0], "K")

# ------------------------------------------------------------------
hdr("L9  El limite es POR TURNO: al pasar el turno se libera")
# Este era el hueco que L8 dejo abierto. El texto de las cartas dice "una vez
# por turno", asi que guardar solo la zona no basta: una carta que se queda en
# la Linea de Defensa del turno 1 al 3 tendria que poder reactivarse en el 2.
g = nueva()
c = carta_real(g, g.st.turno_de)
g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")
g.marcar_habilidad_usada(c, K)
chk("en el turno actual, bloqueada", not g.puede_activar_habilidad(c, K)[0], "turno 1")
g.st.turno += 1
puede, motivo = g.puede_activar_habilidad(c, K)
chk("en el turno siguiente, liberada (misma zona)", puede, motivo)
g.marcar_habilidad_usada(c, K)
chk("al marcarla de nuevo en el turno 2, en el 2 esta bloqueada",
    not g.puede_activar_habilidad(c, K)[0], "turno 2")
g.st.turno += 1
chk("y en el turno 3 vuelve a liberarse: 'una vez por turno' se cumplio en el 2",
    g.puede_activar_habilidad(c, K)[0], "turno 3")
# y el ciclo largo
for t in range(3, 8):
    g.marcar_habilidad_usada(c, K)
    chk(f"turno {t}: bloqueada tras marcarla", not g.puede_activar_habilidad(c, K)[0], str(t))
    g.st.turno = t + 1
    chk(f"turno {t + 1}: liberada de nuevo", g.puede_activar_habilidad(c, K)[0], str(t + 1))

# ------------------------------------------------------------------
hdr("L10  Los DOS guards son independientes (turno Y zona)")
g = nueva()
c = carta_real(g, g.st.turno_de)
g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")
g.marcar_habilidad_usada(c, K)
# cambio de ZONA en el mismo turno -> liberada
g.st.mover(c, Zone.CEMENTERIO, razon="test")
g.st.mover(c, Zone.LINEA_DEFENSA, razon="test")
chk("cambio de zona en el MISMO turno libera la habilidad",
    g.puede_activar_habilidad(c, K)[0], "mismo turno")
g.marcar_habilidad_usada(c, K)
# cambio de TURNO en la misma zona -> liberada
g.st.turno += 1
chk("cambio de turno en la MISMA zona libera la habilidad",
    g.puede_activar_habilidad(c, K)[0], "misma zona")
# y con ninguno de los dos -> sigue bloqueada
g.marcar_habilidad_usada(c, K)
chk("sin cambiar turno ni zona, sigue bloqueada",
    not g.puede_activar_habilidad(c, K)[0], "sin cambios")

# ------------------------------------------------------------------
print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print("  - " + f)
    sys.exit(1)
print("OK: el limite por turno y por zona se comporta como dice el DAR")
