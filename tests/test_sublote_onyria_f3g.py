"""Sublote F3-G de Onyria (cierre 100% Fase F3): 9 diseños únicos (10 fichas).

Cubre:
* 3019 Lupin (Aliado) — G1 / AMB-450
* 3044 Nemo (Aliado)
* 3068 Lucha de Saurios (Talismán) — G2 / AMB-451
* 3149 / 3248 A Través del Espejo (Talismán, base + Foil)
* 3329 H.P. Lovecraft (Talismán)
* 3338 Desafío de Humpty Dumpty (Talismán) — G3 / AMB-452
* 3339 Comité de Animales (Talismán)
* 3346 Capa de Invisibilidad (Talismán)
* 3359 Yelmo de Mambrino (Arma)
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as EF  # noqa: E402
from myl.engine import keywords as K  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402
from myl.engine.marcos import MarcoJugada  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activaciones_onyria, colocar_onyria,
    entrada_de_onyria, partida_onyria,
)

P0, P1 = 0, 1
ORO_SIN = 3306            # Oro sin habilidad
ALIADO_C0 = 3040          # Devil Owl (Aliado coste 0)
ALIADO_C1 = 3022          # Sombrerero Loco (Aliado coste 1)
ALIADO_C2 = 3005          # Peter Pan (Aliado coste 2)
ALIADO_C3 = 3002          # Sherlock Holmes (Aliado coste 3)
ALIADO_C4 = 3003          # Padre Dagon (Aliado coste 4)
ALIADO_FURIA = 3006       # Dhampir (Aliado coste 2, Furia)
ALIADO_EXHUMAR = 3001     # El Monstruo (Aliado coste 3, Exhumar)
ALIADO_ACT_C2 = 3007      # Alicia (Aliado coste 2 con activada)
ALIADO_DINO = 3042        # Dinosaurio Megalosaurus (Dinosaurio coste 2)
TOTEM_C2 = 3013           # Transilvania (Tótem coste 2)
ARMA_C1 = 3012            # Estaca (Arma coste 1)
TALISMAN_C1 = 3384        # Ciempiés SP (Talismán coste 1)
ANULAR_C1 = 3341          # Jurado Descontento (Talismán coste 1, Anular)
PREVENIR_C1 = 3023        # Hook (Aliado coste 1, Prevenir)
PREVENIR_C2 = 3025        # Van Helsing (Aliado coste 2, Prevenir)

FICHAS_F3G = (
    3019,
    3044,
    3068,
    3149, 3248,
    3329,
    3338,
    3339,
    3346,
    3359,
)


def _oros(g, jugador, n=1):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _relleno_castillos(g, n=5):
    for _ in range(n):
        colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)


def _neutralizar(g, inst):
    g.habilidades.pop(inst.def_id, None)
    g.continuas_declaradas.pop(inst.def_id, None)
    g.restricciones_declaradas.pop(inst.def_id, None)


def _vigilia(g, jugador=P0, turno=2):
    g.state.turno = turno
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


def _colocar_aliado_listo(g, jugador, def_id, zona=Zone.LINEA_DEFENSA, turno_entrada=1):
    c = colocar_onyria(g, jugador, def_id, zona)
    c.turno_entrada_juego = turno_entrada
    return c


def _pasar_respuestas(g, max_pasos=20):
    for _ in range(max_pasos):
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        else:
            break


def _cerrar_ventanas(g, max_pasos=40):
    for _ in range(max_pasos):
        if not g.elecciones:
            return
        p = g.elecciones[0]
        if p.tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        elif p.tipo.name == "OPCION" and p.opciones:
            g.aplicar(Action.elegir_opcion(p.opciones[0]))
        elif p.tipo.name == "CARTAS":
            uids = list(p.candidatos[: p.minimo]) if p.minimo else []
            g.aplicar(Action.elegir_cartas(uids))
        else:
            break


def _clave_de(g, fuente, acc):
    decls = g._activadas_de(fuente)
    idx = 0 if acc.objetivo is None else acc.objetivo
    return decls[idx].get("clave") if isinstance(idx, int) and 0 <= idx < len(decls) else None


def _activar(g, jugador, fuente, clave):
    acts = [
        a for a in activaciones_onyria(g, fuente, jugador)
        if _clave_de(g, fuente, a) == clave
    ]
    assert acts, f"No se encontró activación {clave!r} para {fuente}"
    g.aplicar(acts[0])


def _oro_virtual_total(g, jugador):
    return int(g.state.jugadores[jugador].oro_virtual)


class TestF3GIntegridad(unittest.TestCase):
    """Verifica fichas F3-G completas salvo las dos parciales de Espejo."""

    def test_fichas_f3g_completas_y_variante_paritaria(self):
        for cid in FICHAS_F3G:
            ent = entrada_de_onyria(cid)
            if cid in (3149, 3248):
                # Partial capability audit: do not certify every eligible donor.
                self.assertIs(ent.get("completo"), False)
                self.assertIs(ent.get("completo_carta"), False)
                self.assertTrue(ent["pendiente"].startswith("Parcial:"))
                self.assertTrue(ent["resolucion_talisman"])
            else:
                self.assertTrue(ent.get("completo"), f"#{cid} completo debe ser True")
                self.assertTrue(ent.get("completo_carta"), f"#{cid} completo_carta debe ser True")
        base = entrada_de_onyria(3149)
        foil = entrada_de_onyria(3248)
        self.assertEqual(base["resolucion_talisman"], foil["resolucion_talisman"])


class TestC3019Lupin(unittest.TestCase):
    """#3019 Lupin (Aliado) — G1 / AMB-450."""

    def test_c3019_etb_convierte_hasta_dos_cartas_suma_3_en_armas_y_porta(self):
        g = partida_onyria(seed=101)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g)
        _oros(g, P0, 5)
        lupin = colocar_onyria(g, P0, 3019, Zone.MANO)
        portador_extra = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, portador_extra)
        rival_c1 = _colocar_aliado_listo(g, P1, ALIADO_C1)
        _neutralizar(g, rival_c1)
        rival_c2 = _colocar_aliado_listo(g, P1, ALIADO_C2)
        _neutralizar(g, rival_c2)
        rival_c4 = _colocar_aliado_listo(g, P1, ALIADO_C4)
        _neutralizar(g, rival_c4)

        g.aplicar(Action.jugar(lupin.uid))
        _pasar_respuestas(g)
        # Dispara ETB opcional: aceptamos
        if g.elecciones and g.elecciones[0].candidatos == (-1,):
            g.aplicar(Action.elegir_cartas([-1]))
            _pasar_respuestas(g)
        elif g.elecciones and g.elecciones[0].tipo.name == "OPCION":
            g.aplicar(Action.elegir_opcion(g.elecciones[0].opciones[0]))
            _pasar_respuestas(g)

        self.assertTrue(g.elecciones)
        pend = g.elecciones[0]
        self.assertIn(rival_c1.uid, pend.candidatos)
        self.assertIn(rival_c2.uid, pend.candidatos)
        self.assertNotIn(rival_c4.uid, pend.candidatos)  # coste 4 > 3

        # Elegimos rival_c1 (coste 1) + rival_c2 (coste 2) -> suma 3 <= 3
        g.aplicar(Action.elegir_cartas([rival_c1.uid, rival_c2.uid]))
        if g.elecciones and g.elecciones[0].parametro == "portador":
            g.aplicar(Action.elegir_cartas([lupin.uid]))
        _cerrar_ventanas(g)

        self.assertIs(g.state.tipo_efectivo(rival_c1), CardType.ARMA)
        self.assertIs(g.state.tipo_efectivo(rival_c2), CardType.ARMA)
        self.assertTrue(C.silenciada(g, rival_c1))
        self.assertTrue(C.silenciada(g, rival_c2))
        self.assertEqual(rival_c1.controller, P0)
        self.assertEqual(rival_c2.controller, P0)
        self.assertEqual(len(lupin.armas), 1)
        self.assertEqual(len(portador_extra.armas), 1)

    def test_c3019_ataque_convierte_oro_coste_cero_y_respeta_tope_armas(self):
        g = partida_onyria(seed=102)
        _vigilia(g, P0, turno=3)
        _relleno_castillos(g)
        lupin = _colocar_aliado_listo(g, P0, 3019)
        oro_rival = colocar_onyria(g, P1, ORO_SIN, Zone.RESERVA_ORO)
        rival_c3 = _colocar_aliado_listo(g, P1, ALIADO_C3)
        _neutralizar(g, rival_c3)

        # Con solo 1 Aliado propio (Lupin, capacidad 1), no puede elegir 2 cartas
        EF.convertir_en_armas_y_portar(
            g, P0, n=2, suma_coste_max=3, hasta=True, fuente=lupin,
        )
        pend = g.elecciones[0]
        # Oro vale 0 + rival_c3 vale 3 -> suma 3, pero capacidad libre es 1
        self.assertFalse(pend.validador_eleccion([oro_rival.uid, rival_c3.uid]))
        # Elegir solo el Oro (coste 0) sí es válido y se porta en Lupin
        self.assertTrue(pend.validador_eleccion([oro_rival.uid]))
        g.aplicar(Action.elegir_cartas([oro_rival.uid]))
        if g.elecciones and g.elecciones[0].eleccion_uids == (oro_rival.uid,):
            g.aplicar(Action.elegir_cartas([oro_rival.uid]))
        _cerrar_ventanas(g)
        self.assertIs(g.state.tipo_efectivo(oro_rival), CardType.ARMA)
        self.assertIn(oro_rival.uid, lupin.armas)

    def test_c3019_vigilia_oponente_no_puede_jugar_talismanes_con_arma(self):
        g = partida_onyria(seed=103)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g)
        _oros(g, P1, 3)
        lupin = _colocar_aliado_listo(g, P0, 3019)
        tal = colocar_onyria(g, P1, TALISMAN_C1, Zone.MANO)

        # Sin Armas controladas ni jugadas en turno anterior -> sin restricción de jugar
        self.assertEqual(C.restricciones_sobre_jugador(g, P1, "jugar"), [])

        # Al controlar un Arma (portada en Lupin) en Vigilia de P0 -> P1 NO puede jugar Talismanes
        arma = colocar_onyria(g, P0, ARMA_C1, Zone.LINEA_DEFENSA)
        lupin.armas.append(arma.uid)
        g.state._armas_version += 1
        self.assertTrue(bool(C.restricciones_sobre_jugador(g, P1, "jugar")))
        ok_con, _ = g.puede_jugar_carta(P1, tal, sin_coste=True)
        self.assertFalse(ok_con)

        # En Guerra de Talismanes (fuera de Vigilia) la restricción no aplica
        g.state.tp = TP.GUERRA_TALISMANES
        self.assertEqual(C.restricciones_sobre_jugador(g, P1, "jugar"), [])

    def test_c3019_vigilia_oponente_limite_una_habilidad_con_historial_arma(self):
        g = partida_onyria(seed=104)
        _vigilia(g, P0, turno=3)
        _relleno_castillos(g)
        _colocar_aliado_listo(g, P0, 3019)
        g.state.turno = 1
        arma_hist = colocar_onyria(g, P0, ARMA_C1, Zone.CEMENTERIO)
        g.state.registrar_historial(P0, "jugada", inst=arma_hist)
        g.state.turno = 3

        restrs = C.restricciones_sobre_jugador(g, P1, "limite_habilidades")
        self.assertTrue(any(getattr(r, "n", None) == 1 for r in restrs))
        g.state.turno_de = g.state.activo = P1
        restrs_p1 = C.restricciones_sobre_jugador(g, P1, "limite_habilidades")
        self.assertFalse(any(getattr(r, "n", None) == 1 for r in restrs_p1))


