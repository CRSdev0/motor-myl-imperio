"""F1 Etapa 3: objetivos de declaración (Paso A) de Talismanes.

Criterio: ECL-006 Q6 (adoptado provisionalmente por el director; CP-041).
Los fixtures de `game.habilidades[def_id]["resolucion_talisman"]` se inyectan
sobre definiciones reales (#193 Expulsar del Edén, #273 Pecado Original): no
se amplía el catálogo, no se toca `datos/programas_6b.json` ni
`completo_carta`. De cada carta solo se modela la parte expresable.

Contrato probado:
  - Paso A: una elección pública de cartas por ranura, antes del pago.
  - Una ranura obligatoria sin candidatas legales: no se ofrece ni se juega.
  - Paso E: por objetivo se revalida identidad de copia y zona, filtro,
    `puede_interactuar()` e inmunidad frente al verbo. Si falla solo falla esa
    parte (sin sustitución ni azar); si fallan todos y no hay otra parte, la
    carta se resuelve sin efecto (cuenta como jugada, no como anulada).
"""
from __future__ import annotations

import dataclasses
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))

from auditar_partidas import Auditor  # noqa: E402
from myl.engine import Action, ActionType, CardType, GameError, Zone  # noqa: E402
from myl.engine.keywords import KW_INDESTERRABLE, KW_INDESTRUCTIBLE  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_cartas import definicion_libre  # noqa: E402
from tests.test_buscar_jugar_talismanes import (  # noqa: E402
    DB, declarar_resolucion, definicion, nueva, oros, poner,
)


def _def(nombre):
    return next(d for d in DB.all() if d.nombre == nombre
                and d.tipo is CardType.TALISMAN)


EXPULSAR = _def("Expulsar del Edén")      # #193, coste 1
PECADO = _def("Pecado Original")          # #273, coste 2


def preparar(seed: int, turno_de: int = 0):
    game = nueva(seed)
    st = game.state
    st.turno = max(2, st.turno)
    st.activo, st.inactivo, st.turno_de = turno_de, 1 - turno_de, turno_de
    for dueno in (0, 1):
        for _ in range(12):
            poner(game, definicion(CardType.ALIADO), dueno, Zone.CASTILLO)
    return game


def def_limpia(game, tipo, coste=None, *, excluir=()):
    """Definicion real que NO altera la escena; si hace falta, se neutraliza.

    El catalogo va conectando las ultimas cartas "sin entrada", asi que el pool
    de cartas inertes de un tipo/coste puede agotarse. En ese caso se elige la
    carta mas inocua y se le retira la caja de texto EN ESTA PARTIDA
    (``game.habilidades``), que es lo mismo que hacen los fixtures que inyectan
    una habilidad: la definicion impresa no se toca.
    """
    excluidas = {x if isinstance(x, int) else x.id for x in excluir}
    from plantilla_cartas import entrada_inyectada

    candidatas = [
        d for d in DB.by_type(tipo)
        if d.texto_flags == 0 and d.id not in excluidas
        and (coste is None or d.coste_oro == coste)
        and not entrada_inyectada(game, d)
    ]
    claves = ("programa", "continuas", "restricciones", "activadas",
              "modificadores_coste", "coste_propio", "limites")

    def _peso(d):
        entrada = game.habilidades.get(d.id)
        peso = (sum(1 for k in claves if entrada.get(k))
                if entrada else 0)
        # Las declaraciones se prerregistran al cargar la partida y NO se
        # recalculan al pisar ``habilidades``: un Totem como Monte Meguido
        # seguiria dando Indestructible a los Aliados de su controlador.
        if game.continuas_declaradas.get(d.id):
            peso += 1
        if game.restricciones_declaradas.get(d.id):
            peso += 1
        return peso

    elegida = min(candidatas, key=_peso) if candidatas else None
    if elegida is None:
        return definicion_libre(game, tipo, coste=coste)
    if _peso(elegida):
        game.habilidades[elegida.id] = {
            "nombre": elegida.nombre, "texto": "",
        }
        game.continuas_declaradas.pop(elegida.id, None)
        game.restricciones_declaradas.pop(elegida.id, None)
    return elegida


def aliado(game, dueno, coste=None, zona=Zone.LINEA_DEFENSA):
    return poner(game, def_limpia(game, CardType.ALIADO, coste), dueno, zona)


def ranura(clave="o1", **kw):
    base = {"clave": clave, "clase": "carta", "zonas": ["en_juego"],
            "de": "rival", "filtro": None, "n": 1, "minimo": 1}
    base.update(kw)
    return base


def ref(clave="o1"):
    return {"ref": clave}


def paso(verbo, clave="o1"):
    return {"v": verbo, "params": {"carta": ref(clave)}}


LIBRE = {"v": "robar", "params": {"n": 1}}


def expulsar(game, owner=0, programa=None, ranuras=None, *, pagar=True):
    """#193 en la Mano: «Baraja una carta oponente de coste 2 o menos»."""
    t = poner(game, EXPULSAR, owner, Zone.MANO)
    declarar_resolucion(
        game, t, programa or [paso("barajar")],
        objetivos_declaracion=ranuras if ranuras is not None else [
            ranura(filtro="coste_2_o_menos")],
    )
    if pagar:
        oros(game, owner, int(EXPULSAR.coste_oro))
    return t


def pecado(game, owner=0, programa=None, *, pagar=True):
    """#273 en la Mano: «Baraja hasta dos cartas que no sean Oro» (+ libre)."""
    t = poner(game, PECADO, owner, Zone.MANO)
    declarar_resolucion(
        game, t, programa or [paso("barajar"), LIBRE],
        objetivos_declaracion=[ranura(
            de="cualquiera", filtro="no_oro", n=2, minimo=0)],
    )
    if pagar:
        oros(game, owner, int(PECADO.coste_oro))
    return t


def foto(game):
    st = game.state
    return (
        tuple((j.indice, z, tuple((c.uid, c.jugandose) for c in j.zona(z)))
              for j in st.jugadores for z in Zone),
        len(st.log), tuple(game.elecciones), game.rng.getstate(),
        st.rng.getstate(), st.tp, st.turno_de, st.prioridad,
        tuple(j.jugadas_este_turno for j in st.jugadores),
    )


def jugables(game):
    return [a for a in game.acciones_legales()
            if a.tipo is ActionType.JUGAR_CARTA]


def eventos(game, tipo):
    return game.state.log.of_type(tipo)


