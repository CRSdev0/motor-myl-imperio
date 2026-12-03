"""F4 D.FILTRO + D.MOSTRAR: #198 Ragnarok.

Un test por clausula:

* entrada del catalogo con el texto EXACTO de la base;
* la condicion «todos tus Aliados son de la misma Raza» se cumple con Aliados
  que comparten Raza y NO se cumple con Razas distintas;
* con CERO Aliados la condicion no se cumple (decision conservadora, AMB-125);
* si se cumple, se Barajan TODOS los Aliados en juego (propios y rivales);
* cada jugador muestra de su Castillo hasta DOS Aliados de coste 2 o menos,
  sin revelar mas alla del segundo;
* de esos dos, uno elegido con el RNG determinista va a la Mano y el OTRO se
  JUEGA sin pagar su coste impreso;
* el resto de cartas reveladas se Baraja en el Castillo de su dueno;
* con una sola candidata se resuelve en la medida de lo posible: va a la Mano
  y no hay «otra» que jugar.

Interpretacion de IA (EDE), no ruling oficial. AMB-125.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, DB, PlantillaCartas, TP, Zone, colocar, def_de,
    definicion_libre, eventos, neutralizar, partida, relleno,
)
from myl.engine import condiciones as COND  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.efectos import revelar_repartir  # noqa: E402

P0, P1 = 0, 1
RAGNAROK = 198
FILTRO = "aliado_coste_2_o_menos"
MOTIVO = "ragnarok_reparto"


def montar(seed: int) -> "object":
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g


def aliado_neutro(g, definicion, jugador: int, zona=Zone.LINEA_DEFENSA):
    neutralizar(g, definicion)
    return colocar(g, jugador, definicion.numero, zona)


def aliados_misma_raza(g, *, n=2, coste_min=3, excluir=()):
    """``n`` Aliados reales de una MISMA Raza, neutros y de coste > 2."""
    excluidas = {getattr(x, "id", x) for x in excluir}
    grupos: dict[str, list] = {}
    for d in DB.by_type(CardType.ALIADO):
        if (d.id in excluidas or not d.raza_slug
                or d.texto_flags != 0
                or d.coste_oro is None or d.coste_oro < coste_min):
            continue
        grupos.setdefault(d.raza_slug, []).append(d)
    for raza in sorted(grupos):
        if len(grupos[raza]) >= n:
            elegidos = grupos[raza][:n]
            for d in elegidos:
                neutralizar(g, d)
            return raza, elegidos
    raise AssertionError("no hay Aliados de una misma Raza con coste > 2")


def aliado_otra_raza(g, raza: str, *, coste_min=3, excluir=()):
    excluidas = {getattr(x, "id", x) for x in excluir}
    evitar = {r for r in str(raza).split("/") if r}
    for d in DB.by_type(CardType.ALIADO):
        if (d.id in excluidas or not d.raza_slug
                or d.texto_flags != 0
                or d.coste_oro is None or d.coste_oro < coste_min):
            continue
        if evitar & set(F.razas_de(d)):
            continue
        neutralizar(g, d)
        return d
    raise AssertionError(f"no hay Aliado de Raza distinta de {raza!r}")


def bajo_coste(g, *, coste: int, excluir=()):
    """Definicion de Aliado inerte de coste exacto (para el reparto)."""
    d = definicion_libre(g, CardType.ALIADO, coste=coste, excluir=excluir)
    neutralizar(g, d)
    return d


def llenar_castillo(g, jugador: int, n: int, *, excluir=()) -> list:
    """Cartas no Aliado para que el Castillo no aporte candidatas extra."""
    return relleno(g, jugador, Zone.CASTILLO, n, tipo=CardType.TALISMAN,
                   excluir_numeros=excluir, permitir_conectadas=True)


def jugar_ragnarok(g, *, oro: int = 2):
    t = colocar(g, P0, RAGNAROK, Zone.MANO)
    for _ in range(oro):
        g.state.oro_de_prueba(P0)
    g.state.tp = TP.VIGILIA_LIBRE
    g.state.turno_de = g.state.activo = P0
    g.aplicar(Action.jugar(t.uid))
    return t


def resolver(g, limite=40):
    """Resuelve elecciones y ventanas de respuesta sin tomar decisiones de carta."""
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.tipo.value == "respuesta":
            g.aplicar(Action.no_responder())
            continue
        if e.tipo.value == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
            continue
        if e.tipo.value == "orden":
            libres = [u for u in e.candidatos if u not in e.eleccion_uids]
            g.aplicar(Action.elegir_orden(libres[0]))
            continue
        g.aplicar(Action.elegir_cartas(
            tuple(e.eleccion_uids) or tuple(e.candidatos[:e.maximo])))


def elegir_mano_y_jugada(g):
    """Devuelve las cartas que el reparto dejo en Mano y en juego."""
    mano = list(g.state.jugadores[P0].mano)
    linea = list(g.state.jugadores[P0].linea_defensa)
    return mano, linea


class Ragnarok198(PlantillaCartas):
    # ------------------------------------------------------------------
    # Entrada del catalogo
    # ------------------------------------------------------------------
    def test_c198_entrada_del_catalogo(self):
        e = self.assert_entrada(RAGNAROK, completo_carta=True)
        self.assertEqual(e["texto"], def_de(RAGNAROK).habilidad)
        programa = e["resolucion_talisman"]["programa"]
        self.assertEqual(len(programa), 3)
        condicional = programa[0]
        self.assertEqual(condicional["op"], "si")
        self.assertEqual(condicional["condicion"], {"tipo": "aliados_misma_raza"})
        pasos = condicional["entonces"]
        # Solo el barrido depende de la Raza; el reparto es incondicional.
        self.assertEqual([p["v"] for p in pasos], ["barajar"])
        self.assertEqual([p["v"] for p in programa[1:]],
                         ["revelar_repartir", "revelar_repartir"])
        barrido = pasos[0]["params"]
        self.assertEqual((barrido["objetivo"], barrido["filtro"]),
                         ("en_juego", "aliado"))
        self.assertIs(barrido["todas"], True)
        propio = programa[1]["params"]
        rival = programa[2]["params"]
        for params, de in ((propio, "propio"), (rival, "oponente")):
            self.assertEqual(params["de"], de)
            self.assertEqual(params["n"], 2)
            self.assertEqual(params["filtro"], FILTRO)
            self.assertEqual(params["destino"], "mano")
            self.assertIs(params["jugar_resto_sin_coste"], True)
            self.assertIs(params["al_azar"], True)
            self.assertIs(params["barajar_resto"], True)
            self.assertEqual(params["motivo"], MOTIVO)

    # ------------------------------------------------------------------
    # Condicion «todos tus Aliados son de la misma Raza»
    # ------------------------------------------------------------------
    def test_c198_condicion_misma_raza_se_cumple(self):
        g = montar(19801)
        raza, mismos = aliados_misma_raza(g)
        for d in mismos:
            aliado_neutro(g, d, P0)
        self.assertTrue(COND.evaluar(
            g, P0, {"tipo": "aliados_misma_raza"}))
        # Un Aliado de otra Raza rompe la condicion.
        otro = aliado_otra_raza(g, raza)
        aliado_neutro(g, otro, P0)
        self.assertFalse(COND.evaluar(
            g, P0, {"tipo": "aliados_misma_raza"}))

    def test_c198_condicion_distinta_raza_no_baraja_pero_si_reparte(self):
        g = montar(19802)
        raza, mismos = aliados_misma_raza(g)
        dragon = aliado_neutro(g, mismos[0], P0)
        eterno = aliado_neutro(g, aliado_otra_raza(g, raza), P0)
        llenar_castillo(g, P0, 4)
        t = jugar_ragnarok(g)
        resolver(g)
        self.assertIs(dragon.zona, Zone.LINEA_DEFENSA)
        self.assertIs(eterno.zona, Zone.LINEA_DEFENSA)
        # La segunda oracion no depende de la condicion: cada jugador reparte.
        self.assertTrue(eventos(g, "mostrar_carta"))
        self.assertIs(t.zona, Zone.CEMENTERIO)
        # La condicion fallida queda auditada.
        self.assertTrue(any(
            e.tipo == "condicion" and e.datos.get("cumple") is False
            for e in g.state.log.events))

    def test_c198_condicion_sin_aliados_no_se_cumple(self):
        # Decision conservadora (AMB-125): «todos los Aliados que controlas»
        # presupone controlar al menos uno, igual que `solo_controlas_aliados`.
        g = montar(19803)
        self.assertFalse(COND.evaluar(
            g, P0, {"tipo": "aliados_misma_raza"}))
        self.assertFalse(COND.evaluar(
            g, P0, {"tipo": "aliados_misma_raza", "n": 2}))
        llenar_castillo(g, P0, 4)
        jugar_ragnarok(g)
        resolver(g)
        # Sin Aliados no se cumple la condicion (no baraja), pero el reparto
        # de cada jugador sigue resolviendose.
        self.assertTrue(eventos(g, "mostrar_carta"))

    # ------------------------------------------------------------------
    # Baraja TODOS los Aliados en juego (propios y rivales)
    # ------------------------------------------------------------------
    def test_c198_baraja_todos_los_aliados_en_juego(self):
        g = montar(19804)
        raza, mismos = aliados_misma_raza(g)
        mios = [aliado_neutro(g, d, P0) for d in mismos]
        suyo = aliado_neutro(g, aliado_otra_raza(g, raza), P1)
        llenar_castillo(g, P0, 5)
        llenar_castillo(g, P1, 5)
        jugar_ragnarok(g)
        resolver(g)
        for carta in mios:
            self.assertIs(carta.zona, Zone.CASTILLO)
            self.assertIn(carta, g.state.jugadores[P0].castillo)
        self.assertIs(suyo.zona, Zone.CASTILLO)
        self.assertIn(suyo, g.state.jugadores[P1].castillo)

    # ------------------------------------------------------------------
    # Muestra hasta DOS Aliados de coste 2 o menos
    # ------------------------------------------------------------------
    def _castillo_ordenado(self, g, seed=19805):
        """Castillo con dos candidatas y una tercera que NO debe revelarse."""
        d1 = bajo_coste(g, coste=1)
        d2 = bajo_coste(g, coste=2, excluir=(d1,))
        d3 = bajo_coste(g, coste=1, excluir=(d1, d2))
        no_aliado = definicion_libre(g, CardType.TALISMAN)
        alto = definicion_libre(g, CardType.ALIADO, coste=3,
                                excluir=(d1, d2, d3))
        neutralizar(g, alto)
        # Orden fisico de revelacion: no-Aliado, candidata, Aliado alto,
        # candidata, candidata que no debe llegar a mostrarse.
        c0 = colocar(g, P0, no_aliado.numero, Zone.CASTILLO)
        c1 = colocar(g, P0, d1.numero, Zone.CASTILLO)
        c2 = colocar(g, P0, alto.numero, Zone.CASTILLO)
        c3 = colocar(g, P0, d2.numero, Zone.CASTILLO)
        c4 = colocar(g, P0, d3.numero, Zone.CASTILLO)
        return c0, c1, c2, c3, c4

    def test_c198_revela_hasta_dos_candidatas_y_no_mas(self):
        g = montar(19806)
        c0, c1, c2, c3, c4 = self._castillo_ordenado(g)
        resultado = revelar_repartir(
            g, P0, de="propio", n=2, filtro=FILTRO, destino="mano",
            jugar_resto_sin_coste=True, al_azar=True,
            barajar_resto=True, motivo=MOTIVO,
        )
        self.assertEqual(resultado["reveladas"],
                         [c0.uid, c1.uid, c2.uid, c3.uid])
        self.assertNotIn(c4.uid, resultado["reveladas"])
        self.assertEqual(len(eventos(g, "mostrar_carta")), 4)
        self.assertIs(c4.zona, Zone.CASTILLO)
        # Una de las dos candidatas va a la Mano y la otra se Juega.
        en_mano = [c for c in (c1, c3) if c.zona is Zone.MANO]
        en_juego = [c for c in (c1, c3) if c.zona is Zone.LINEA_DEFENSA]
        self.assertEqual(len(en_mano), 1)
        self.assertEqual(len(en_juego), 1)
        self.assertEqual(resultado["elegida_mano"], en_mano[0].uid)
        self.assertEqual(resultado["jugadas"], [en_juego[0].uid])

    def test_c198_el_otro_se_juega_sin_pagar_su_coste(self):
        g = montar(19807)
        c0, c1, c2, c3, c4 = self._castillo_ordenado(g)
        for _ in range(5):
            g.state.oro_de_prueba(P0)
        antes = g.state.jugadores[P0].n_oro_total("")
        resultado = revelar_repartir(
            g, P0, de="propio", n=2, filtro=FILTRO, destino="mano",
            jugar_resto_sin_coste=True, al_azar=True,
            barajar_resto=True, motivo=MOTIVO,
        )
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), antes)
        jugada = next(c for c in (c1, c3)
                      if c.uid in resultado["jugadas"])
        self.assertIs(jugada.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(jugada.jugada_sin_coste_impreso)
        self.assertTrue(any(
            e.tipo == "jugada_sin_coste" and e.datos.get("carta") == jugada.uid
            for e in g.state.log.events))

    # ------------------------------------------------------------------
    # Resto se Baraja
    # ------------------------------------------------------------------
    def test_c198_el_resto_se_baraja(self):
        g = montar(19808)
        c0, c1, c2, c3, c4 = self._castillo_ordenado(g)
        resultado = revelar_repartir(
            g, P0, de="propio", n=2, filtro=FILTRO, destino="mano",
            jugar_resto_sin_coste=True, al_azar=True,
            barajar_resto=True, motivo=MOTIVO,
        )
        self.assertTrue(resultado["barajado"])
        self.assertTrue(any(
            e.tipo == "barajar_castillo"
            and e.datos.get("razon") == MOTIVO
            for e in g.state.log.events))
        # Las reveladas que no se movieron siguen en el Castillo.
        for carta in (c0, c2, c4):
            self.assertIs(carta.zona, Zone.CASTILLO)

    # ------------------------------------------------------------------
    # Integracion: los dos jugadores revelan, uno a la Mano y otro en juego
    # ------------------------------------------------------------------
    def test_c198_cada_jugador_reparte_su_castillo(self):
        g = montar(19809)
        _raza, mismos = aliados_misma_raza(g)
        for d in mismos:
            aliado_neutro(g, d, P0)
        d1 = bajo_coste(g, coste=1)
        d2 = bajo_coste(g, coste=2, excluir=(d1,))
        colocar(g, P0, d1.numero, Zone.CASTILLO)
        colocar(g, P0, d2.numero, Zone.CASTILLO)
        e1 = bajo_coste(g, coste=1, excluir=(d1, d2))
        e2 = bajo_coste(g, coste=2, excluir=(d1, d2, e1))
        colocar(g, P1, e1.numero, Zone.CASTILLO)
        colocar(g, P1, e2.numero, Zone.CASTILLO)
        llenar_castillo(g, P0, 4)
        llenar_castillo(g, P1, 4)
        t = jugar_ragnarok(g)
        resolver(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(len(g.state.jugadores[P1].mano), 1)
        self.assertEqual(len(g.state.jugadores[P0].linea_defensa), 1)
        self.assertEqual(len(g.state.jugadores[P1].linea_defensa), 1)
        for jugador in (P0, P1):
            carta = g.state.jugadores[jugador].linea_defensa[0]
            self.assertLessEqual(DB.get(carta.def_id).coste_oro, 2)
            self.assertTrue(carta.jugada_sin_coste_impreso)
        # El controlador pago SOLO el coste impreso del Talisman (2); la
        # jugada gratuita del Aliado no consumio Oro de nadie.
        self.assertEqual(g.state.jugadores[P0].n_oro_total(""), 0)
        self.assertEqual(g.state.jugadores[P1].n_oro_total(""), 0)
        self.assertEqual(len(eventos(g, "jugada_sin_coste")), 2)
        # Orden: primero el controlador, despues el rival.
        castillos = [e.datos.get("castillo") for e in eventos(g, "mostrar_resuelto")
                     if e.datos.get("motivo") == MOTIVO]
        self.assertEqual(castillos, [P0, P1])
        # «Baraja el resto» se aplica al Castillo de CADA jugador.
        self.assertGreaterEqual(
            len([e for e in eventos(g, "barajar_castillo")
                 if e.datos.get("razon") == MOTIVO]), 2)

    def test_c198_una_sola_candidata_va_a_la_mano(self):
        g = montar(19810)
        d1 = bajo_coste(g, coste=1)
        llenar_castillo(g, P0, 3)
        unica = colocar(g, P0, d1.numero, Zone.CASTILLO)
        resultado = revelar_repartir(
            g, P0, de="propio", n=2, filtro=FILTRO, destino="mano",
            jugar_resto_sin_coste=True, al_azar=True,
            barajar_resto=True, motivo=MOTIVO,
        )
        self.assertIs(unica.zona, Zone.MANO)
        self.assertEqual(resultado["elegida_mano"], unica.uid)
        self.assertEqual(resultado["jugadas"], [])
        self.assertEqual(g.state.jugadores[P0].linea_defensa, [])


if __name__ == "__main__":
    unittest.main()