class TestC3044Nemo(unittest.TestCase):
    """#3044 Nemo (Aliado)."""

    def test_c3044_etb_busca_arma_en_castillo_o_cementerio(self):
        g = partida_onyria(seed=201)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g)
        _oros(g, P0, 5)
        nemo = colocar_onyria(g, P0, 3044, Zone.MANO)
        arma_cem = colocar_onyria(g, P0, ARMA_C1, Zone.CEMENTERIO)

        g.aplicar(Action.jugar(nemo.uid))
        _pasar_respuestas(g)
        if g.elecciones and g.elecciones[0].tipo.name == "OPCION":
            g.aplicar(Action.elegir_opcion("cementerio_propio"))
            _pasar_respuestas(g)
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([arma_cem.uid]))
        _cerrar_ventanas(g)
        self.assertIs(arma_cem.zona, Zone.MANO)

    def test_c3044_disparada_salida_muestra_arma_y_pone_en_juego_como_aliado_f2(self):
        g = partida_onyria(seed=202)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g)
        _colocar_aliado_listo(g, P0, 3044)
        arma_mano = colocar_onyria(g, P0, ARMA_C1, Zone.MANO)
        totem_rival = colocar_onyria(g, P1, TOTEM_C2, Zone.LINEA_APOYO)
        _neutralizar(g, totem_rival)

        g.destruir(totem_rival, razon="efecto")
        for _ in range(20):
            if not g.elecciones:
                break
            p = g.elecciones[0]
            if p.tipo.name == "RESPUESTA":
                g.aplicar(Action.no_responder())
            elif p.tipo.name == "OPCION":
                g.aplicar(Action.elegir_opcion(p.opciones[0]))
            elif p.tipo.name == "CARTAS":
                if p.candidatos and all(c < 0 for c in p.candidatos):
                    g.aplicar(Action.elegir_cartas(list(p.candidatos)))
                elif arma_mano.uid in p.candidatos:
                    g.aplicar(Action.elegir_cartas([arma_mano.uid]))
                else:
                    g.aplicar(Action.elegir_cartas(list(p.candidatos[: p.minimo])))
            else:
                break

        self.assertIs(totem_rival.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(totem_rival.controller, P0)
        self.assertIs(g.state.tipo_efectivo(totem_rival), CardType.ALIADO)
        self.assertEqual(g.fuerza_efectiva(totem_rival), 2)
        self.assertTrue(C.silenciada(g, totem_rival))
        self.assertIs(arma_mano.zona, Zone.MANO)


class TestC3068LuchaDeSaurios(unittest.TestCase):
    """#3068 Lucha de Saurios (Talismán) — G2 / AMB-451."""

    def test_c3068_busca_dinosaurio_baraja_rival_y_juega_primera_botada_gratis(self):
        g = partida_onyria(seed=301)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g, 3)
        _oros(g, P0, 5)
        saurios = colocar_onyria(g, P0, 3068, Zone.MANO)
        dino = colocar_onyria(g, P0, ALIADO_DINO, Zone.CASTILLO)
        objetivo_rival = _colocar_aliado_listo(g, P1, ALIADO_C2)
        _neutralizar(g, objetivo_rival)

        g.aplicar(Action.jugar(saurios.uid))
        _pasar_respuestas(g)
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([dino.uid]))
        _cerrar_ventanas(g)

        self.assertIs(saurios.zona, Zone.DESTIERRO)
        self.assertIs(dino.zona, Zone.MANO)
        self.assertIs(objetivo_rival.zona, Zone.CASTILLO)
        self.assertTrue(any(
            m["nombre"] == g.state.nombre_de(objetivo_rival).casefold()
            and not m["usada"]
            for m in g.state.jugar_primera_botada_nombre
        ))

        copia1 = colocar_onyria(g, P1, ALIADO_C2, Zone.CASTILLO)
        copia2 = colocar_onyria(g, P1, ALIADO_C2, Zone.CASTILLO)
        _neutralizar(g, copia1)
        _neutralizar(g, copia2)
        g.state.jugadores[P1].castillo.remove(copia1)
        g.state.jugadores[P1].castillo.remove(copia2)
        g.state.jugadores[P1].castillo.appendleft(copia2)
        g.state.jugadores[P1].castillo.appendleft(copia1)

        EF.botar(g, P0, n=2, a="rival")
        ofrecidas = [p for p in g.elecciones if p.clave.startswith("jugar_primera_botada:")]
        self.assertEqual(len(ofrecidas), 1)
        self.assertEqual(ofrecidas[0].candidatos, (copia1.uid,))
        g.aplicar(Action.elegir_cartas([copia1.uid]))
        _cerrar_ventanas(g)

        self.assertIs(copia1.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(copia1.controller, P0)
        self.assertIs(copia2.zona, Zone.CEMENTERIO)

    def test_c3068_exhumar_y_segunda_botada_no_se_ofrece_si_declina_primera(self):
        g = partida_onyria(seed=302)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g, 3)
        _oros(g, P0, 5)
        saurios = colocar_onyria(g, P0, 3068, Zone.CEMENTERIO)
        self.assertTrue(bool(C.keywords_con_auras(g, saurios) & K.KW_EXHUMAR))
        objetivo_rival = _colocar_aliado_listo(g, P1, ALIADO_C1)
        _neutralizar(g, objetivo_rival)

        g.aplicar(Action.jugar(saurios.uid, via_exhumar=True))
        _pasar_respuestas(g)
        # buscar Dinosaurio (no hay -> 0), luego barajar objetivo_rival (1 candidata -> auto)
        _cerrar_ventanas(g)
        self.assertIs(saurios.zona, Zone.DESTIERRO)

        copia1 = colocar_onyria(g, P1, ALIADO_C1, Zone.CASTILLO)
        copia2 = colocar_onyria(g, P1, ALIADO_C1, Zone.CASTILLO)
        g.state.jugadores[P1].castillo.remove(copia1)
        g.state.jugadores[P1].castillo.remove(copia2)
        g.state.jugadores[P1].castillo.appendleft(copia2)
        g.state.jugadores[P1].castillo.appendleft(copia1)

        EF.botar(g, P0, n=1, a="rival")
        g.aplicar(Action.elegir_cartas([]))
        _cerrar_ventanas(g)
        self.assertIs(copia1.zona, Zone.CEMENTERIO)

        EF.botar(g, P0, n=1, a="rival")
        self.assertFalse(any(p.clave.startswith("jugar_primera_botada:") for p in g.elecciones))


