"""Plantilla reutilizable para probar cartas del catalogo, clausula por clausula.

Convencion de nombres (la lee ``tools/metricas_catalogo.py``): cada test de una
clausula de la carta #NNN se llama ``test_cNNN_<clausula>`` (p. ej.
``test_c150_modo_generar_oro``). Una carta con ``completo_carta: true`` debe
tener al menos un test por clausula declarada en su entrada.

Uso tipico:

    from plantilla_cartas import *      # tests/ esta en sys.path al ejecutarlo

    class TestCartaX(PlantillaCartas):
        def test_c150_algo(self):
            g = partida(1)
            c = colocar(g, 0, 150, Zone.MANO)
            jugar_desde_mano(g, c)       # paga el coste con Oro de prueba
            ...
            self.assertEqual(eventos(g, "etb_efecto")[0].datos["clave"], ...)

``partida`` monta una partida real (catalogo real cargado en ``g.habilidades``),
con el mulligan resuelto, todas las zonas vacias, turno del jugador 0 en
Vigilia Libre y semilla fija: dos ejecuciones con la misma semilla son iguales.
"""
from __future__ import annotations

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardInst, CardType, Game, Zone  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.catalogo import cargar_catalogo  # noqa: E402
from myl.engine.timing import TP  # noqa: E402

DB = CardDb.load()
F.construir_grupos(DB)
CATALOGO = cargar_catalogo()


def def_de(numero: int | str):
    """``CardDef`` por numero de carta (150, "150" o "0150")."""
    n = str(numero).lstrip("0")
    return next(d for d in DB.all() if d.numero.lstrip("0") == n)


def entrada_de(numero: int | str) -> dict:
    """Entrada del catalogo (fragmentos fusionados) de una carta."""
    n = str(numero).lstrip("0")
    return next(e for k, e in CATALOGO["cartas"].items() if k.lstrip("0") == n)


def partida(seed: int = 1) -> Game:
    """Partida real determinista, zonas vacias, turno de J0 en Vigilia Libre."""
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 19, nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    for p in g.state.jugadores:
        for z in Zone:
            p.zona(z).clear()
        p.ha_perdido = False
        p.oro_puesto_este_turno = False
        p.ha_hecho_accion_en_vigilia = False
        p.oro_virtual = 0
    g.elecciones.clear()
    g.state.log.clear()
    g.state.ganador = None
    g.state.turno_de = 0
    g.state.activo = 0
    g.state.inactivo = 1
    g.state.tp = TP.VIGILIA_LIBRE
    return g


def colocar(g: Game, jugador: int, numero: int | str, zona: Zone,
            *, controlador: int | None = None) -> CardInst:
    """Pone una copia fisica de la carta real en ``zona`` del jugador.

    ``numero=0`` es el CENTINELA de relleno inerte: elige una definicion de
    Aliado del pool de fixtures y la neutraliza en esta partida. Evita que un
    test use como relleno una carta con disparadas (p. ej. #158 Cush).
    """
    if numero in (0, -1, -2, -3, "0", "-1", "-2", "-3"):
        # Centinela de relleno inerte. 0 = cualquiera; -N = coste N (y sin
        # keywords impresas, para no colar Indestructible/Furia en la escena).
        n = int(numero)
        coste = None if n == 0 else -n
        cands = [
            x for x in candidatas_fixture(CardType.ALIADO, g=g)
            if x.texto_flags == 0
            and (coste is None or (x.coste_oro or 0) == coste)
        ]
        # Preferir una carta SIN programa ni activadas: neutralizarla no puede
        # romper otro test que juegue esa misma carta (p. ej. #003 Rafael).
        pref = [x for x in cands
                if not any((g.habilidades.get(x.id) or {}).get(k)
                           for k in ("programa", "activadas"))]
        d = (pref or cands)[0]
        neutralizar(g, d)
    else:
        d = def_de(numero)
    if controlador is None and zona.en_juego:
        controlador = jugador
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=controlador if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def _tiene_respuesta(entrada) -> bool:
    """La entrada declara una ventana de respuesta (activada, talisman o modo)."""
    if not isinstance(entrada, dict):
        return False
    for act in entrada.get("activadas") or ():
        if not isinstance(act, dict):
            continue
        if "respuesta" in act:
            return True
        if any(isinstance(o, dict) and "respuesta" in o
               for o in act.get("opciones") or ()):
            return True
    resolucion = entrada.get("resolucion_talisman")
    if isinstance(resolucion, dict) and "respuesta" in resolucion:
        return True
    for modo in entrada.get("modos_declaracion") or ():
        if isinstance(modo, dict) and "respuesta" in modo:
            return True
    return False