def cp041(game):
    return [e for e in eventos(game, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == "CP-041"]


def con_mutacion_antes_de_E(game, mutar):
    """Ejecuta `mutar(game)` entre el Paso B (pago) y el Paso E."""
    original = game._resolver_talisman_jugado

    def envoltura(*args, **kwargs):
        mutar(game)
        return original(*args, **kwargs)

    game._resolver_talisman_jugado = envoltura


def jugar_y_elegir(game, t, *uids):
    game.aplicar(Action.jugar(t.uid))
    if game.elecciones:
        game.aplicar(Action.elegir_cartas(list(uids)))


# ---------------------------------------------------------------------------
class PasoADeclaracion(unittest.TestCase):
    def test_eleccion_publica_previa_al_pago(self):
        game = preparar(81001)
        a = aliado(game, 1, 1)
        b = aliado(game, 1, 2)
        t = expulsar(game)
        antes = foto(game)
        game.aplicar(Action.jugar(t.uid))
        # Paso A: elección abierta; nada declarado ni cobrado todavía.
        self.assertEqual(len(game.elecciones), 1)
        pend = game.elecciones[0]
        self.assertEqual(pend.jugador, 0)
        self.assertFalse(pend.privada)
        self.assertEqual(set(pend.candidatos), {a.uid, b.uid})
        self.assertEqual((pend.minimo, pend.maximo), (1, 1))
        self.assertIs(t.zona, Zone.MANO)
        self.assertFalse(t.jugandose)
        self.assertEqual(len(game.state.jugadores[0].oro_pagado), 0)
        self.assertEqual(eventos(game, "jugada_declarada"), [])
        self.assertEqual(game.state.jugadores[0].jugadas_este_turno, 0)
        self.assertNotEqual(foto(game), antes)  # la elección sí se abrió
        # El jugador elige: se declara, se paga y se resuelve.
        game.aplicar(Action.elegir_cartas([b.uid]))
        self.assertFalse(game.elecciones)
        self.assertIs(b.zona, Zone.CASTILLO)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.jugadores[0].oro_pagado), 1)
        self.assertEqual(game.state.jugadores[0].jugadas_este_turno, 1)
        declarados = eventos(game, "objetivos_declarados")
        self.assertEqual(len(declarados), 1)
        self.assertEqual(declarados[0].datos["objetivos"][0]["uid"], b.uid)
        # Orden causal del log: jugar -> elegir -> declarar.
        acciones = [e.datos["acc"] for e in eventos(game, "accion")]
        self.assertEqual([a.split()[0] for a in acciones],
                         ["jugar_carta", "elegir_cartas"])
        self.assertEqual(len(eventos(game, "jugada_declarada")), 1)

    def test_la_eleccion_y_los_objetivos_son_visibles_para_ambos(self):
        game = preparar(81002)
        a = aliado(game, 1, 1)
        aliado(game, 1, 2)
        t = expulsar(game)
        game.aplicar(Action.jugar(t.uid))
        game.aplicar(Action.elegir_cartas([a.uid]))
        for jugador in (0, 1):
            tipos = [e["tipo"] for e in game.eventos_para(jugador)]
            self.assertIn("eleccion_resuelta", tipos)
            self.assertIn("objetivos_declarados", tipos)
        tipos_pub = [e["tipo"] for e in game.eventos_publicos()]
        self.assertIn("objetivos_declarados", tipos_pub)

    def test_candidatas_respetan_zona_de_filtro_y_controlador(self):
        game = preparar(81003)
        valida = aliado(game, 1, 2)
        aliado(game, 1, 3)                       # coste 3: no cumple el filtro
        propia = aliado(game, 0, 1)              # propia: la ranura es «rival»
        oro_rival = oros(game, 1, 1)[0]          # Oro sin coste impreso
        cementerio = aliado(game, 1, 1, Zone.CEMENTERIO)  # fuera de zona
        t = expulsar(game)
        game.aplicar(Action.jugar(t.uid))
        # Una sola candidata: no hay decisión, se captura sin preguntar.
        self.assertFalse(game.elecciones)
        self.assertIs(valida.zona, Zone.CASTILLO)
        for intacta in (propia, oro_rival, cementerio):
            self.assertNotIn(intacta.zona, (Zone.CASTILLO,))
        declarados = eventos(game, "objetivos_declarados")
        self.assertEqual([o["uid"] for o in declarados[0].datos["objetivos"]],
                         [valida.uid])

    def test_sin_candidatas_no_se_ofrece_ni_se_puede_jugar(self):
        game = preparar(81004)
        aliado(game, 1, 3)                       # no cumple coste <= 2
        aliado(game, 0, 1)                       # propia
        t = expulsar(game)
        self.assertEqual(jugables(game), [])
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))
        self.assertEqual(foto(game), antes)
        self.assertIs(t.zona, Zone.MANO)
        self.assertEqual(len(game.state.jugadores[0].oro_pagado), 0)

    def test_se_ofrece_cuando_hay_candidata(self):
        game = preparar(81005)
        aliado(game, 1, 1)
        t = expulsar(game)
        self.assertIn(Action.jugar(t.uid), jugables(game))

    def test_pago_rechazado_no_abre_eleccion_ni_muta(self):
        game = preparar(81006)
        aliado(game, 1, 1)
        aliado(game, 1, 2)
        t = expulsar(game, pagar=False)
        self.assertEqual(jugables(game), [])
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))
        self.assertEqual(foto(game), antes)
        self.assertFalse(game.elecciones)

    def test_eleccion_rechaza_una_no_candidata_sin_perder_la_eleccion(self):
        game = preparar(81007)
        a = aliado(game, 1, 1)
        aliado(game, 1, 2)
        grande = aliado(game, 1, 3)
        t = expulsar(game)
        game.aplicar(Action.jugar(t.uid))
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas([grande.uid]))
        self.assertEqual(len(game.elecciones), 1)
        self.assertIs(t.zona, Zone.MANO)
        game.aplicar(Action.elegir_cartas([a.uid]))
        self.assertIs(a.zona, Zone.CASTILLO)

    def test_acciones_de_la_eleccion_son_solo_las_candidatas(self):
        game = preparar(81008)
        a = aliado(game, 1, 1)
        b = aliado(game, 1, 2)
        aliado(game, 1, 3)
        t = expulsar(game)
        game.aplicar(Action.jugar(t.uid))
        acc = game.acciones_legales(0)
        self.assertEqual(
            {tuple(x.uids) for x in acc},
            {(a.uid,), (b.uid,)})

    def test_ambos_jugadores_como_controlador(self):
        for jugador in (0, 1):
            with self.subTest(jugador=jugador):
                game = preparar(81010 + jugador, turno_de=jugador)
                rival = 1 - jugador
                a = aliado(game, rival, 1)
                b = aliado(game, rival, 2)
                aliado(game, jugador, 1)
                t = expulsar(game, owner=jugador)
                game.aplicar(Action.jugar(t.uid))
                self.assertEqual(game.elecciones[0].jugador, jugador)
                game.aplicar(Action.elegir_cartas([a.uid]))
                self.assertIs(a.zona, Zone.CASTILLO)
                self.assertEqual(a.owner, rival)
                self.assertIs(b.zona, Zone.LINEA_DEFENSA)
                self.assertIs(t.zona, Zone.CEMENTERIO)
                self.assertEqual(
                    game.state.jugadores[jugador].jugadas_este_turno, 1)

    def test_hasta_dos_con_minimo_cero_permite_elegir_cero(self):
        game = preparar(81020)
        x, y, z = aliado(game, 1, 1), aliado(game, 1, 2), aliado(game, 0, 1)
        t = pecado(game)
        game.aplicar(Action.jugar(t.uid))
        pend = game.elecciones[0]
        self.assertEqual((pend.minimo, pend.maximo, pend.n), (0, 2, 2))
        self.assertIn(Action.elegir_cartas([]), game.acciones_legales(0))
        mano = len(game.state.jugadores[0].mano)
        game.aplicar(Action.elegir_cartas([]))
        self.assertFalse(game.elecciones)
        for c in (x, y, z):
            self.assertIs(c.zona, Zone.LINEA_DEFENSA)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        # La parte libre del programa sí se resolvió.
        self.assertEqual(len(game.state.jugadores[0].mano), mano)
        self.assertEqual(eventos(game, "objetivo_no_vigente"), [])
        self.assertEqual(cp041(game), [])

    def test_hasta_dos_elige_dos_o_uno_y_confirma(self):
        game = preparar(81021)
        x, y, z = aliado(game, 1, 1), aliado(game, 1, 2), aliado(game, 0, 1)
        t = pecado(game)
        game.aplicar(Action.jugar(t.uid))
        game.aplicar(Action.elegir_cartas([x.uid]))
        self.assertEqual(len(game.elecciones), 1)       # sigue abierta
        game.aplicar(Action.elegir_cartas([x.uid]))     # confirmar con uno
        self.assertFalse(game.elecciones)
        self.assertIs(x.zona, Zone.CASTILLO)
        self.assertIs(y.zona, Zone.LINEA_DEFENSA)
        self.assertIs(z.zona, Zone.LINEA_DEFENSA)
        game2 = preparar(81022)
        x, y, z = aliado(game2, 1, 1), aliado(game2, 1, 2), aliado(game2, 0, 1)
        t = pecado(game2)
        game2.aplicar(Action.jugar(t.uid))
        game2.aplicar(Action.elegir_cartas([x.uid, z.uid]))
        self.assertFalse(game2.elecciones)
        self.assertIs(x.zona, Zone.CASTILLO)
        self.assertIs(z.zona, Zone.CASTILLO)
        self.assertIs(y.zona, Zone.LINEA_DEFENSA)

    def test_hasta_dos_sin_candidatas_se_ofrece_y_resuelve_la_parte_libre(self):
        game = preparar(81023)
        t = pecado(game)
        self.assertIn(Action.jugar(t.uid), jugables(game))
        mano = len(game.state.jugadores[0].mano)
        game.aplicar(Action.jugar(t.uid))
        self.assertFalse(game.elecciones)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(len(game.state.jugadores[0].mano), mano)

    def test_candidata_de_cementerio_publico(self):
        game = preparar(81024)
        enterrada = aliado(game, 1, 1, Zone.CEMENTERIO)
        otra = aliado(game, 1, 2, Zone.CEMENTERIO)
        t = expulsar(game, ranuras=[ranura(zonas=["cementerio"])])
        game.aplicar(Action.jugar(t.uid))
        self.assertEqual(set(game.elecciones[0].candidatos),
                         {enterrada.uid, otra.uid})
        game.aplicar(Action.elegir_cartas([otra.uid]))
        self.assertIs(otra.zona, Zone.CASTILLO)
        self.assertIs(enterrada.zona, Zone.CEMENTERIO)

    def test_pureza_de_oferta_y_consulta_de_vigencia(self):
        game = preparar(81025)
        a = aliado(game, 1, 1)
        aliado(game, 1, 2)
        t = expulsar(game)
        res = game.state.jugadores[0]
        antes = foto(game)
        for _ in range(3):
            game.acciones_legales()
            game._validar_resolucion_talisman(
                t, 0, Zone.MANO, autorizado_por_efecto=False)
        r = game._validar_resolucion_talisman(
            t, 0, Zone.MANO, autorizado_por_efecto=False)["objetivos_declaracion"][0]
        cap = game._captura_objetivo(r, a)
        for _ in range(3):
            self.assertEqual(game.objetivo_vigente(cap, r, 0), (True, "", a))
        self.assertEqual(foto(game), antes)
        self.assertIsNotNone(res)

    def test_en_guerra_la_cesion_espera_a_la_eleccion_de_objetivos(self):
        game = preparar(81026)
        game.state.tp = TP.INICIO_GUERRA_TALISMANES
        game._resolver_no_decision(TP.INICIO_GUERRA_TALISMANES)
        # P1 (defensor) tiene la prioridad; el rival del jugador es P0.
        a = aliado(game, 0, 1)
        aliado(game, 0, 2)
        t = expulsar(game, owner=1)
        self.assertEqual(game.state.quien_tiene_prioridad(), 1)
        game.aplicar(Action.jugar(t.uid))
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.state.quien_tiene_prioridad(), 1)
        game.aplicar(Action.elegir_cartas([a.uid]))
        self.assertIs(a.zona, Zone.CASTILLO)
        self.assertEqual(game.state.quien_tiene_prioridad(), 0)
        self.assertEqual(len(eventos(game, "cede_prioridad")), 1)