class TestC3149Y3248ATravesDelEspejo(unittest.TestCase):
    """#3149 y #3248 A Través del Espejo (Talismán base + Foil)."""

    def _jugar_espejo(self, def_id_espejo, con_exhumar=True, elegir_kw="imbloqueable"):
        g = partida_onyria(seed=401)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g)
        _oros(g, P0, 5)
        espejo = colocar_onyria(g, P0, def_id_espejo, Zone.MANO)
        receptor = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, receptor)
        fuente_cem = colocar_onyria(g, P0, ALIADO_FURIA, Zone.CEMENTERIO)
        aliado_extra = None
        if con_exhumar:
            aliado_extra = _colocar_aliado_listo(g, P0, ALIADO_EXHUMAR)

        g.aplicar(Action.jugar(espejo.uid))
        for _ in range(15):
            if not g.elecciones:
                break
            p = g.elecciones[0]
            if p.tipo.name == "RESPUESTA":
                g.aplicar(Action.no_responder())
            elif p.tipo.name == "OPCION":
                g.aplicar(Action.elegir_opcion(elegir_kw if elegir_kw in p.opciones else p.opciones[0]))
            elif p.tipo.name == "CARTAS":
                if receptor.uid in p.candidatos:
                    g.aplicar(Action.elegir_cartas([receptor.uid]))
                else:
                    g.aplicar(Action.elegir_cartas(list(p.candidatos[: p.minimo])))
            else:
                break
        return g, espejo, receptor, fuente_cem, aliado_extra

    def test_c3149_copia_habilidad_cementerio_y_gana_imbloqueable_con_exhumar(self):
        g, espejo, receptor, _fuente, _extra = self._jugar_espejo(3149, con_exhumar=True, elegir_kw="imbloqueable")
        self.assertIs(espejo.zona, Zone.DESTIERRO)
        self.assertTrue(bool(C.keywords_con_auras(g, receptor) & K.KW_FURIA))
        self.assertTrue(bool(C.keywords_con_auras(g, receptor) & K.KW_IMBLOQUEABLE))

    def test_c3149_sin_exhumar_ni_furia_no_otorga_keyword_extra(self):
        g = partida_onyria(seed=402)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g)
        _oros(g, P0, 5)
        espejo = colocar_onyria(g, P0, 3149, Zone.MANO)
        receptor = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, receptor)
        colocar_onyria(g, P0, ALIADO_ACT_C2, Zone.CEMENTERIO)

        g.aplicar(Action.jugar(espejo.uid, objetivo=receptor.uid))
        _cerrar_ventanas(g)
        self.assertFalse(bool(C.keywords_con_auras(g, receptor) & K.KW_IMBLOQUEABLE))
        self.assertFalse(bool(C.keywords_con_auras(g, receptor) & K.KW_FURIA))

    def test_c3248_variante_foil_copia_y_otorga_keyword_paritario(self):
        g, espejo, receptor, _fuente, _extra = self._jugar_espejo(3248, con_exhumar=True, elegir_kw="imbloqueable")
        self.assertIs(espejo.zona, Zone.DESTIERRO)
        self.assertTrue(bool(C.keywords_con_auras(g, receptor) & K.KW_FURIA))
        self.assertTrue(bool(C.keywords_con_auras(g, receptor) & K.KW_IMBLOQUEABLE))