def candidatas_fixture(tipo, *, g=None, excluir=(), coste=None,
                       coste_min=None, fuerza=None) -> list:
    """Definiciones de ``tipo`` ordenadas de mas a menos inocua para un fixture.

    Orden: (1) sin entrada en el catalogo, (2) conectadas sin programa/
    continuas/restricciones/activadas, (3) conectadas sin programa, (4)
    cualesquiera. Los tests que necesitan "una carta de este tipo y coste" no
    deben romperse cuando el catalogo se completa: basta con tomar la primera.
    """
    excluidas = {
        x if isinstance(x, int)
        else (getattr(x, "id", None) or def_de(x).id)
        for x in excluir
    }

    def _entrada(d):
        if g is not None:
            return g.habilidades.get(d.id)
        return next((e for k, e in CATALOGO["cartas"].items()
                     if k.lstrip("0") == d.numero.lstrip("0")), None)

    base = [d for d in DB.all()
            if d.tipo is tipo and d.id not in excluidas
            and (coste is None or (d.coste_oro or 0) == coste)
            and (coste_min is None or (d.coste_oro or 0) >= coste_min)
            and (fuerza is None or (d.fuerza or 0) == fuerza)]
    sin_entrada = [d for d in base if _entrada(d) is None]
    inocuas, sin_programa, sin_respuesta = [], [], []
    for d in base:
        entrada = _entrada(d)
        if entrada is None:
            continue
        if not any(entrada.get(k) for k in
                   ("programa", "continuas", "restricciones", "activadas",
                    "modificadores_coste", "coste_propio", "limites")):
            inocuas.append(d)
        elif not any(entrada.get(k) for k in
                     ("programa", "continuas", "restricciones",
                      "modificadores_coste", "coste_propio", "limites")) \
                and not _tiene_respuesta(entrada):
            # Sin programa ni modificadores de coste: una conectada que no
            # altera la escena al entrar ni cambia el coste con el que los
            # filtros la ven (Belcebu #010 subiria el coste de sus Aliados).
            sin_programa.append(d)
        elif not _tiene_respuesta(entrada):
            sin_respuesta.append(d)
    # Las cartas con ventana de respuesta van al final: un fixture que se
    # juega no debe abrir un Paso D que el test no espera.
    resto = [d for d in base if d not in sin_entrada + inocuas
             + sin_programa + sin_respuesta]
    return sin_entrada + inocuas + sin_programa + sin_respuesta + resto


_CATALOGO_HABILIDADES = None


def entrada_inyectada(g: Game, d) -> bool:
    """?La entrada de ``d`` en ``g`` NO es la del catalogo (fixture inyectado)?

    Un test que hace ``game.habilidades[d.id] = {...}`` no debe perderla porque
    otro fixture posterior elija la misma definicion y la neutralice. Se compara
    con el mapa cargado del catalogo (identidad o contenido).
    """
    global _CATALOGO_HABILIDADES
    actual = g.habilidades.get(d.id)
    if actual is None:
        return False
    if _CATALOGO_HABILIDADES is None:
        from myl.engine.game import _cargar_programas

        _CATALOGO_HABILIDADES = _cargar_programas(DB)
    catalogo = _CATALOGO_HABILIDADES.get(d.id)
    return actual is not catalogo and actual != catalogo


def neutralizar(g: Game, d) -> None:
    """Deja ``d`` sin caja de texto EN ESTA PARTIDA (fixture inerte).

    No toca la definicion impresa: pisa ``game.habilidades`` y retira las
    declaraciones prerregistradas (continuas/restricciones), que no se
    recalculan al pisar el mapa. Es lo mismo que hace ``def_limpia`` cuando el
    pool de cartas inertes se agota.
    """
    entrada = g.habilidades.get(d.id)
    if entrada:
        g.habilidades[d.id] = {"nombre": d.nombre, "texto": ""}
    g.continuas_declaradas.pop(d.id, None)
    g.restricciones_declaradas.pop(d.id, None)