# ---------------------------------------------------------------------------
class ValidacionEstatica(unittest.TestCase):
    """Rechazos sin efectos antes de declarar: ni log, ni RNG, ni simulación."""

    def _rechaza(self, programa, ranuras, semilla):
        game = preparar(semilla)
        aliado(game, 1, 1)
        t = expulsar(game, programa=programa, ranuras=ranuras)
        self.assertEqual(jugables(game), [])
        antes = foto(game)
        with self.assertRaises(GameError):
            game._validar_resolucion_talisman(
                t, 0, Zone.MANO, autorizado_por_efecto=False)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))
        self.assertEqual(foto(game), antes)

    def test_clases_pendientes_de_otras_etapas_no_estan_soportadas(self):
        for clase in ("jugada_en_curso", "habilidad_en_curso", "jugador",
                      "desconocida"):
            with self.subTest(clase=clase):
                self._rechaza([paso("barajar")],
                              [ranura(clase=clase)], 81100)

    def test_zonas_privadas_no_se_soportan(self):
        for zona in ("mano", "castillo"):
            with self.subTest(zona=zona):
                self._rechaza([paso("barajar")],
                              [ranura(zonas=[zona])], 81101)

    def test_ranura_mal_formada(self):
        casos = [
            [ranura(de="enemigo")],
            [ranura(filtro="no_existe")],
            [ranura(filtro=lambda d, c: True)],
            [ranura(n=0)],
            [ranura(n=True)],
            [ranura(minimo=3)],
            [ranura(zonas=[])],
            [ranura(zonas=["inventada"])],
            [ranura(extra=1)],
            [ranura(), ranura()],                  # clave duplicada
        ]
        for i, ranuras in enumerate(casos):
            with self.subTest(i=i):
                self._rechaza([paso("barajar")], ranuras, 81102)

    def test_ref_solo_en_verbos_de_la_lista_cerrada(self):
        self._rechaza([paso("descartar")], [ranura()], 81103)
        self._rechaza([{"v": "robar", "params": {"n": ref()}}], [ranura()], 81104)
        self._rechaza([{"v": "barajar", "params": {"carta": ref(),
                                                   "n": 1}}], [ranura()], 81105)
        self._rechaza([{"v": "barajar",
                        "params": {"filtro": {"x": [ref()]}}}], [ranura()], 81106)
        self._rechaza([{"v": "barajar", "params": {"carta": {
            "ref": "o1", "extra": 1}}}], [ranura()], 81107)

    def test_ref_a_ranura_inexistente_o_ranura_sin_uso(self):
        self._rechaza([paso("barajar", "zz")], [ranura()], 81108)
        self._rechaza([paso("barajar"), LIBRE],
                      [ranura(), ranura("o2")], 81109)

    def test_ref_incompatible_con_el_verbo(self):
        self._rechaza([paso("destruir")],
                      [ranura(zonas=["cementerio"])], 81110)
        self._rechaza([paso("desterrar")],
                      [ranura(zonas=["destierro"])], 81111)

    def test_carta_literal_debe_ser_uid_entero(self):
        self._rechaza([{"v": "barajar", "params": {"carta": "7"}}],
                      [], 81112)

    def test_objetivos_no_se_soportan_en_buscar_jugar(self):
        game = preparar(81113)
        aliado(game, 1, 1)
        t = expulsar(game)
        with self.assertRaises(GameError):
            game._validar_resolucion_talisman(
                t, 0, Zone.CEMENTERIO, autorizado_por_efecto=True)