class TestC3329HPLovecraft(unittest.TestCase):
    """#3329 H.P. Lovecraft (Talismán)."""

    def test_c3329_concede_activada_desterrar_y_rival_destierra_mano(self):
        g = partida_onyria(seed=501)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g)
        _oros(g, P0, 5)
        lovecraft = colocar_onyria(g, P0, 3329, Zone.MANO)
        portador = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, portador)
        obj_c3 = _colocar_aliado_listo(g, P1, ALIADO_C3)
        _neutralizar(g, obj_c3)
        mano_rival = colocar_onyria(g, P1, ORO_SIN, Zone.MANO)

        g.aplicar(Action.jugar(lovecraft.uid, objetivo=portador.uid))
        _cerrar_ventanas(g)
        self.assertIs(lovecraft.zona, Zone.DESTIERRO)

        _activar(g, P0, portador, "activada:lovecraft_concedida_desterrar")
        _pasar_respuestas(g)
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([obj_c3.uid]))
        _cerrar_ventanas(g)

        self.assertIs(obj_c3.zona, Zone.DESTIERRO)
        self.assertIs(mano_rival.zona, Zone.DESTIERRO)

    def test_c3329_elegir_cero_en_primera_parte_igual_destierra_mano_rival(self):
        g = partida_onyria(seed=502)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g)
        _oros(g, P0, 5)
        lovecraft = colocar_onyria(g, P0, 3329, Zone.MANO)
        portador = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, portador)
        mano_rival = colocar_onyria(g, P1, ORO_SIN, Zone.MANO)

        g.aplicar(Action.jugar(lovecraft.uid, objetivo=portador.uid))
        _cerrar_ventanas(g)

        _activar(g, P0, portador, "activada:lovecraft_concedida_desterrar")
        _pasar_respuestas(g)
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([]))
        _cerrar_ventanas(g)
        self.assertIs(portador.zona, Zone.LINEA_DEFENSA)
        self.assertIs(mano_rival.zona, Zone.DESTIERRO)


