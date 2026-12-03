"""F3 etapa 4: Exhumar (DAR glosario 08:233-256; ECL-009 D2, D3, D7).

Mecanismo, con fixtures sobre cartas reales (sin tocar el catalogo):

* ``tiene_exhumar(inst)``: caracteristica de la copia (impresa o concedida).
* ``Game.exhumables(jugador)`` (pura) y la accion ``Action.jugar(uid,
  via_exhumar=True)`` que se ofrece en ``_acciones_jugar`` sin relajar los
  tiempos normales de juego del tipo de carta.
* ``MarcoJugada.exhumada``: un Talisman exhumado va al Destierro incluso si se
  anula; el destino que fija el anulador prevalece.
* Exhumar no admite coste alternativo («No se aplican los costes Alternativos»).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, Zone, colocar, def_de, eventos, partida,
)
from myl.engine import GameError  # noqa: E402
from myl.engine.cards import (  # noqa: E402
    EFECTO_KEYWORDS, EXP_FIN_TURNO, tiene_exhumar,
)
from myl.engine.keywords import KW_EXHUMAR  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from tests import test_anular as A  # noqa: E402
from tests.test_buscar_jugar_talismanes import oros  # noqa: E402

BAPHOMET = 68      # Aliado coste 2, Exhumar impreso (sin programa en el catalogo)
CASTIEL = 124      # Aliado sin Exhumar
AZAZEL = 133       # Aliado con coste alternativo (Botar dos)
HIJO = 242         # Talisman coste 1, Exhumar impreso
TROMPETA = 63      # Arma coste ? con Exhumar impreso


def prep(seed, turno_de=0, modo="solo_si_hay_respuesta"):
    return A.preparar(seed, turno_de, modo)


def cem(g, numero, dueno=0):
    return colocar(g, dueno, numero, Zone.CEMENTERIO)


def talisman_exhumable(g, numero=HIJO, dueno=0, programa=None):
    """Talisman real con Exhumar y una resolucion fixture (robar 1)."""
    t = cem(g, numero, dueno)
    g.habilidades[t.def_id] = {
        "nombre": "Fixture Exhumar",
        "resolucion_talisman": {
            "objetivos_declaracion": [],
            "programa": programa or [{"v": "robar", "params": {"n": 1}}],
        },
        "completo": False, "completo_carta": False,
    }
    return t


def conceder_exhumar(g, inst):
    g.state.agregar_efecto_temporal(
        inst, EFECTO_KEYWORDS, expiracion=EXP_FIN_TURNO, flags=KW_EXHUMAR)


class TieneExhumar(unittest.TestCase):
    def test_impresa(self):
        g = partida(1)
        self.assertTrue(tiene_exhumar(cem(g, BAPHOMET)))
        self.assertFalse(tiene_exhumar(cem(g, CASTIEL)))

    def test_concedida_mientras_dure(self):
        g = partida(2)
        c = cem(g, CASTIEL)
        conceder_exhumar(g, c)
        self.assertTrue(tiene_exhumar(c))
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(tiene_exhumar(c))


class ExhumarYSilencio(unittest.TestCase):
    """Una carta que perdio su habilidad no puede exhumarse (ECL-008 D1)."""

    def test_silenciada_por_nombre_no_es_exhumable(self):
        """Fuera del juego una carta solo pierde la habilidad por nombre (#234)."""
        from myl.engine.cards import EFECTO_SILENCIO_NOMBRE, EXP_PERMANENTE

        g = prep(17)
        b = cem(g, BAPHOMET)
        conceder_exhumar(g, b)
        self.assertEqual(g.exhumables(0), [b])
        alicia = colocar(g, 1, 234, Zone.LINEA_DEFENSA)
        g.state.agregar_efecto_temporal(
            alicia, EFECTO_SILENCIO_NOMBRE, expiracion=EXP_PERMANENTE,
            nombre=g.state.nombre_de(b))
        self.assertEqual(g.exhumables(0), [])


class Exhumables(unittest.TestCase):
    def test_ofrece_el_aliado_en_la_vigilia_propia(self):
        g = prep(10)
        b = cem(g, BAPHOMET)
        cem(g, CASTIEL)
        self.assertEqual(g.exhumables(0), [b])

    def test_solo_el_cementerio_propio(self):
        g = prep(11)
        cem(g, BAPHOMET, dueno=1)
        colocar(g, 0, BAPHOMET, Zone.MANO)
        self.assertEqual(g.exhumables(0), [])

    def test_concedida_por_efecto_cuenta(self):
        g = prep(12)
        c = cem(g, CASTIEL)
        self.assertEqual(g.exhumables(0), [])
        conceder_exhumar(g, c)
        self.assertEqual(g.exhumables(0), [c])

    def test_respeta_los_tiempos_normales(self):
        g = prep(13)
        cem(g, BAPHOMET)
        # turno del rival
        g.state.turno_de = g.state.activo = 1
        self.assertEqual(g.exhumables(0), [])
        g.state.turno_de = g.state.activo = 0
        # Guerra de Talismanes: un Aliado no se juega
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = 0
        self.assertEqual(g.exhumables(0), [])
        # Fase Final
        g.state.tp = TP.INICIO_FASE_FINAL
        self.assertEqual(g.exhumables(0), [])

    def test_talisman_si_en_la_guerra_con_prioridad(self):
        g = prep(14)
        t = talisman_exhumable(g)
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = 0
        self.assertEqual(g.exhumables(0), [t])
        g.state.prioridad = 1
        self.assertEqual(g.exhumables(0), [])

    def test_carta_jugandose_no_es_candidata(self):
        g = prep(15)
        b = cem(g, BAPHOMET)
        b.jugandose = True
        self.assertEqual(g.exhumables(0), [])

    def test_consulta_pura(self):
        g = prep(16)
        cem(g, BAPHOMET)
        oros(g, 0, 2)
        antes = A.foto(g)
        g.exhumables(0)
        g.acciones_legales(0)
        self.assertEqual(antes, A.foto(g))


class AccionesLegales(unittest.TestCase):
    def test_se_ofrece_si_se_puede_pagar(self):
        g = prep(20)
        b = cem(g, BAPHOMET)
        oros(g, 0, 2)
        self.assertIn(Action.jugar(b.uid, via_exhumar=True), g.acciones_legales(0))
        # y no la jugada ordinaria desde el Cementerio
        self.assertNotIn(Action.jugar(b.uid), g.acciones_legales(0))

    def test_no_se_ofrece_si_no_se_puede_pagar(self):
        g = prep(21)
        b = cem(g, BAPHOMET)
        oros(g, 0, 1)             # cuesta 2
        self.assertNotIn(Action.jugar(b.uid, via_exhumar=True), g.acciones_legales(0))

    def test_la_via_distingue_la_accion(self):
        a = Action.jugar(5)
        b = Action.jugar(5, via_exhumar=True)
        self.assertNotEqual(a, b)
        self.assertNotEqual(a.key(), b.key())
        self.assertIn("exhumar", str(b))
        self.assertNotIn("exhumar", str(a))
        self.assertFalse(a.via_exhumar)

    def test_la_misma_carta_en_mano_sigue_ofreciendose_normal(self):
        g = prep(22)
        m = colocar(g, 0, BAPHOMET, Zone.MANO)
        oros(g, 0, 2)
        self.assertIn(Action.jugar(m.uid), g.acciones_legales(0))
        self.assertNotIn(Action.jugar(m.uid, via_exhumar=True),
                         g.acciones_legales(0))

    def test_talisman_sin_resolucion_no_se_ofrece(self):
        g = prep(23)
        # #018 Guerra Celestial sigue sin entrada en el catalogo.
        t = cem(g, 18)
        oros(g, 0, 1)
        self.assertNotIn(Action.jugar(t.uid, via_exhumar=True),
                         g.acciones_legales(0))

    def test_arma_con_portador(self):
        g = prep(24)
        a = colocar(g, 0, CASTIEL, Zone.LINEA_DEFENSA)
        arma = cem(g, TROMPETA)
        oros(g, 0, int(def_de(TROMPETA).coste_oro or 0))
        self.assertIn(Action.jugar(arma.uid, a.uid, via_exhumar=True),
                      g.acciones_legales(0))


class JugarExhumado(unittest.TestCase):
    def test_aliado_entra_pagando_su_coste(self):
        g = prep(30)
        b = cem(g, BAPHOMET)
        oros(g, 0, 2)
        g.aplicar(Action.jugar(b.uid, via_exhumar=True))
        self.assertIs(b.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].oro_pagado), 2)
        dec = eventos(g, "jugada_declarada")[0]
        self.assertEqual(dec.datos["origen"], Zone.CEMENTERIO.value)
        self.assertIs(dec.datos.get("exhumada"), True)
        self.assertEqual(eventos(g, "carta_jugada")[0].datos["carta"], b.uid)

    def test_jugar_desde_cementerio_sin_via_exhumar_se_rechaza(self):
        g = prep(31)
        b = cem(g, BAPHOMET)
        oros(g, 0, 2)
        antes = A.foto(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(b.uid))
        self.assertEqual(antes, A.foto(g))

    def test_sin_la_habilidad_se_rechaza_antes_de_cobrar(self):
        g = prep(32)
        c = cem(g, CASTIEL)
        oros(g, 0, 2)
        antes = A.foto(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(c.uid, via_exhumar=True))
        self.assertEqual(antes, A.foto(g))

    def test_desde_la_mano_no_vale_via_exhumar(self):
        g = prep(33)
        m = colocar(g, 0, BAPHOMET, Zone.MANO)
        oros(g, 0, 2)
        antes = A.foto(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(m.uid, via_exhumar=True))
        self.assertEqual(antes, A.foto(g))

    def test_exhumar_no_admite_coste_alternativo(self):
        g = prep(34)
        z = cem(g, AZAZEL)
        conceder_exhumar(g, z)
        oros(g, 0, 1)
        antes = A.foto(g)
        with self.assertRaises(GameError):
            g.aplicar(Action.jugar(z.uid, sin_coste=True, via_exhumar=True))
        self.assertEqual(antes, A.foto(g))

    def test_azazel_exhumado_paga_su_oro_y_no_bota(self):
        g = prep(35)
        z = cem(g, AZAZEL)
        conceder_exhumar(g, z)
        oros(g, 0, 1)
        castillo = len(g.state.jugadores[0].castillo)
        g.aplicar(Action.jugar(z.uid, via_exhumar=True))
        self.assertIs(z.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[0].castillo), castillo)
        self.assertEqual(len(g.state.jugadores[0].oro_pagado), 1)

    def test_aliado_no_se_juega_en_la_guerra(self):
        g = prep(36)
        b = cem(g, BAPHOMET)
        oros(g, 0, 2)
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = 0
        antes = A.foto(g)
        with self.assertRaises(GameError):
            g._jugar_carta(0, b.uid, None, via_exhumar=True)
        self.assertEqual(antes, A.foto(g))

    def test_no_se_juega_el_cementerio_del_rival(self):
        g = prep(37)
        b = cem(g, BAPHOMET, dueno=1)
        oros(g, 0, 2)
        antes = A.foto(g)
        with self.assertRaises(GameError):
            g._jugar_carta(0, b.uid, None, via_exhumar=True)
        self.assertEqual(antes, A.foto(g))

    def test_arma_exhumada_se_equipa(self):
        g = prep(38)
        a = colocar(g, 0, CASTIEL, Zone.LINEA_DEFENSA)
        arma = cem(g, TROMPETA)
        oros(g, 0, int(def_de(TROMPETA).coste_oro or 0))
        g.aplicar(Action.jugar(arma.uid, a.uid, via_exhumar=True))
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertIn(arma.uid, a.armas)