# ---------------------------------------------------------------------------
class PasoERevalidacion(unittest.TestCase):
    def _jugar_con(self, game, t, a, mutar):
        con_mutacion_antes_de_E(game, mutar)
        game.aplicar(Action.jugar(t.uid))
        if game.elecciones:
            game.aplicar(Action.elegir_cartas([a.uid]))

    def _montar(self, seed, programa=None):
        game = preparar(seed)
        a = aliado(game, 1, 1)
        aliado(game, 1, 2)
        t = expulsar(game, programa=programa)
        return game, a, t

    def _comprobar_sin_efecto(self, game, t, motivo):
        nv = eventos(game, "objetivo_no_vigente")
        self.assertEqual(len(nv), 1)
        self.assertEqual(nv[0].datos["motivo"], motivo)
        self.assertNotIn("zona", nv[0].datos)
        fin = eventos(game, "talisman_resolucion_finalizada")[-1]
        self.assertTrue(fin.datos.get("sin_efecto"))
        self.assertEqual(fin.datos["estado"], "resuelto")
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertFalse(t.jugandose)
        self.assertEqual(game.state.jugadores[0].jugadas_este_turno, 1)
        cj = eventos(game, "carta_jugada")[-1]
        self.assertTrue(cj.datos["resolucion_completa"])
        self.assertEqual(len(cp041(game)), 1)
        self.assertEqual(cp041(game)[0].datos["escenario"],
                         "OBJETIVO-NO-VIGENTE-OMITE-SOLO-SU-PARTE")

    def test_objetivo_que_cambia_de_zona(self):
        game, a, t = self._montar(81200)
        self._jugar_con(game, t, a, lambda g: g.state.mover(
            a, Zone.CEMENTERIO, razon="fixture"))
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self._comprobar_sin_efecto(game, t, "no_vigente")

    def test_objetivo_que_vuelve_como_copia_nueva(self):
        game, a, t = self._montar(81201)

        def mutar(g):
            g.state.mover(a, Zone.CEMENTERIO, razon="fixture")
            g.state.mover(a, Zone.LINEA_DEFENSA, controlador=1, razon="fixture")
        self._jugar_con(game, t, a, mutar)
        # Misma UID, misma zona, otra copia: no se baraja ni se sustituye.
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self._comprobar_sin_efecto(game, t, "no_vigente")

    def test_identidad_renovada_dentro_de_la_misma_zona(self):
        game, a, t = self._montar(81202)
        self._jugar_con(game, t, a,
                        lambda g: g.state._renovar_identidad_copia(a))
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self._comprobar_sin_efecto(game, t, "no_vigente")

    def test_ausente_y_copia_nueva_son_indistinguibles_en_publico(self):
        motivos = []
        for variante in ("ausente", "copia_nueva"):
            game, a, t = self._montar(81203)

            def mutar(g, v=variante, a=a):
                g.state.mover(a, Zone.CEMENTERIO, razon="fixture")
                if v == "copia_nueva":
                    g.state.mover(a, Zone.LINEA_DEFENSA, controlador=1,
                                  razon="fixture")
            self._jugar_con(game, t, a, mutar)
            ev = eventos(game, "objetivo_no_vigente")[0]
            motivos.append((ev.datos["motivo"], tuple(sorted(ev.datos))))
        self.assertEqual(motivos[0], motivos[1])

    def test_objetivo_deja_de_cumplir_el_filtro_por_coste(self):
        game, a, t = self._montar(81204)
        original = DB._defs[a.def_id]

        def mutar(g):
            DB._defs[a.def_id] = dataclasses.replace(original, coste_oro=3)
        try:
            self._jugar_con(game, t, a, mutar)
        finally:
            DB._defs[a.def_id] = original
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self._comprobar_sin_efecto(game, t, "filtro")

    def test_objetivo_deja_de_ser_oponente_por_cambio_de_control(self):
        game, a, t = self._montar(81205)

        def mutar(g):
            a.controller = 0
        self._jugar_con(game, t, a, mutar)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self._comprobar_sin_efecto(game, t, "filtro")

    def test_objetivo_que_deja_de_ser_interactuable(self):
        game, a, t = self._montar(81206)

        def mutar(g):
            a.jugandose = True
        self._jugar_con(game, t, a, mutar)
        a.jugandose = False
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self._comprobar_sin_efecto(game, t, "no_interactuable")

    def test_inmunidad_indesterrable_frente_a_desterrar(self):
        game, a, t = self._montar(81207, programa=[paso("desterrar")])

        def mutar(g):
            a.texto_flags |= KW_INDESTERRABLE
        self._jugar_con(game, t, a, mutar)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self._comprobar_sin_efecto(game, t, "inmunidad")

    def test_inmunidad_indestructible_frente_a_destruir(self):
        game, a, t = self._montar(81208, programa=[paso("destruir")])

        def mutar(g):
            a.texto_flags |= KW_INDESTRUCTIBLE
        self._jugar_con(game, t, a, mutar)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self._comprobar_sin_efecto(game, t, "inmunidad")

    def test_indesterrable_no_protege_de_barajar_ni_de_destruir(self):
        # La inmunidad es frente al verbo concreto.
        for verbo, destino in (("barajar", Zone.CASTILLO),
                               ("destruir", Zone.CEMENTERIO)):
            with self.subTest(verbo=verbo):
                game, a, t = self._montar(81209, programa=[paso(verbo)])
                self._jugar_con(game, t, a, lambda g: setattr(
                    a, "texto_flags", a.texto_flags | KW_INDESTERRABLE))
                self.assertIs(a.zona, destino)
                self.assertEqual(eventos(game, "objetivo_no_vigente"), [])
                fin = eventos(game, "talisman_resolucion_finalizada")[-1]
                self.assertFalse(fin.datos.get("sin_efecto", False))
                self.assertEqual(cp041(game), [])

    def test_objetivo_vigente_se_aplica_con_cada_verbo_de_la_lista(self):
        for verbo, destino in (("barajar", Zone.CASTILLO),
                               ("desterrar", Zone.DESTIERRO),
                               ("destruir", Zone.CEMENTERIO)):
            with self.subTest(verbo=verbo):
                game, a, t = self._montar(81210, programa=[paso(verbo)])
                self._jugar_con(game, t, a, lambda g: None)
                self.assertIs(a.zona, destino)
                self.assertIs(t.zona, Zone.CEMENTERIO)
                self.assertEqual(eventos(game, "objetivo_no_vigente"), [])
                fin = eventos(game, "talisman_resolucion_finalizada")[-1]
                self.assertNotIn("sin_efecto", fin.datos)

    def test_sin_sustitucion_ni_azar_el_otro_candidato_no_se_toca(self):
        game, a, t = self._montar(81211)
        otro = next(c for c in game.state.jugadores[1].linea_defensa
                    if c is not a)
        rng_antes = []

        def mutar(g):
            g.state.mover(a, Zone.CEMENTERIO, razon="fixture")
            rng_antes.append(g.rng.getstate())
        self._jugar_con(game, t, a, mutar)
        self.assertIs(otro.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(game.rng.getstate(), rng_antes[0])
        self.assertEqual(len(game.elecciones), 0)

    def test_otra_parte_del_efecto_se_aplica_aunque_falle_el_objetivo(self):
        game, a, t = self._montar(81212, programa=[paso("barajar"), LIBRE])
        mano = len(game.state.jugadores[0].mano)
        self._jugar_con(game, t, a, lambda g: g.state.mover(
            a, Zone.CEMENTERIO, razon="fixture"))
        self.assertEqual(len(game.state.jugadores[0].mano), mano - 1 + 1)
        fin = eventos(game, "talisman_resolucion_finalizada")[-1]
        self.assertNotIn("sin_efecto", fin.datos)      # hubo otra parte
        self.assertEqual(len(eventos(game, "objetivo_no_vigente")), 1)
        self.assertEqual(len(cp041(game)), 1)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(game.state.jugadores[0].jugadas_este_turno, 1)

    def test_hasta_dos_con_uno_invalido(self):
        game = preparar(81213)
        x, y = aliado(game, 1, 1), aliado(game, 1, 2)
        t = pecado(game)
        con_mutacion_antes_de_E(game, lambda g: g.state.mover(
            x, Zone.CEMENTERIO, razon="fixture"))
        game.aplicar(Action.jugar(t.uid))
        game.aplicar(Action.elegir_cartas([x.uid, y.uid]))
        self.assertIs(y.zona, Zone.CASTILLO)
        self.assertIs(x.zona, Zone.CEMENTERIO)
        nv = eventos(game, "objetivo_no_vigente")
        self.assertEqual([e.datos["objetivo"] for e in nv], [x.uid])
        self.assertEqual(len(cp041(game)), 1)          # una por aplicación
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_hasta_dos_ambos_invalidos_resuelve_la_parte_libre(self):
        game = preparar(81214)
        x, y = aliado(game, 1, 1), aliado(game, 1, 2)
        t = pecado(game)
        mano = len(game.state.jugadores[0].mano)

        def mutar(g):
            for c in (x, y):
                g.state.mover(c, Zone.CEMENTERIO, razon="fixture")
        con_mutacion_antes_de_E(game, mutar)
        game.aplicar(Action.jugar(t.uid))
        game.aplicar(Action.elegir_cartas([x.uid, y.uid]))
        self.assertEqual(len(eventos(game, "objetivo_no_vigente")), 2)
        self.assertEqual(len(cp041(game)), 1)
        self.assertEqual(len(game.state.jugadores[0].mano), mano - 1 + 1)
        fin = eventos(game, "talisman_resolucion_finalizada")[-1]
        self.assertNotIn("sin_efecto", fin.datos)

    def test_hasta_dos_ambos_invalidos_sin_otra_parte_es_sin_efecto(self):
        game = preparar(81215)
        x, y = aliado(game, 1, 1), aliado(game, 1, 2)
        t = pecado(game, programa=[paso("barajar")])
        def mutar(g):
            for c in (x, y):
                g.state.mover(c, Zone.CEMENTERIO, razon="fixture")
        con_mutacion_antes_de_E(game, mutar)
        game.aplicar(Action.jugar(t.uid))
        game.aplicar(Action.elegir_cartas([x.uid, y.uid]))
        fin = eventos(game, "talisman_resolucion_finalizada")[-1]
        self.assertTrue(fin.datos["sin_efecto"])
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_destino_final_destierro_se_aplica_sin_efecto(self):
        game = preparar(81216)
        a = aliado(game, 1, 1)
        aliado(game, 1, 2)
        t = poner(game, EXPULSAR, 0, Zone.MANO)
        declarar_resolucion(
            game, t, [paso("barajar")], destino_final="destierro",
            objetivos_declaracion=[ranura(filtro="coste_2_o_menos")])
        oros(game, 0, 1)
        self._jugar_con(game, t, a, lambda g: g.state.mover(
            a, Zone.CEMENTERIO, razon="fixture"))
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertTrue(
            eventos(game, "talisman_resolucion_finalizada")[-1].datos["sin_efecto"])

    def test_varios_pasos_con_la_misma_ranura(self):
        game, a, t = self._montar(
            81217, programa=[paso("destruir"), paso("barajar")])
        self._jugar_con(game, t, a, lambda g: None)
        # La destrucción mueve a la copia: la segunda parte ya no es vigente.
        self.assertIs(a.zona, Zone.CEMENTERIO)
        nv = eventos(game, "objetivo_no_vigente")
        self.assertEqual(len(nv), 1)
        self.assertEqual(nv[0].datos["verbo"], "barajar")
        fin = eventos(game, "talisman_resolucion_finalizada")[-1]
        self.assertNotIn("sin_efecto", fin.datos)      # la primera parte sí aplicó

    def test_p1_con_objetivo_invalido(self):
        game = preparar(81218, turno_de=1)
        a = aliado(game, 0, 1)
        aliado(game, 0, 2)
        t = expulsar(game, owner=1)
        self._jugar_con(game, t, a, lambda g: g.state.mover(
            a, Zone.CEMENTERIO, razon="fixture"))
        fin = eventos(game, "talisman_resolucion_finalizada")[-1]
        self.assertTrue(fin.datos["sin_efecto"])
        self.assertEqual(game.state.jugadores[1].jugadas_este_turno, 1)
        self.assertEqual(
            cp041(game)[0].auditoria_interna["jugador_aplicacion"], 1)

    def test_cp041_solo_auditoria_no_se_proyecta_a_los_jugadores(self):
        game, a, t = self._montar(81219)
        self._jugar_con(game, t, a, lambda g: g.state.mover(
            a, Zone.CEMENTERIO, razon="fixture"))
        ev = cp041(game)[0]
        self.assertTrue(ev.datos["solo_auditoria"])
        self.assertEqual(ev.destinatarios_privados, ())
        for jugador in (0, 1):
            tipos = [e["tipo"] for e in game.eventos_para(jugador)]
            self.assertNotIn("criterio_provisional_aplicado", tipos)
        self.assertNotIn("criterio_provisional_aplicado",
                         [e["tipo"] for e in game.eventos_publicos()])
        # El evento público sí informa del objetivo omitido, sin zona.
        self.assertIn("objetivo_no_vigente",
                      [e["tipo"] for e in game.eventos_publicos()])

    def test_cp041_sin_omision_no_hay_aviso(self):
        game, a, t = self._montar(81220)
        self._jugar_con(game, t, a, lambda g: None)
        self.assertEqual(cp041(game), [])
        self.assertIs(a.zona, Zone.CASTILLO)

    def test_auditor_sin_hallazgos(self):
        game, a, t = self._montar(81221, programa=[paso("barajar"), LIBRE])
        self._jugar_con(game, t, a, lambda g: g.state.mover(
            a, Zone.CEMENTERIO, razon="fixture"))
        auditor = Auditor()
        auditor.revisar(game.state.log.events)
        self.assertEqual(auditor.hallazgos, [])


# ---------------------------------------------------------------------------
class DestruirCarta(unittest.TestCase):
    """`destruir.carta` (modo puntual) sobre `Game.destruir_varias`."""

    def test_destruye_la_carta_indicada(self):
        from myl.engine.efectos import destruir
        game = preparar(81300)
        a = aliado(game, 1, 1)
        otra = aliado(game, 1, 2)
        self.assertEqual(destruir(game, 0, carta=a.uid), [a.uid])
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIs(otra.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(game.elecciones)

    def test_respeta_indestructible_alcance_y_filtro(self):
        from myl.engine.efectos import destruir
        game = preparar(81301)
        a = aliado(game, 1, 1)
        a.texto_flags |= KW_INDESTRUCTIBLE
        propia = aliado(game, 0, 1)
        self.assertEqual(destruir(game, 0, carta=a.uid), [])
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        # `a="rival"` por defecto: una carta propia no está en alcance.
        self.assertEqual(destruir(game, 0, carta=propia.uid), [])
        self.assertEqual(destruir(game, 0, carta=propia.uid, a="todos"),
                         [propia.uid])
        fuera = aliado(game, 1, 1, Zone.CEMENTERIO)
        self.assertEqual(destruir(game, 0, carta=fuera.uid), [])
        self.assertEqual(destruir(game, 0, carta=99999), [])

    def test_no_destruye_una_carta_que_se_esta_jugando(self):
        from myl.engine.efectos import destruir
        game = preparar(81302)
        a = aliado(game, 1, 1)
        a.jugandose = True
        self.assertEqual(destruir(game, 0, carta=a.uid), [])
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)

    def test_n_distinto_de_uno_es_error(self):
        from myl.engine.efectos import destruir
        game = preparar(81303)
        a = aliado(game, 1, 1)
        with self.assertRaises(ValueError):
            destruir(game, 0, n=2, carta=a.uid)

    def test_programa_de_talisman_con_carta_literal(self):
        game = preparar(81304)
        a = aliado(game, 1, 1)
        t = poner(game, EXPULSAR, 0, Zone.MANO)
        declarar_resolucion(
            game, t, [{"v": "destruir", "params": {"carta": a.uid}}])
        oros(game, 0, 1)
        game.aplicar(Action.jugar(t.uid))
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIs(t.zona, Zone.CEMENTERIO)


# ---------------------------------------------------------------------------
# ECL-007 (adoptado 2026-10-06): precisión de CP-041.
# ---------------------------------------------------------------------------
def inmune(carta, flag):
    carta.texto_flags |= flag
    return carta


def fin(game):
    return eventos(game, "talisman_resolucion_finalizada")[-1]


class UmbralDeDeclaracion(unittest.TestCase):
    """Q2: candidatas inmunes elegibles; la configuración declarada debe
    resolver más de un 0 % en alguna parte (casos 4-8 y 15 del dictamen)."""

    def test_caso4_inmune_con_otra_parte_es_legal_y_falla_en_e(self):
        game = preparar(82001)
        a = inmune(aliado(game, 1, 1), KW_INDESTERRABLE)
        t = expulsar(game, programa=[paso("desterrar"), LIBRE])
        self.assertIn(Action.jugar(t.uid), jugables(game))
        mano = len(game.state.jugadores[0].mano)
        game.aplicar(Action.jugar(t.uid))
        self.assertFalse(game.elecciones)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        nv = eventos(game, "objetivo_no_vigente")
        self.assertEqual([e.datos["motivo"] for e in nv], ["inmunidad"])
        self.assertEqual(len(game.state.jugadores[0].mano), mano - 1 + 1)
        self.assertNotIn("sin_efecto", fin(game).datos)

    def test_caso5_inmune_sin_otra_parte_no_se_ofrece_ni_se_juega(self):
        game = preparar(82002)
        inmune(aliado(game, 1, 1), KW_INDESTRUCTIBLE)
        t = expulsar(game, programa=[paso("destruir")])
        self.assertEqual(jugables(game), [])
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))
        self.assertEqual(foto(game), antes)
        self.assertIs(t.zona, Zone.MANO)
        self.assertEqual(len(game.state.jugadores[0].oro_pagado), 0)
        self.assertEqual(eventos(game, "jugada_declarada"), [])

    def test_caso6_elegir_el_inmune_se_rechaza_y_el_otro_es_legal(self):
        game = preparar(82003)
        a = aliado(game, 1, 1)
        b = inmune(aliado(game, 1, 2), KW_INDESTRUCTIBLE)
        t = expulsar(game, programa=[paso("destruir")])
        self.assertIn(Action.jugar(t.uid), jugables(game))
        game.aplicar(Action.jugar(t.uid))
        self.assertEqual({tuple(x.uids) for x in game.acciones_legales(0)},
                         {(a.uid,)})
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.elegir_cartas([b.uid]))
        self.assertEqual(foto(game), antes)
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(len(game.state.jugadores[0].oro_pagado), 0)
        game.aplicar(Action.elegir_cartas([a.uid]))
        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIs(b.zona, Zone.LINEA_DEFENSA)

    def test_caso7_inmunidad_a_otro_verbo_no_impide_la_jugada(self):
        game = preparar(82004)
        a = inmune(aliado(game, 1, 1), KW_INDESTRUCTIBLE)
        t = expulsar(game, programa=[paso("desterrar")])
        self.assertIn(Action.jugar(t.uid), jugables(game))
        game.aplicar(Action.jugar(t.uid))
        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertEqual(eventos(game, "objetivo_no_vigente"), [])

    def test_inmune_elegible_si_otra_ranura_tiene_efecto(self):
        # La configuración declarada supera el umbral por la otra parte.
        game = preparar(82005)
        a = inmune(aliado(game, 1, 1), KW_INDESTRUCTIBLE)
        b = aliado(game, 1, 2)
        t = expulsar(game, programa=[paso("destruir", "o1"),
                                     paso("barajar", "o2")],
                     ranuras=[ranura("o1", filtro="coste_1_o_menos"),
                              ranura("o2", filtro="coste_2_o_menos",
                                     distinta_de=["o1"])])
        game.aplicar(Action.jugar(t.uid))
        self.assertFalse(game.elecciones)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(b.zona, Zone.CASTILLO)
        self.assertEqual(len(eventos(game, "objetivo_no_vigente")), 1)
        self.assertNotIn("sin_efecto", fin(game).datos)

    def test_caso13_cantidad_cero_obligatoria_vale_cero(self):
        game = preparar(82006)
        t = poner(game, EXPULSAR, 0, Zone.MANO)
        declarar_resolucion(
            game, t, [{"v": "robar", "params": {"n": 0}}])
        oros(game, 0, 1)
        self.assertEqual(jugables(game), [])
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))
        self.assertEqual(foto(game), antes)

    def test_no_puede_ser_objetivo_excluye_la_candidata(self):
        game = preparar(82007)
        a = aliado(game, 1, 1)
        b = aliado(game, 1, 2)
        game._no_puede_ser_objetivo = lambda inst, fuente: inst is a
        t = expulsar(game)
        game.aplicar(Action.jugar(t.uid))
        # `a` no es elegible: queda una sola candidata, se captura sin preguntar
        self.assertFalse(game.elecciones)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(b.zona, Zone.CASTILLO)

    def test_pureza_de_la_consulta_del_umbral(self):
        game = preparar(82008)
        inmune(aliado(game, 1, 1), KW_INDESTRUCTIBLE)
        aliado(game, 1, 2)
        t = expulsar(game, programa=[paso("destruir")])
        antes = foto(game)
        jugables(game)
        game.acciones_legales(0)
        game.acciones_legales(1)
        resolucion = game._validar_resolucion_talisman(
            t, 0, Zone.MANO, autorizado_por_efecto=False)
        self.assertEqual(resolucion["objetivos_declaracion"][0]["clave"], "o1")
        self.assertEqual(foto(game), antes)