class TestC3338DesafioDeHumptyDumpty(unittest.TestCase):
    """#3338 Desafío de Humpty Dumpty (Talismán) — G3 / AMB-452."""

    def test_c3338_copia_aliado_mano_rival_en_tope_castillo(self):
        g = partida_onyria(seed=601)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g, 3)
        _oros(g, P0, 5)
        humpty = colocar_onyria(g, P0, 3338, Zone.MANO)
        tope = g.state.jugadores[P0].castillo[0]
        rival_furia = colocar_onyria(g, P1, ALIADO_FURIA, Zone.MANO)

        g.aplicar(Action.jugar(humpty.uid))
        _pasar_respuestas(g)
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].tipo.name, "OPCION")
        self.assertIn("copiar", g.elecciones[0].opciones)
        self.assertIn("generar_oro", g.elecciones[0].opciones)
        g.aplicar(Action.elegir_opcion("copiar"))
        _cerrar_ventanas(g)

        self.assertIs(humpty.zona, Zone.DESTIERRO)
        self.assertIs(tope.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(tope.controller, P0)
        self.assertEqual(g.state.nombre_de(tope), g.state.nombre_de(rival_furia))
        self.assertEqual(g.fuerza_efectiva(tope), g.fuerza_efectiva(rival_furia))
        self.assertTrue(bool(C.keywords_con_auras(g, tope) & K.KW_FURIA))

    def test_c3338_sin_aliado_coste_2_en_mano_rival_permite_generar_oro(self):
        g = partida_onyria(seed=602)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g, 3)
        _oros(g, P0, 5)
        humpty = colocar_onyria(g, P0, 3338, Zone.MANO)
        colocar_onyria(g, P1, ALIADO_C4, Zone.MANO)
        oros_virt_antes = _oro_virtual_total(g, P0)

        g.aplicar(Action.jugar(humpty.uid))
        _pasar_respuestas(g)
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].opciones, ("generar_oro",))
        g.aplicar(Action.elegir_opcion("generar_oro"))
        _cerrar_ventanas(g)

        self.assertIs(humpty.zona, Zone.DESTIERRO)
        self.assertEqual(_oro_virtual_total(g, P0), oros_virt_antes + 1)