def definicion_libre(g: Game | None, tipo: CardType, *, excluir=(),
                     coste=None, coste_min=None, sin_programa=False):
    """Definición de ``tipo`` que no altera la escena de un test.

    Prefiere una carta SIN entrada en el catálogo. Cuando ese pool se agota
    (el catálogo se va conectando), acepta una conectada "inocua": sin
    programa, continuas, restricciones, activadas, modificadores de coste,
    límites ni interrupciones de movimiento. Nunca devuelve una carta con
    keywords impresas.

    ``sin_programa=True`` relaja el criterio a "sin programa, continuas ni
    restricciones" (admite activadas, que exigen una acción explícita). Es lo
    que necesita un fixture que se JUEGA por una ruta real: su ETB sí se
    dispararía.
    """
    excluidas = set()
    for x in excluir:
        excluidas.add(x if isinstance(x, int)
                      else (getattr(x, "id", None) or def_de(x).id))

    def _entrada(d):
        if g is not None:
            return g.habilidades.get(d.id)
        # Sin partida se consulta el catalogo ya cargado.
        return next((e for k, e in CATALOGO["cartas"].items()
                     if k.lstrip("0") == d.numero.lstrip("0")), None)

    def _inocua(d) -> bool:
        entrada = _entrada(d)
        if not entrada:
            return True
        claves = ("programa", "continuas", "restricciones") if sin_programa else (
            "programa", "continuas", "restricciones", "activadas",
            "modificadores_coste", "coste_propio", "limites",
            "interrumpe_movimiento")
        return not any(entrada.get(k) for k in claves)

    candidatas = [
        d for d in DB.by_type(tipo)
        if d.id not in excluidas and d.texto_flags == 0
        and (coste is None or (d.coste_oro or 0) == coste)
        and (coste_min is None or (d.coste_oro or 0) >= coste_min)
        and (g is None or not entrada_inyectada(g, d))
    ]
    # Tres niveles: (1) totalmente inocua, (2) sin programa/continuas/
    # restricciones (admite activadas, que exigen una accion explicita) y
    # (3) cualquier carta del tipo. El nivel (2) evita elegir, cuando el pool
    # se agota, una carta cuyo ETB se dispararia solo al entrar y abriria una
    # ventana de declaracion que el fixture no espera (#022 El Arca).
    # El nivel "sin_programa" es deliberado: muchas veces la carta se PONE EN
    # JUEGO por un efecto y su ETB se dispararia igual que al jugarla. Los
    # fixtures que solo necesitan una carta ya colocada usan helpers propios
    # (p. ej. ``aliado`` de test_continuas_ampliadas), que filtran activadas.
    for criterio in ("completa", "sin_programa", "cualquiera"):
        for d in candidatas:
            entrada = _entrada(d)
            if criterio == "completa" and not _inocua(d):
                continue
            if criterio == "sin_programa" and entrada and (
                    any(entrada.get(k) for k in
                        ("programa", "continuas", "restricciones",
                         "coste_propio", "modificadores_coste"))
                    or _tiene_respuesta(entrada)):
                continue
            if criterio == "cualquiera" and g is not None and entrada:
                # Ultimo recurso: la carta se usa como fixture, no como la
                # carta impresa; se neutraliza para que no dispare su ETB.
                neutralizar(g, d)
            return d
    raise AssertionError(f"no hay {tipo} utilizable para el fixture")


def elegir_fixture(g: Game, candidatas, *, motivo: str = "carta de fixture"):
    """Elige una definición de fixture y la deja inerte.

    Prefiere una SIN entrada en el catálogo; si el catálogo la agotó, toma la
    primera conectada y la neutraliza (``neutralizar``): un ETB, una respuesta
    o una continua impresa no deben dispararse en un fixture que no las prueba.
    """
    lista = list(candidatas)
    if not lista:
        raise AssertionError(f"no hay {motivo}")
    d = next((x for x in lista if x.id not in g.habilidades), lista[0])
    neutralizar(g, d)
    return d