class DistintaDe(unittest.TestCase):
    """Q3: cartas distintas dentro de una ranura; entre ranuras solo con
    `distinta_de`; sin él la misma carta puede ocupar dos ranuras."""

    def _dos(self, **kw_b):
        return [ranura("o1", filtro="coste_2_o_menos"),
                ranura("o2", filtro="coste_2_o_menos", **kw_b)]

    def test_validacion_de_distinta_de(self):
        casos = [
            self._dos(distinta_de="o1"),            # no es lista
            self._dos(distinta_de=["zz"]),          # ranura inexistente
            self._dos(distinta_de=["o2"]),          # a sí misma
            self._dos(distinta_de=[1]),
            [ranura("o1", distinta_de=["o2"]), ranura("o2")],  # hacia delante
        ]
        for i, ranuras in enumerate(casos):
            with self.subTest(i=i):
                game = preparar(82100 + i)
                aliado(game, 1, 1)
                aliado(game, 1, 2)
                t = expulsar(game, programa=[paso("barajar", "o1"),
                                             paso("barajar", "o2")],
                             ranuras=ranuras)
                antes = foto(game)
                self.assertEqual(jugables(game), [])
                with self.assertRaises(GameError):
                    game.aplicar(Action.jugar(t.uid))
                self.assertEqual(foto(game), antes)

    def test_caso9_la_uid_de_una_no_es_candidata_en_la_otra(self):
        game = preparar(82110)
        x, y = aliado(game, 1, 1), aliado(game, 1, 2)
        t = expulsar(game, programa=[paso("barajar", "o1"),
                                     paso("desterrar", "o2")],
                     ranuras=self._dos(distinta_de=["o1"]))
        game.aplicar(Action.jugar(t.uid))
        self.assertEqual(set(game.elecciones[0].candidatos), {x.uid, y.uid})
        game.aplicar(Action.elegir_cartas([x.uid]))
        # o2 queda con una sola candidata: se captura sin preguntar
        self.assertFalse(game.elecciones)
        self.assertIs(x.zona, Zone.CASTILLO)
        self.assertIs(y.zona, Zone.DESTIERRO)

    def test_caso9_una_sola_candidata_comun_no_se_ofrece(self):
        game = preparar(82111)
        aliado(game, 1, 1)
        t = expulsar(game, programa=[paso("barajar", "o1"),
                                     paso("desterrar", "o2")],
                     ranuras=self._dos(distinta_de=["o1"]))
        self.assertEqual(jugables(game), [])
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))
        self.assertEqual(foto(game), antes)

    def test_sin_distinta_de_una_sola_candidata_sirve_a_dos_ranuras(self):
        game = preparar(82112)
        x = aliado(game, 1, 1)
        t = expulsar(game, programa=[paso("desterrar", "o1"),
                                     paso("barajar", "o2")],
                     ranuras=self._dos())
        self.assertIn(Action.jugar(t.uid), jugables(game))
        game.aplicar(Action.jugar(t.uid))
        self.assertFalse(game.elecciones)
        declarados = eventos(game, "objetivos_declarados")[0].datos["objetivos"]
        self.assertEqual([o["uid"] for o in declarados], [x.uid, x.uid])

    def test_caso11_la_primera_parte_mueve_la_carta_y_la_segunda_falla(self):
        game = preparar(82113)
        x = aliado(game, 1, 1)
        t = expulsar(game, programa=[paso("desterrar", "o1"),
                                     paso("barajar", "o2")],
                     ranuras=self._dos())
        game.aplicar(Action.jugar(t.uid))
        self.assertIs(x.zona, Zone.DESTIERRO)
        nv = eventos(game, "objetivo_no_vigente")
        self.assertEqual([(e.datos["ref"], e.datos["motivo"]) for e in nv],
                         [("o2", "no_vigente")])
        self.assertNotIn("sin_efecto", fin(game).datos)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_dentro_de_una_ranura_las_cartas_son_distintas(self):
        game = preparar(82114)
        x, y = aliado(game, 1, 1), aliado(game, 1, 2)
        t = expulsar(game, programa=[paso("barajar")],
                     ranuras=[ranura(n=2, minimo=2,
                                     filtro="coste_2_o_menos")])
        game.aplicar(Action.jugar(t.uid))
        self.assertFalse(game.elecciones)   # n=2 con 2 candidatas: capturadas
        declarados = eventos(game, "objetivos_declarados")[0].datos["objetivos"]
        self.assertEqual(sorted(o["uid"] for o in declarados),
                         sorted([x.uid, y.uid]))
        self.assertIs(x.zona, Zone.CASTILLO)
        self.assertIs(y.zona, Zone.CASTILLO)