class TestC3339ComiteDeAnimales(unittest.TestCase):
    """#3339 Comité de Animales (Talismán)."""

    def test_c3339_inmunidad_anular_y_prevenir_por_coste_max_1(self):
        g = partida_onyria(seed=701)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g)
        comite = colocar_onyria(g, P0, 3339, Zone.MANO)
        anular_c1 = colocar_onyria(g, P1, ANULAR_C1, Zone.MANO)
        prev_c1 = _colocar_aliado_listo(g, P1, PREVENIR_C1)
        prev_c2 = _colocar_aliado_listo(g, P1, PREVENIR_C2)

        marco = MarcoJugada(
            id=1, controlador=P0, uid=comite.uid, origen=Zone.MANO,
            coste_pagado=0,
        )
        g.en_curso.append(marco)
        try:
            ok_an1, mot_an1 = g.puede_anular_marco(marco, fuente=anular_c1)
            self.assertFalse(ok_an1)
            self.assertEqual(mot_an1, "inmunidad")

            ok_pr1, mot_pr1 = g.puede_prevenir_marco(marco, fuente=prev_c1)
            self.assertFalse(ok_pr1)
            self.assertEqual(mot_pr1, "inmunidad")

            ok_pr2, _ = g.puede_prevenir_marco(marco, fuente=prev_c2)
            self.assertTrue(ok_pr2)
        finally:
            g.en_curso.pop()

    def test_c3339_convierte_tope_por_cada_aliado_coste_1_o_mas_con_raza_y_furia(self):
        g = partida_onyria(seed=702)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g, 5)
        _oros(g, P0, 5)
        comite = colocar_onyria(g, P0, 3339, Zone.MANO)
        a_propio = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, a_propio)
        a_rival = _colocar_aliado_listo(g, P1, ALIADO_C2)
        _neutralizar(g, a_rival)
        a_c0 = _colocar_aliado_listo(g, P0, ALIADO_C0)
        _neutralizar(g, a_c0)  # coste 0 NO debe contar

        tope0 = g.state.jugadores[P0].castillo[0]
        tope1 = g.state.jugadores[P0].castillo[1]
        tope2 = g.state.jugadores[P0].castillo[2]

        g.aplicar(Action.jugar(comite.uid))
        _pasar_respuestas(g)
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].parametro, "raza")
        self.assertIn("Bestia", g.elecciones[0].opciones)
        g.aplicar(Action.elegir_opcion("Bestia"))
        _cerrar_ventanas(g)

        for t in (tope0, tope1):
            self.assertIs(t.zona, Zone.LINEA_DEFENSA)
            self.assertEqual(t.controller, P0)
            self.assertIs(g.state.tipo_efectivo(t), CardType.ALIADO)
            self.assertEqual(g.fuerza_efectiva(t), 2)
            self.assertEqual(g.raza_efectiva(t)[0], "Bestia")
            self.assertTrue(bool(C.keywords_con_auras(g, t) & K.KW_FURIA))
        self.assertIs(tope2.zona, Zone.CASTILLO)