def relleno(g: Game, jugador: int, zona: Zone, n: int,
            tipo: CardType = CardType.ALIADO, *, excluir_numeros=(),
            permitir_conectadas: bool = False) -> list[CardInst]:
    """``n`` cartas de relleno SIN programa de catalogo, en la zona dada.

    ``permitir_conectadas`` (para zonas FUERA del juego, donde la carta nunca
    se juega) acepta tambien cartas ya conectadas que no tengan disparadas.
    """
    excluidas = {def_de(x).id for x in excluir_numeros}
    usadas = {c.def_id for c in g.state.jugadores[jugador].zona(zona)}
    #: Definiciones ya usadas por OTRO relleno de esta partida: dos llamadas
    #: separadas deben dar cartas distintas. Con el catalogo completo el pool
    #: «sin entrada» se agota y, sin esto, dos fixtures acababan compartiendo
    #: def_id (y por tanto el programa inyectado de uno contaminaba al otro).
    usadas |= set(getattr(g, "_relleno_usados", ()))
    cands = [d for d in DB.all() if d.tipo is tipo
             and d.id not in g.habilidades and d.id not in excluidas]
    # Nunca elegir una definicion cuyo programa haya inyectado un fixture.
    cands = [d for d in cands if not entrada_inyectada(g, d)]

    def _inocua(d) -> bool:
        """Conectada que no altera la escena (fallback cuando el pool se agota)."""
        if d.texto_flags:
            return False          # keywords impresas (Indestructible, Furia...)
        entrada = g.habilidades.get(d.id) or {}
        # `completo_carta` NO implica que la carta altere la escena: con el
        # catálogo completo casi todas lo son. La inocuidad se decide por lo que
        # la entrada declara (programa, continuas, activadas...), no por la
        # etiqueta de completitud. Antes este corte vaciaba el pool de Oros
        # inertes y el relleno acababa usando Oros con ETB.
        if (entrada.get("continuas") or entrada.get("restricciones")
                or entrada.get("interrumpe_movimiento")
                or entrada.get("activadas") or entrada.get("programa")
                or _tiene_respuesta(entrada)
                or entrada.get("modificadores_coste")
                or entrada.get("coste_propio") or entrada.get("limites")):
            return False
        programa = entrada.get("programa") or ()
        if zona.en_juego:
            return not programa          # en juego, solo cartas inertes
        return not any(
            isinstance(p, dict) and p.get("evento") in ("etb", "entrada")
            for p in programa)

    def _sin_repetir(lista):
        """Primero las definiciones que la partida aun no usa, luego el resto."""
        libres = [d for d in lista if d.id not in usadas]
        return libres + [d for d in lista if d.id in usadas]

    cands = _sin_repetir(cands)
    if permitir_conectadas:
        # Fuera del juego la carta nunca se juega, pero una conectada con
        # activadas/continuas SI alteraria la escena (ofreceria acciones o
        # modificaria caracteristicas): se exige el mismo criterio de inocuidad
        # que el fallback.
        vistos_conectadas = {d.id for d in cands}
        cands += _sin_repetir([
            d for d in DB.all() if d.tipo is tipo
            and d.id in g.habilidades and d.id not in excluidas
            and d.id not in vistos_conectadas and _inocua(d)
        ])
    if len(cands) < n:
        vistos = {d.id for d in cands}
        cands += _sin_repetir([
            d for d in DB.all() if d.tipo is tipo
            and d.id in g.habilidades and d.id not in excluidas
            and d.id not in vistos and _inocua(d)
        ])
    if len(cands) < n:
        # Antes que usar una carta con ETB/continua (que alteraria la escena),
        # se REPITEN copias de las inertes del tipo.
        cands += _sin_repetir([
            d for d in DB.all()
            if d.tipo is tipo and d.id not in excluidas and _inocua(d)
        ])
    if len(cands) < n:
        # Ultimo recurso (p. ej. un tipo sin ninguna carta inerte): cualquier
        # carta del tipo. El relleno vive fuera de juego o en el Castillo y no
        # se juega, pero se documenta que deja de ser inerte.
        vistos = {d.id for d in cands}
        resto = []
        faltan = n - len(cands)
        for permitir_usadas in (False, True):
            if len(resto) >= faltan:
                break
            for d in DB.all():
                if d.tipo is not tipo or d.id in excluidas or d.id in vistos:
                    continue
                if not permitir_usadas and d.id in usadas:
                    continue
                resto.append(d)
                vistos.add(d.id)
                if len(resto) >= faltan:
                    break
        cands += _sin_repetir(resto)
    if len(cands) < n and cands:
        # El catalogo conectado se agota (cada carta nueva deja menos
        # definiciones "sin entrada"). El relleno solo necesita N cartas de ese
        # tipo: se repiten las disponibles como COPIAS, igual que un mazo real.
        base = list(cands)
        i = 0
        while len(cands) < n:
            cands.append(base[i % len(base)])
            i += 1
    out = []
    # Rotacion por TIPO: con el catalogo completo el pool «sin entrada» esta
    # agotado, asi que dos llamadas seguidas devolverian la misma definicion y
    # un fixture que inyecte un programa en `habilidades[def_id]` contaminaria
    # la otra copia. La primera llamada empieza en 0 (misma eleccion que antes);
    # las siguientes continuan por el pool.
    unicas: list = []
    vistos_uid: set = set()
    for d in cands:
        if d.id not in vistos_uid:
            unicas.append(d)
            vistos_uid.add(d.id)
    if unicas:
        cursor = getattr(g, "_relleno_cursor", None)
        if cursor is None:
            cursor = {}
            g._relleno_cursor = cursor
        # Nunca reutilizar una definicion ya presente si hay suficientes
        # alternativas: era el contrato historico (pool «sin entrada») y evita
        # que un programa inyectado en un fixture contamine al relleno.
        libres = [d for d in unicas if d.id not in usadas]
        pool_sel = libres if len(libres) >= n else unicas
        # Sin keywords impresas si se puede: un relleno con Indestructible,
        # Indesterrable o Imbloqueable puede cambiar el resultado del test que
        # lo usa (p. ej. un Destierro que no se aplica).
        sin_flags = [d for d in pool_sel if not d.texto_flags]
        if len(sin_flags) >= n:
            pool_sel = sin_flags
        pos = int(cursor.get(tipo, 0)) % max(1, len(pool_sel))
        elegidos = [pool_sel[(pos + k) % len(pool_sel)] for k in range(n)]
        cursor[tipo] = (pos + n) % max(1, len(pool_sel))
    else:
        elegidos = list(cands)
    for d in elegidos:
        if len(out) == n:
            break
        inst = CardInst(
            uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
            controller=jugador if zona.en_juego else None, zona=zona,
            texto_flags=d.texto_flags,
        )
        g.state.jugadores[jugador].zona(zona).append(inst)
        out.append(inst)
    g._relleno_usados = usadas | {c.def_id for c in out}
    assert len(out) == n, "no hay suficiente relleno en la DB"
    return out