class TalismanExhumado(unittest.TestCase):
    def test_va_al_destierro_al_resolverse(self):
        g = prep(40)
        t = talisman_exhumable(g)
        oros(g, 0, 1)
        g.aplicar(Action.jugar(t.uid, via_exhumar=True))
        self.assertIs(t.zona, Zone.DESTIERRO)
        self.assertEqual(len(eventos(g, "robar")), 1)
        self.assertEqual(len(g.state.jugadores[0].cementerio), 0)
        self.assertEqual(g.en_curso, [])

    def test_en_la_guerra_con_prioridad(self):
        g = prep(41)
        t = talisman_exhumable(g)
        oros(g, 0, 1)
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = 0
        g.state.pases_consecutivos = 0
        self.assertIn(Action.jugar(t.uid, via_exhumar=True), g.acciones_legales(0))
        g.aplicar(Action.jugar(t.uid, via_exhumar=True))
        self.assertIs(t.zona, Zone.DESTIERRO)

    def test_anulado_va_igualmente_al_destierro(self):
        g = prep(42, modo="siempre")
        t = talisman_exhumable(g)
        oros(g, 0, 1)
        a = A.anulador(g, 1)
        g.aplicar(Action.jugar(t.uid, via_exhumar=True))
        g.aplicar(Action.jugar(a.uid))
        A.pasar_ventanas(g)
        self.assertIs(t.zona, Zone.DESTIERRO)
        ev = eventos(g, "jugada_anulada")[0]
        self.assertEqual(ev.datos["destino"], Zone.DESTIERRO.value)
        self.assertEqual(eventos(g, "robar"), [])      # el efecto no corrio
        self.assertFalse(t.jugandose)
        self.assertEqual(g.state.jugadores[0].jugadas_este_turno, 1)

    def test_el_destino_que_fija_el_anulador_prevalece(self):
        g = prep(43, modo="siempre")
        t = talisman_exhumable(g)
        oros(g, 0, 1)
        a = A.anulador(g, 1, destino="cementerio")
        g.aplicar(Action.jugar(t.uid, via_exhumar=True))
        g.aplicar(Action.jugar(a.uid))
        A.pasar_ventanas(g)
        self.assertIs(t.zona, Zone.CEMENTERIO)

    def test_exhumada_gana_a_destino_si_anulado_cementerio(self):
        g = prep(44, modo="siempre")
        t = talisman_exhumable(g)
        g.habilidades[t.def_id]["resolucion_talisman"]["destino_si_anulado"] = (
            "cementerio")
        oros(g, 0, 1)
        a = A.anulador(g, 1)
        g.aplicar(Action.jugar(t.uid, via_exhumar=True))
        g.aplicar(Action.jugar(a.uid))
        A.pasar_ventanas(g)
        self.assertIs(t.zona, Zone.DESTIERRO)

    def test_destino_final_cementerio_declarado_no_vale_con_exhumar(self):
        """«Si es un Talisman, destierralo»: la via fija el Destierro."""
        g = prep(45)
        t = talisman_exhumable(g)
        g.habilidades[t.def_id]["resolucion_talisman"]["destino_final"] = (
            "cementerio")
        oros(g, 0, 1)
        g.aplicar(Action.jugar(t.uid, via_exhumar=True))
        self.assertIs(t.zona, Zone.DESTIERRO)

    def test_el_mismo_talisman_desde_la_mano_va_al_cementerio(self):
        g = prep(46)
        t = talisman_exhumable(g)
        g.state.mover(t, Zone.MANO, razon="prueba")
        oros(g, 0, 1)
        g.aplicar(Action.jugar(t.uid))
        self.assertIs(t.zona, Zone.CEMENTERIO)