class TestC3346CapaDeInvisibilidad(unittest.TestCase):
    """#3346 Capa de Invisibilidad (Talismán)."""

    def test_c3346_destierra_baraja_coste_2_y_concede_indesterrable_y_vigilia(self):
        g = partida_onyria(seed=801)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g, 5)
        _oros(g, P0, 5)
        capa = colocar_onyria(g, P0, 3346, Zone.MANO)
        aliado_propio = _colocar_aliado_listo(g, P0, ALIADO_C3)
        _neutralizar(g, aliado_propio)
        rival_c2 = _colocar_aliado_listo(g, P1, ALIADO_C2)
        _neutralizar(g, rival_c2)

        g.aplicar(Action.jugar(capa.uid))
        _pasar_respuestas(g)
        # Paso A: elegir aliado_capa (0..1)
        if g.elecciones and aliado_propio.uid in g.elecciones[0].candidatos:
            g.aplicar(Action.elegir_cartas([aliado_propio.uid]))
            if g.elecciones and g.elecciones[0].eleccion_uids == (aliado_propio.uid,):
                g.aplicar(Action.elegir_cartas([aliado_propio.uid]))
        _pasar_respuestas(g)
        if g.elecciones and rival_c2.uid in g.elecciones[0].candidatos:
            g.aplicar(Action.elegir_cartas([rival_c2.uid]))
        _cerrar_ventanas(g)

        self.assertIs(capa.zona, Zone.DESTIERRO)
        self.assertIs(rival_c2.zona, Zone.CASTILLO)
        self.assertTrue(bool(C.keywords_con_auras(g, aliado_propio) & K.KW_INDESTERRABLE))

        mano_antes = len(g.state.jugadores[P0].mano)
        oros_virt_antes = _oro_virtual_total(g, P0)
        g.state.turno = 4
        g.state.turno_de = g.state.activo = P0
        g._disparar_ventana("comienzo_vigilia")
        _cerrar_ventanas(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 1)
        self.assertEqual(_oro_virtual_total(g, P0), oros_virt_antes + 1)