class SinEfectoEcl007(unittest.TestCase):
    """Q4: «sin efecto» = ninguna parte cumplida más de un 0 %."""

    def _fallar_todo(self, game, *cartas):
        def mutar(g):
            for c in cartas:
                g.state.mover(c, Zone.CEMENTERIO, razon="fixture")
        con_mutacion_antes_de_E(game, mutar)

    def test_hasta_cero_con_otra_parte_fallida_no_es_sin_efecto(self):
        game = preparar(82200)
        a = aliado(game, 1, 1)
        t = poner(game, PECADO, 0, Zone.MANO)
        declarar_resolucion(
            game, t, [paso("barajar", "o1"), paso("barajar", "o2")],
            objetivos_declaracion=[
                ranura("o1", filtro="coste_2_o_menos"),
                ranura("o2", de="cualquiera", filtro="no_oro", n=2,
                       minimo=0)])
        oros(game, 0, int(PECADO.coste_oro))
        self._fallar_todo(game, a)
        game.aplicar(Action.jugar(t.uid))
        # o1 se captura sola (una candidata obligatoria); en o2 se elige cero.
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual(game.elecciones[0].minimo, 0)
        game.aplicar(Action.elegir_cartas([]))
        self.assertEqual(len(eventos(game, "objetivo_no_vigente")), 1)
        self.assertNotIn("sin_efecto", fin(game).datos)

    def test_parte_libre_sin_cambio_no_cuenta_como_cumplida(self):
        game = preparar(82201)
        a = aliado(game, 1, 1)
        aliado(game, 1, 2)
        t = expulsar(game, programa=[paso("barajar"),
                                     {"v": "robar", "params": {"n": 0}}],
                     ranuras=[ranura(filtro="coste_2_o_menos")])
        self._fallar_todo(game, a)
        game.aplicar(Action.jugar(t.uid))
        game.aplicar(Action.elegir_cartas([a.uid]))
        self.assertTrue(fin(game).datos.get("sin_efecto"))
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_parte_libre_con_cambio_si_cuenta(self):
        game = preparar(82202)
        a = aliado(game, 1, 1)
        aliado(game, 1, 2)
        t = expulsar(game, programa=[paso("barajar"), LIBRE],
                     ranuras=[ranura(filtro="coste_2_o_menos")])
        self._fallar_todo(game, a)
        game.aplicar(Action.jugar(t.uid))
        game.aplicar(Action.elegir_cartas([a.uid]))
        self.assertNotIn("sin_efecto", fin(game).datos)

    def test_caso12_hasta_sin_candidatas_es_jugable_y_cumplido(self):
        game = preparar(82203)
        t = pecado(game, programa=[paso("barajar")])
        self.assertIn(Action.jugar(t.uid), jugables(game))
        rng = game.rng.getstate()
        game.aplicar(Action.jugar(t.uid))
        self.assertFalse(game.elecciones)
        self.assertEqual(game.rng.getstate(), rng)
        self.assertNotIn("sin_efecto", fin(game).datos)
        self.assertEqual(eventos(game, "objetivo_no_vigente"), [])
        self.assertIs(t.zona, Zone.CEMENTERIO)