def jugar_desde_mano(g: Game, inst: CardInst, objetivo=None) -> None:
    """Juega ``inst`` (J0, Vigilia Libre) pagando su coste con Oro de prueba."""
    j = inst.owner
    g.state.turno_de = g.state.activo = j
    g.state.tp = TP.VIGILIA_LIBRE
    for _ in range(DB.get(inst.def_id).coste_oro or 0):
        g.state.oro_de_prueba(j)
    g.aplicar(Action.jugar(inst.uid, objetivo))


def poner_oro_en_reserva(g: Game, inst: CardInst) -> None:
    """Pone un Oro de la mano en la Reserva por el camino real (dispara su ETB)."""
    j = inst.owner
    g.state.turno_de = g.state.activo = j
    p = g.state.jugadores[j]
    p.oro_puesto_este_turno = False
    p.ha_hecho_accion_en_vigilia = False
    g.state.tp = TP.PONER_ORO
    g._poner_oro(j, inst.uid)


def eventos(g: Game, tipo: str) -> list:
    return [e for e in g.state.log.events if e.tipo == tipo]


def uids(cartas) -> list[int]:
    return [c.uid for c in cartas]


def pendiente(g: Game):
    """Eleccion pendiente actual (la primera) o ``None``."""
    return g.elecciones[0] if g.elecciones else None


class PlantillaCartas(unittest.TestCase):
    """Base: comprueba que la entrada del catalogo cuadra con la DB."""

    def assert_entrada(self, numero, *, completo_carta: bool) -> dict:
        d = def_de(numero)
        e = entrada_de(numero)
        self.assertEqual(e["nombre"], d.nombre)
        self.assertIs(e["completo_carta"], completo_carta)
        self.assertIn(d.id, partida().habilidades, "el motor no la cargo")
        return e