class TestC3359YelmoDeMambrino(unittest.TestCase):
    """#3359 Yelmo de Mambrino (Arma)."""

    def test_c3359_portador_gana_mas1_fuerza_e_indesterrable(self):
        g = partida_onyria(seed=901)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g)
        portador = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, portador)
        f_base = g.fuerza_efectiva(portador)
        yelmo = colocar_onyria(g, P0, 3359, Zone.LINEA_DEFENSA)
        portador.armas.append(yelmo.uid)
        g.state._armas_version += 1

        self.assertEqual(g.fuerza_efectiva(portador), f_base + 1)
        self.assertTrue(bool(C.keywords_con_auras(g, portador) & K.KW_INDESTERRABLE))

    def test_c3359_etb_y_jugada_comparten_limite_2_por_turno_y_eligen_castillo(self):
        g = partida_onyria(seed=902)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g, 6)
        _oros(g, P0, 10)
        portador = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, portador)
        yelmo = colocar_onyria(g, P0, 3359, Zone.MANO)
        aliado_m1 = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        aliado_m2 = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        _neutralizar(g, aliado_m1)
        _neutralizar(g, aliado_m2)

        tope_rival_0 = g.state.jugadores[P1].castillo[0]
        mano_antes = len(g.state.jugadores[P0].mano)

        # 1er uso (ETB de Yelmo): elegimos Castillo rival
        g.aplicar(Action.jugar(yelmo.uid, objetivo=portador.uid))
        _pasar_respuestas(g)
        self.assertTrue(g.elecciones)
        self.assertEqual(g.elecciones[0].opciones, ("propio", "rival"))
        g.aplicar(Action.elegir_opcion("rival"))
        _cerrar_ventanas(g)

        self.assertIs(tope_rival_0.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(tope_rival_0.controller, P0)
        self.assertIs(g.state.tipo_efectivo(tope_rival_0), CardType.ALIADO)
        self.assertEqual(g.fuerza_efectiva(tope_rival_0), 2)
        self.assertTrue(C.silenciada(g, tope_rival_0))
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes)

        # 2do uso (jugar Aliado propio): elegimos Castillo propio
        tope_propio_0 = g.state.jugadores[P0].castillo[1]
        g.aplicar(Action.jugar(aliado_m1.uid))
        _pasar_respuestas(g)
        if g.elecciones and g.elecciones[0].opciones == ("propio", "rival"):
            g.aplicar(Action.elegir_opcion("propio"))
        _cerrar_ventanas(g)
        self.assertIs(tope_propio_0.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(tope_propio_0), 2)

        # 3er intento en el mismo turno (jugar 2do Aliado): NO dispara (tope 2 compartido)
        aliados_antes_3ro = len(g.state.jugadores[P0].linea_defensa)
        mano_antes_3ro = len(g.state.jugadores[P0].mano)
        g.aplicar(Action.jugar(aliado_m2.uid))
        _cerrar_ventanas(g)
        self.assertEqual(len(g.state.jugadores[P0].linea_defensa), aliados_antes_3ro + 1)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes_3ro - 1)

    def test_c3359_jugada_arma_propia_tambien_dispara(self):
        g = partida_onyria(seed=903)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g, 5)
        _oros(g, P0, 6)
        p1 = _colocar_aliado_listo(g, P0, ALIADO_C1)
        p2 = _colocar_aliado_listo(g, P0, ALIADO_C1)
        _neutralizar(g, p1)
        _neutralizar(g, p2)
        yelmo = colocar_onyria(g, P0, 3359, Zone.LINEA_DEFENSA)
        p1.armas.append(yelmo.uid)
        g.state._armas_version += 1
        arma_mano = colocar_onyria(g, P0, ARMA_C1, Zone.MANO)
        mano_antes = len(g.state.jugadores[P0].mano)

        g.aplicar(Action.jugar(arma_mano.uid, objetivo=p2.uid))
        _pasar_respuestas(g)
        if g.elecciones and g.elecciones[0].opciones == ("propio", "rival"):
            g.aplicar(Action.elegir_opcion("rival"))
        _cerrar_ventanas(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes)


if __name__ == "__main__":
    unittest.main()