class RanurasFueraDelJuego(unittest.TestCase):
    """Corrección técnica (Q4 / 08:646-651): Cementerio y Destierro se
    resuelven en la medida de lo posible; en juego se exigen los N."""

    def test_caso14_cementerio_con_menos_candidatas_que_n(self):
        game = preparar(82300)
        x = aliado(game, 1, 1, Zone.CEMENTERIO)
        y = aliado(game, 1, 2, Zone.CEMENTERIO)
        t = expulsar(game, programa=[paso("barajar")],
                     ranuras=[ranura(zonas=["cementerio"], n=3, minimo=3)])
        self.assertIn(Action.jugar(t.uid), jugables(game))
        game.aplicar(Action.jugar(t.uid))
        self.assertFalse(game.elecciones)   # obligatoriamente las 2
        self.assertIs(x.zona, Zone.CASTILLO)
        self.assertIs(y.zona, Zone.CASTILLO)
        self.assertNotIn("sin_efecto", fin(game).datos)

    def test_caso14_cero_candidatas_sin_otra_parte_no_es_jugable(self):
        game = preparar(82301)
        t = expulsar(game, programa=[paso("barajar")],
                     ranuras=[ranura(zonas=["cementerio"], n=3, minimo=3)])
        self.assertEqual(jugables(game), [])
        antes = foto(game)
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))
        self.assertEqual(foto(game), antes)

    def test_cero_candidatas_con_otra_parte_si_es_jugable(self):
        game = preparar(82302)
        t = expulsar(game, programa=[paso("barajar"), LIBRE],
                     ranuras=[ranura(zonas=["destierro"], n=2, minimo=2)])
        self.assertIn(Action.jugar(t.uid), jugables(game))
        game.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertNotIn("sin_efecto", fin(game).datos)

    def test_en_juego_sigue_exigiendo_los_n_objetivos(self):
        game = preparar(82303)
        aliado(game, 1, 1)
        t = expulsar(game, programa=[paso("barajar")],
                     ranuras=[ranura(n=2, minimo=2)])
        self.assertEqual(jugables(game), [])
        with self.assertRaises(GameError):
            game.aplicar(Action.jugar(t.uid))

    def test_cementerio_con_mas_candidatas_pregunta(self):
        game = preparar(82304)
        for c in (1, 2, 1):
            aliado(game, 1, c, Zone.CEMENTERIO)
        t = expulsar(game, programa=[paso("barajar")],
                     ranuras=[ranura(zonas=["cementerio"], n=2, minimo=2)])
        game.aplicar(Action.jugar(t.uid))
        self.assertEqual(len(game.elecciones), 1)
        self.assertEqual((game.elecciones[0].minimo,
                          game.elecciones[0].maximo), (2, 2))


if __name__ == "__main__":
    unittest.main()