class TalismanExhumadoConObjetivos(unittest.TestCase):
    """ECL-014 Q4: los objetivos de declaracion se eligen en el Paso A tambien
    para una carta exhumada (Exhumar solo cambia la zona de origen)."""

    def _montar(self, seed):
        g = prep(seed)
        t = cem(g, HIJO)
        g.habilidades[t.def_id] = {
            "nombre": "Fixture Exhumar con objetivos",
            "resolucion_talisman": {
                "objetivos_declaracion": [{
                    "clave": "o1", "clase": "carta", "zonas": ["en_juego"],
                    "de": "rival", "filtro": None, "n": 1, "minimo": 1}],
                "programa": [{"v": "barajar",
                              "params": {"carta": {"ref": "o1"}}}],
            },
            "completo": False, "completo_carta": False,
        }
        a = colocar(g, 1, CASTIEL, Zone.LINEA_DEFENSA)
        b = colocar(g, 1, AZAZEL, Zone.LINEA_DEFENSA)
        oros(g, 0, 1)
        return g, t, a, b

    def test_se_ofrece_por_exhumar(self):
        g, t, a, b = self._montar(60)
        self.assertIn(Action.jugar(t.uid, via_exhumar=True),
                      g.acciones_legales(0))

    def test_los_objetivos_se_eligen_en_el_paso_a_antes_de_pagar(self):
        g, t, a, b = self._montar(61)
        g.aplicar(Action.jugar(t.uid, via_exhumar=True))
        self.assertEqual(len(g.elecciones), 1)
        e = g.elecciones[0]
        self.assertEqual(set(e.candidatos), {a.uid, b.uid})
        self.assertIs(t.zona, Zone.CEMENTERIO)       # aun no declarada
        self.assertEqual(eventos(g, "jugada_declarada"), [])
        self.assertEqual(len(g.state.jugadores[0].oro_pagado), 0)
        g.aplicar(Action.elegir_cartas([b.uid]))
        self.assertFalse(g.elecciones)
        self.assertIs(b.zona, Zone.CASTILLO)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertIs(t.zona, Zone.DESTIERRO)        # exhumado: al Destierro
        self.assertEqual(len(eventos(g, "objetivos_declarados")), 1)
        self.assertTrue(eventos(g, "jugada_declarada")[0].datos.get("exhumada"))

    def test_sin_candidatas_no_se_ofrece_por_exhumar(self):
        g, t, a, b = self._montar(62)
        g.state.mover(a, Zone.CEMENTERIO, razon="prueba")
        g.state.mover(b, Zone.CEMENTERIO, razon="prueba")
        self.assertNotIn(Action.jugar(t.uid, via_exhumar=True),
                         g.acciones_legales(0))

    def test_desde_buscar_y_jugar_los_objetivos_siguen_sin_soportarse(self):
        g, t, a, b = self._montar(63)
        with self.assertRaises(GameError):
            g._validar_resolucion_talisman(
                t, 0, Zone.CEMENTERIO, autorizado_por_efecto=True)


class AliadoExhumadoAnulado(unittest.TestCase):
    def test_vuelve_al_cementerio_y_se_puede_reintentar(self):
        g = prep(50, modo="siempre")
        b = cem(g, BAPHOMET)
        oros(g, 0, 4)
        a = A.anulador(g, 1, filtro=None)
        g.aplicar(Action.jugar(b.uid, via_exhumar=True))
        g.aplicar(Action.jugar(a.uid))
        A.pasar_ventanas(g)
        self.assertIs(b.zona, Zone.CEMENTERIO)
        self.assertFalse(b.jugandose)
        self.assertEqual(g.en_curso, [])
        self.assertEqual(eventos(g, "jugada_anulada")[0].datos["destino"],
                         Zone.CEMENTERIO.value)
        # reintento: paga todo otra vez
        self.assertIn(Action.jugar(b.uid, via_exhumar=True), g.acciones_legales(0))
        g.aplicar(Action.jugar(b.uid, via_exhumar=True))
        A.pasar_ventanas(g)
        self.assertIs(b.zona, Zone.LINEA_DEFENSA)


if __name__ == "__main__":
    unittest.main()
