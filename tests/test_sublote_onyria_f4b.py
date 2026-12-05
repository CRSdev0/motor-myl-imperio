"""Sublote F4-B de Onyria: 9 diseños únicos / 10 fichas.

Cubre:
* 3003 / 3163 Padre Dagon / Padre Dagón (Aliado, base + Legendaria) — F4B-3
* 3049 Angel Gadreel (Aliado)
* 3063 Wendy (Aliado)
* 3064 James Moriarty (Aliado)
* 3321 Malevolente (Aliado)
* 3360 Cueva de Montesinos (Tótem) — F4B-1
* 3363 Dulcinea (Aliado)
* 3368 Miguel de Cervantes (Oro)
* 3374 Hattori Hanzo (Aliado) — F4B-2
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
from myl.engine.cards import CardDef, CardType  # noqa: E402
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    DB_ONYRIA, activaciones_onyria, colocar_onyria,
    def_de_onyria, entrada_de_onyria, partida_onyria,
)

P0, P1 = 0, 1
ORO_SIN = 3306            # Oro sin habilidad
ALIADO_C1 = 3022          # Sombrerero Loco (Aliado coste 1)
ALIADO_C2 = 3006          # Dhampir (Aliado coste 2)
ALIADO_C2_B = 3007        # Alicia (Aliado coste 2)
ALIADO_C3 = 3002          # Sherlock Holmes (Aliado coste 3)
TOTEM_C2 = 3013           # Transilvania (Tótem coste 2)
TOTEM_C1 = 3360           # Cueva de Montesinos (Tótem coste 1)
ARMA_C1 = 3012            # Estaca (Arma coste 1)
TALISMAN_C1 = 3384        # Ciempiés SP (Talismán coste 1)

FICHAS_F4B = (
    3003, 3163,
    3049,
    3063,
    3064,
    3321,
    3360,
    3363,
    3368,
    3374,
)


def _oros(g, jugador, n=1):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _relleno_castillos(g, n=6):
    for _ in range(n):
        colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)


def _neutralizar(g, inst):
    g.habilidades.pop(inst.def_id, None)


def _vigilia(g, jugador=P0, turno=2):
    g.state.turno = turno
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


def _pasar_respuestas(g, max_pasos=20):
    for _ in range(max_pasos):
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        else:
            break


def _clave_de(g, fuente, acc):
    decls = g._activadas_de(fuente)
    idx = 0 if acc.objetivo is None else acc.objetivo
    if isinstance(idx, int) and 0 <= idx < len(decls):
        return decls[idx].get("clave", "")
    return ""


def _opcion_de(g, fuente, acc):
    decls = g._activadas_de(fuente)
    idx = 0 if acc.objetivo is None else acc.objetivo
    if isinstance(idx, int) and 0 <= idx < len(decls):
        d = decls[idx]
        return d.get("opcion") or d.get("opcion_id") or d.get("id")
    return None


def _activar(g, jugador, fuente, subclave="", opcion=None):
    accs = [
        a for a in activaciones_onyria(g, fuente)
        if (not subclave or subclave in _clave_de(g, fuente, a))
        and (opcion is None or _opcion_de(g, fuente, a) == opcion)
    ]
    if not accs:
        raise AssertionError(
            f"No hay activación disponible para {fuente.uid} "
            f"(subclave={subclave!r}, opcion={opcion!r})"
        )
    return g.aplicar(accs[0])


def _registrar_def_sintetica(g, def_id, nombre, tipo, coste, programa):
    g.db._defs[def_id] = CardDef(
        id=def_id,
        numero=str(def_id),
        nombre=nombre,
        slug=nombre.lower(),
        tipo=tipo,
        raza="Sin Raza",
        raza_slug="noraza",
        rareza="Comun",
        coste_oro=coste,
        fuerza=2 if tipo is CardType.ALIADO else None,
        habilidad="",
        sabores="",
        palabras_clave=(),
        ilustrador="",
    )
    g.habilidades[def_id] = programa


def _talisman_anulador(g, def_id=99001, filtro=None):
    ranura = {
        "clave": "jugada",
        "clase": "jugada_en_curso",
        "de": "cualquiera",
        "n": 1,
        "minimo": 1,
    }
    if filtro:
        ranura["filtro"] = filtro
    _registrar_def_sintetica(
        g, def_id, f"AnuladorTest{def_id}", CardType.TALISMAN, 0,
        {
            "resolucion_talisman": {
                "respuesta": {"categoria": "anular"},
                "objetivos_declaracion": [ranura],
                "programa": [
                    {"v": "anular", "params": {"carta": {"ref": "jugada"}}}
                ],
            }
        },
    )


def _talisman_cancelador(g, def_id=99002):
    _registrar_def_sintetica(
        g, def_id, f"CanceladorTest{def_id}", CardType.TALISMAN, 0,
        {
            "resolucion_talisman": {
                "respuesta": {"categoria": "cancelar"},
                "objetivos_declaracion": [
                    {
                        "clave": "hab",
                        "clase": "habilidad_en_curso",
                        "de": "cualquiera",
                        "n": 1,
                        "minimo": 1,
                    }
                ],
                "programa": [
                    {"v": "cancelar", "params": {"carta": {"ref": "hab"}}}
                ],
            }
        },
    )


def _talisman_destruye_aliados(g, def_id=99003, n=3, de="rival", coste=0):
    _registrar_def_sintetica(
        g, def_id, f"DestruyeAliadosTest{def_id}", CardType.TALISMAN, coste,
        {
            "resolucion_talisman": {
                "objetivos_declaracion": [
                    {
                        "clave": "objetivos",
                        "clase": "carta",
                        "zonas": ["en_juego"],
                        "de": de,
                        "filtro": "aliado",
                        "n": n,
                        "minimo": 1,
                    }
                ],
                "programa": [
                    {"v": "destruir", "params": {"carta": {"ref": "objetivos"}}}
                ],
            }
        },
    )


def _talisman_simple(g, def_id=99004, coste=1):
    _registrar_def_sintetica(
        g, def_id, f"TalismanSimple{def_id}", CardType.TALISMAN, coste,
        {
            "resolucion_talisman": {
                "objetivos_declaracion": [],
                "programa": [{"v": "robar", "params": {"n": 1}}],
            }
        },
    )


def _colocar_sintetica(g, jugador, def_id, zona):
    return colocar_onyria(g, jugador, def_id, zona)


class TestSubloteOnyriaF4B(unittest.TestCase):
    """Pruebas por cláusula de todas las fichas del Sublote F4-B."""

    def test_f4b_fichas_completas_y_declaraciones(self):
        for cid in FICHAS_F4B:
            ent = entrada_de_onyria(cid)
            self.assertTrue(ent.get("completo"), f"#{cid} completo debe ser True")
            self.assertTrue(ent.get("completo_carta"), f"#{cid} completo_carta debe ser True")
            self.assertIsNotNone(def_de_onyria(cid))

    # ------------------------------------------------------------------
    # #3003 Padre Dagon / #3163 Padre Dagón (F4B-3)
    # ------------------------------------------------------------------
    def test_c3003_inmunidades_anular_y_cancelar(self):
        g = partida_onyria(seed=4101)
        _vigilia(g, P0)
        _relleno_castillos(g)
        _oros(g, P0, 5)
        _talisman_anulador(g, 99010)
        _talisman_cancelador(g, 99011)

        dagon = colocar_onyria(g, P0, 3003, Zone.MANO)
        anul = _colocar_sintetica(g, P1, 99010, Zone.MANO)
        canc = _colocar_sintetica(g, P1, 99011, Zone.MANO)

        g.aplicar(Action.jugar(dagon.uid))
        # P1 no puede ofrecer el anulador contra Padre Dagon
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            self.assertNotIn(
                anul.uid,
                [a.carta for a in g.acciones_legales() if a.carta is not None],
            )
            _pasar_respuestas(g)
        self.assertEqual(dagon.zona, Zone.LINEA_DEFENSA)

        # Al activar su habilidad, P1 tampoco puede cancelarla
        colocar_onyria(g, P1, ALIADO_C1, Zone.LINEA_DEFENSA)
        _activar(g, P0, dagon, "padre_dagon_destruir_o_prevenir", "destruir_no_oro_rival")
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            self.assertNotIn(
                canc.uid,
                [a.carta for a in g.acciones_legales() if a.carta is not None],
            )
            _pasar_respuestas(g)

    def test_c3003_activada_destruir_no_oro_rival(self):
        g = partida_onyria(seed=4102)
        _vigilia(g, P0)
        _relleno_castillos(g)
        dagon = colocar_onyria(g, P0, 3003, Zone.LINEA_DEFENSA)
        # Rival tiene un Aliado Indestructible (#3049), un Tótem y un Oro
        indestr = colocar_onyria(g, P1, 3049, Zone.LINEA_DEFENSA)
        totem = colocar_onyria(g, P1, TOTEM_C2, Zone.LINEA_APOYO)
        oro_rival = colocar_onyria(g, P1, ORO_SIN, Zone.RESERVA_ORO)

        _activar(g, P0, dagon, "padre_dagon_destruir_o_prevenir", "destruir_no_oro_rival")
        _pasar_respuestas(g)

        self.assertEqual(indestr.zona, Zone.CEMENTERIO)
        self.assertEqual(totem.zona, Zone.CEMENTERIO)
        self.assertEqual(oro_rival.zona, Zone.RESERVA_ORO)
        # 1/turno: no se puede volver a activar este turno
        self.assertEqual(activaciones_onyria(g, dagon), [])

    def test_c3003_activada_prevenir_subconjunto_aliados_f4b3(self):
        g = partida_onyria(seed=4103)
        _vigilia(g, P1)
        _relleno_castillos(g)
        _talisman_destruye_aliados(g, 99012, n=3, de="rival", coste=0)

        dagon = colocar_onyria(g, P0, 3003, Zone.LINEA_DEFENSA)
        a1 = colocar_onyria(g, P0, ALIADO_C1, Zone.LINEA_DEFENSA)
        a2 = colocar_onyria(g, P0, ALIADO_C2, Zone.LINEA_DEFENSA)
        a3 = colocar_onyria(g, P0, ALIADO_C3, Zone.LINEA_DEFENSA)
        _neutralizar(g, a1)
        _neutralizar(g, a2)
        _neutralizar(g, a3)
        tal = _colocar_sintetica(g, P1, 99012, Zone.MANO)

        g.aplicar(Action.jugar(tal.uid))
        # P1 elige los 3 aliados a1, a2, a3
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([a1.uid, a2.uid, a3.uid]))
        # En la ventana de respuesta, P0 activa Padre Dagon (opción prevenir_aliados)
        self.assertTrue(g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA")
        self.assertEqual(g.elecciones[0].jugador, P0)
        _activar(g, P0, dagon, "padre_dagon_destruir_o_prevenir", "prevenir_aliados")
        # Debe abrir elección libre 1..3 y permitir un subconjunto (p. ej. 2 de 3)
        self.assertTrue(g.elecciones and g.elecciones[0].tipo.name == "CARTAS")
        self.assertEqual(g.elecciones[0].minimo, 1)
        self.assertEqual(g.elecciones[0].maximo, 3)
        g.aplicar(Action.elegir_cartas([a1.uid, a2.uid]))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([a1.uid, a2.uid]))
        _pasar_respuestas(g)

        self.assertEqual(a1.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(a2.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(a3.zona, Zone.CEMENTERIO)
        # Consumió el límite 1/turno compartido
        _vigilia(g, P0, turno=g.state.turno)
        self.assertEqual(activaciones_onyria(g, dagon), [])

    def test_c3003_continua_max_3_entradas_no_oro_rival_f4b3(self):
        g = partida_onyria(seed=4104)
        _vigilia(g, P1, turno=2)
        _relleno_castillos(g)
        _oros(g, P1, 10)
        _oros(g, P0, 10)

        # P1 pone 2 no-Oro en juego ANTES de que Padre Dagon entre
        c1 = colocar_onyria(g, P1, ALIADO_C1, Zone.MANO)
        c2 = colocar_onyria(g, P1, ALIADO_C1, Zone.MANO)
        c3 = colocar_onyria(g, P1, ALIADO_C1, Zone.MANO)
        c4 = colocar_onyria(g, P1, ALIADO_C1, Zone.MANO)
        c5_cem = colocar_onyria(g, P1, ALIADO_C1, Zone.CEMENTERIO)
        oro_p1 = colocar_onyria(g, P1, ORO_SIN, Zone.MANO)
        _neutralizar(g, c1)

        g.aplicar(Action.jugar(c1.uid))
        _pasar_respuestas(g)
        g.aplicar(Action.jugar(c2.uid))
        _pasar_respuestas(g)
        self.assertEqual(g.state.entradas_no_oro_por_jugador_turno.get((2, P1), 0), 2)

        # Entra Padre Dagon bajo control de P0
        colocar_onyria(g, P0, 3003, Zone.LINEA_DEFENSA)

        # 3a entrada no-Oro de P1: permitida
        self.assertTrue(g.puede_entrar_en_juego(c3, P1, via="jugar")[0])
        g.aplicar(Action.jugar(c3.uid))
        _pasar_respuestas(g)
        self.assertEqual(c3.zona, Zone.LINEA_DEFENSA)

        # 4a entrada no-Oro de P1: bloqueada tanto al jugar como por efecto poner_en_juego
        self.assertFalse(g.puede_entrar_en_juego(c4, P1, via="jugar")[0])
        EF.poner_en_juego(g, P1, desde="cementerio", carta=c5_cem.uid, destinatario="propio")
        self.assertEqual(c5_cem.zona, Zone.CEMENTERIO)

        # Un Oro de P1 SÍ puede entrar en juego y un Talismán también puede jugarse (no entra en juego)
        self.assertTrue(g.puede_entrar_en_juego(oro_p1, P1)[0])
        _talisman_simple(g, 99014, coste=0)
        tal_p1 = _colocar_sintetica(g, P1, 99014, Zone.MANO)
        self.assertTrue(g.puede_entrar_en_juego(tal_p1, P1, via="jugar")[0])
        g.aplicar(Action.jugar(tal_p1.uid))
        _pasar_respuestas(g)
        self.assertEqual(tal_p1.zona, Zone.CEMENTERIO)

        # P0 (controlador de Padre Dagon) NO está restringido
        for _ in range(4):
            a_p0 = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
            self.assertTrue(g.puede_entrar_en_juego(a_p0, P0, via="jugar")[0])

    def test_c3163_inmunidades_anular_y_cancelar(self):
        g = partida_onyria(seed=4105)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g)
        _oros(g, P0, 5)
        _talisman_anulador(g, 99015)
        dagon_l = colocar_onyria(g, P0, 3163, Zone.MANO)
        anul = _colocar_sintetica(g, P1, 99015, Zone.MANO)
        self.assertEqual(
            set(entrada_de_onyria(3163).get("inmunidades", ())),
            {"anular", "cancelar"},
        )
        g.aplicar(Action.jugar(dagon_l.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            self.assertNotIn(
                anul.uid,
                [a.carta for a in g.acciones_legales() if a.carta is not None],
            )
            _pasar_respuestas(g)
        self.assertEqual(dagon_l.zona, Zone.LINEA_DEFENSA)

    def test_c3163_activada_destruir_o_prevenir(self):
        g = partida_onyria(seed=41051)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g)
        dagon_l = colocar_onyria(g, P0, 3163, Zone.LINEA_DEFENSA)
        riv = colocar_onyria(g, P1, ALIADO_C1, Zone.LINEA_DEFENSA)
        _activar(g, P0, dagon_l, "padre_dagon_destruir_o_prevenir", "destruir_no_oro_rival")
        _pasar_respuestas(g)
        self.assertEqual(riv.zona, Zone.CEMENTERIO)

    def test_c3163_continua_max_3_entradas_no_oro(self):
        g = partida_onyria(seed=41052)
        _vigilia(g, P0, turno=2)
        _relleno_castillos(g)
        colocar_onyria(g, P0, 3163, Zone.LINEA_DEFENSA)
        g.state.entradas_no_oro_por_jugador_turno[(2, P1)] = 3
        c_riv = colocar_onyria(g, P1, ALIADO_C1, Zone.MANO)
        self.assertFalse(g.puede_entrar_en_juego(c_riv, P1, via="jugar")[0])

    # ------------------------------------------------------------------
    # #3049 Angel Gadreel
    # ------------------------------------------------------------------
    def test_c3049_indestructible_y_etb_mostrar_totem_y_oro(self):
        g = partida_onyria(seed=4106)
        _vigilia(g, P0)
        _oros(g, P0, 3)
        # Vaciar castillo y armar orden conocido (tope = último en list / primero en popleft)
        g.state.jugadores[P0].castillo.clear()
        colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)
        tot = colocar_onyria(g, P0, TOTEM_C2, Zone.CASTILLO)
        colocar_onyria(g, P0, ALIADO_C2, Zone.CASTILLO)
        oro = colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        colocar_onyria(g, P0, ALIADO_C3, Zone.CASTILLO)
        colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)

        gadreel = colocar_onyria(g, P0, 3049, Zone.MANO)
        self.assertTrue(bool(gadreel.texto_flags & K.KW_INDESTRUCTIBLE))
        g.aplicar(Action.jugar(gadreel.uid))
        _pasar_respuestas(g)

        self.assertEqual(gadreel.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(tot.zona, Zone.MANO)
        self.assertEqual(oro.zona, Zone.MANO)
        self.assertEqual(len(list(g.state.jugadores[P0].castillo)), 3)

    def test_c3049_activada_previene_anular_y_cancelar_totem(self):
        # 1) Prevenir Anular Tótem
        g = partida_onyria(seed=4107)
        _vigilia(g, P0)
        _relleno_castillos(g)
        _oros(g, P0, 4)
        _talisman_anulador(g, 99020)

        gadreel = colocar_onyria(g, P0, 3049, Zone.LINEA_DEFENSA)
        totem = colocar_onyria(g, P0, TOTEM_C2, Zone.MANO)
        anul = _colocar_sintetica(g, P1, 99020, Zone.MANO)
        _neutralizar(g, totem)

        g.aplicar(Action.jugar(totem.uid))
        # P1 responde anulando el Tótem
        g.aplicar(Action.jugar(anul.uid))
        # P0 responde desterrando a Angel Gadreel para prevenir anular el Tótem
        _activar(g, P0, gadreel, "angel_gadreel_previene_totem", "anular")
        _pasar_respuestas(g)

        self.assertEqual(gadreel.zona, Zone.DESTIERRO)
        self.assertEqual(totem.zona, Zone.LINEA_APOYO)

        # 2) Prevenir Cancelar habilidad de Tótem
        g2 = partida_onyria(seed=4108)
        _vigilia(g2, P0)
        _relleno_castillos(g2)
        _talisman_cancelador(g2, 99021)

        _registrar_def_sintetica(
            g2, 99022, "TotemActivoTest", CardType.TOTEM, 1,
            {
                "activadas": [
                    {
                        "clave": "activada:totem_activo_roba",
                        "texto": "Roba una carta.",
                        "una_vez_por_turno": True,
                        "programa": [{"v": "robar", "params": {"n": 1}}],
                    }
                ]
            },
        )
        gadreel2 = colocar_onyria(g2, P0, 3049, Zone.LINEA_DEFENSA)
        tot_act = _colocar_sintetica(g2, P0, 99022, Zone.LINEA_APOYO)
        canc = _colocar_sintetica(g2, P1, 99021, Zone.MANO)
        mano_p0_antes = len(g2.state.jugadores[P0].mano)

        _activar(g2, P0, tot_act, "totem_activo_roba")
        if g2.elecciones and g2.elecciones[0].jugador == P0:
            g2.aplicar(Action.no_responder())
        g2.aplicar(Action.jugar(canc.uid))
        _activar(g2, P0, gadreel2, "angel_gadreel_previene_totem", "cancelar")
        _pasar_respuestas(g2)

        self.assertEqual(gadreel2.zona, Zone.DESTIERRO)
        self.assertEqual(len(g2.state.jugadores[P0].mano), mano_p0_antes + 1)

    # ------------------------------------------------------------------
    # #3063 Wendy
    # ------------------------------------------------------------------
    def test_c3063_imbloqueable_y_etb_roba_1(self):
        g = partida_onyria(seed=4109)
        _vigilia(g, P0)
        _relleno_castillos(g)
        _oros(g, P0, 2)
        wendy = colocar_onyria(g, P0, 3063, Zone.MANO)
        self.assertTrue(bool(wendy.texto_flags & K.KW_IMBLOQUEABLE))
        mano_antes = len(g.state.jugadores[P0].mano)

        g.aplicar(Action.jugar(wendy.uid))
        _pasar_respuestas(g)
        self.assertEqual(wendy.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes)  # -1 jugada +1 robo

    def test_c3063_activada_cementerio_sube_a_mano(self):
        g = partida_onyria(seed=4110)
        _vigilia(g, P0)
        _relleno_castillos(g)
        wendy = colocar_onyria(g, P0, 3063, Zone.CEMENTERIO)
        # Sin otro Aliado en Cementerio no puede activarse (excluye_fuente)
        colocar_onyria(g, P0, ORO_SIN, Zone.CEMENTERIO)
        self.assertEqual(activaciones_onyria(g, wendy), [])

        otro = colocar_onyria(g, P0, ALIADO_C1, Zone.CEMENTERIO)
        _activar(g, P0, wendy, "wendy_sube_del_cementerio")
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([otro.uid]))
        _pasar_respuestas(g)
        self.assertEqual(otro.zona, Zone.DESTIERRO)
        self.assertEqual(wendy.zona, Zone.MANO)

    def test_c3063_activada_previene_anular_y_cancelar_aliado(self):
        g = partida_onyria(seed=4111)
        _vigilia(g, P0)
        _relleno_castillos(g)
        _oros(g, P0, 3)
        _talisman_anulador(g, 99030)

        wendy = colocar_onyria(g, P0, 3063, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        _neutralizar(g, aliado)
        anul = _colocar_sintetica(g, P1, 99030, Zone.MANO)

        g.aplicar(Action.jugar(aliado.uid))
        g.aplicar(Action.jugar(anul.uid))
        _activar(g, P0, wendy, "wendy_previene_aliado", "anular")
        _pasar_respuestas(g)

        self.assertEqual(wendy.zona, Zone.DESTIERRO)
        self.assertEqual(aliado.zona, Zone.LINEA_DEFENSA)

        # También previene cancelar habilidad de Aliado
        g2 = partida_onyria(seed=4112)
        _vigilia(g2, P0)
        _relleno_castillos(g2)
        _talisman_cancelador(g2, 99031)

        wendy2 = colocar_onyria(g2, P0, 3063, Zone.LINEA_DEFENSA)
        hanzo = colocar_onyria(g2, P0, 3374, Zone.LINEA_DEFENSA)
        canc = _colocar_sintetica(g2, P1, 99031, Zone.MANO)

        _activar(g2, P0, hanzo, "hattori_hanzo_fuerza_y_destierro")
        if g2.elecciones and g2.elecciones[0].tipo.name == "CARTAS":
            g2.aplicar(Action.elegir_cartas([hanzo.uid]))
        g2.aplicar(Action.jugar(canc.uid))
        _activar(g2, P0, wendy2, "wendy_previene_aliado", "cancelar")
        _pasar_respuestas(g2)

        self.assertEqual(wendy2.zona, Zone.DESTIERRO)
        self.assertEqual(g2.fuerza_efectiva(hanzo), 6)

    # ------------------------------------------------------------------
    # #3064 James Moriarty
    # ------------------------------------------------------------------
    def test_c3064_exhumar_y_etb_roba_1(self):
        g = partida_onyria(seed=4113)
        _vigilia(g, P0)
        _relleno_castillos(g)
        _oros(g, P0, 2)
        moriarty = colocar_onyria(g, P0, 3064, Zone.MANO)
        self.assertTrue(bool(moriarty.texto_flags & K.KW_EXHUMAR))
        mano_antes = len(g.state.jugadores[P0].mano)

        g.aplicar(Action.jugar(moriarty.uid))
        _pasar_respuestas(g)
        self.assertEqual(moriarty.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes)

    def test_c3064_activada_prevenir_proximo_dano_y_umbral_8(self):
        g = partida_onyria(seed=4114)
        _vigilia(g, P0)
        _relleno_castillos(g, 8)
        moriarty = colocar_onyria(g, P0, 3064, Zone.LINEA_DEFENSA)
        sacrificio = colocar_onyria(g, P0, ALIADO_C1, Zone.LINEA_DEFENSA)
        _neutralizar(g, sacrificio)

        # Con 7 cartas en Destierro rival no se puede activar
        for _ in range(7):
            colocar_onyria(g, P1, ORO_SIN, Zone.DESTIERRO)
        self.assertEqual(activaciones_onyria(g, moriarty), [])

        # Con 8 cartas en Destierro rival sí se puede activar
        colocar_onyria(g, P1, ORO_SIN, Zone.DESTIERRO)
        _activar(g, P0, moriarty, "james_moriarty_previene_proximo_dano")
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([sacrificio.uid]))
        _pasar_respuestas(g)

        self.assertEqual(sacrificio.zona, Zone.CEMENTERIO)
        self.assertEqual(moriarty.zona, Zone.LINEA_DEFENSA)
        # Previene el próximo daño que P0 fuera a recibir (incluso en otro turno)
        castillo_antes = len(list(g.state.jugadores[P0].castillo))
        EF.botar(g, P1, n=3, a="rival")
        self.assertEqual(len(list(g.state.jugadores[P0].castillo)), castillo_antes)
        # El escudo se consumió; el segundo daño sí entra
        EF.botar(g, P1, n=2, a="rival")
        self.assertEqual(len(list(g.state.jugadores[P0].castillo)), castillo_antes - 2)

    # ------------------------------------------------------------------
    # #3321 Malevolente
    # ------------------------------------------------------------------
    def test_c3321_etb_elegir_raza_y_limite_copia_unica(self):
        g = partida_onyria(seed=4115)
        _vigilia(g, P0)
        _relleno_castillos(g)
        _oros(g, P0, 4)

        m1 = colocar_onyria(g, P0, 3321, Zone.MANO)
        m2 = colocar_onyria(g, P0, 3321, Zone.MANO)
        g.aplicar(Action.jugar(m1.uid))
        _pasar_respuestas(g)
        self.assertTrue(g.elecciones and g.elecciones[0].tipo.name == "OPCION")
        g.aplicar(Action.elegir_opcion("Guerrero"))
        _pasar_respuestas(g)
        self.assertEqual(g.raza_efectiva(m1)[1], "guerrero")

        # Sólo puedes controlar una copia de Malevolente
        self.assertFalse(g.puede_entrar_en_juego(m2, P0, via="jugar")[0])

    def test_c3321_activada_anula_talisman_coste_2_o_menos(self):
        g = partida_onyria(seed=4116)
        _vigilia(g, P1)
        _relleno_castillos(g)
        _oros(g, P1, 6)
        _talisman_simple(g, 99040, coste=2)
        _talisman_simple(g, 99041, coste=3)

        mal = colocar_onyria(g, P0, 3321, Zone.LINEA_DEFENSA)
        tal2 = _colocar_sintetica(g, P1, 99040, Zone.MANO)
        tal3 = _colocar_sintetica(g, P1, 99041, Zone.MANO)

        # Talismán coste 3: Malevolente NO puede anularlo
        g.aplicar(Action.jugar(tal3.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "RESPUESTA":
            self.assertEqual(activaciones_onyria(g, mal), [])
            _pasar_respuestas(g)
        self.assertEqual(mal.zona, Zone.LINEA_DEFENSA)

        # Talismán coste 2: Malevolente SÍ lo anula desterrándose
        mano_p1_antes = len(g.state.jugadores[P1].mano)
        g.aplicar(Action.jugar(tal2.uid))
        _activar(g, P0, mal, "malevolente_anula_o_previene_salida", "anular_talisman")
        _pasar_respuestas(g)
        self.assertEqual(mal.zona, Zone.DESTIERRO)
        self.assertEqual(tal2.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano_p1_antes - 1)

    def test_c3321_activada_previene_salir_del_juego(self):
        g = partida_onyria(seed=4117)
        _vigilia(g, P1)
        _relleno_castillos(g)
        _talisman_destruye_aliados(g, 99042, n=1, de="rival", coste=0)

        mal = colocar_onyria(g, P0, 3321, Zone.LINEA_DEFENSA)
        aliado = colocar_onyria(g, P0, ALIADO_C1, Zone.LINEA_DEFENSA)
        _neutralizar(g, aliado)
        tal = _colocar_sintetica(g, P1, 99042, Zone.MANO)

        g.aplicar(Action.jugar(tal.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([aliado.uid]))
        _activar(g, P0, mal, "malevolente_anula_o_previene_salida", "prevenir_salida")
        _pasar_respuestas(g)

        self.assertEqual(mal.zona, Zone.DESTIERRO)
        self.assertEqual(aliado.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------------
    # #3360 Cueva de Montesinos (F4B-1)
    # ------------------------------------------------------------------
    def test_c3360_etb_roba_dos(self):
        g = partida_onyria(seed=4118)
        _vigilia(g, P0)
        _relleno_castillos(g)
        _oros(g, P0, 2)
        cueva = colocar_onyria(g, P0, 3360, Zone.MANO)
        mano_antes = len(g.state.jugadores[P0].mano)

        g.aplicar(Action.jugar(cueva.uid))
        _pasar_respuestas(g)
        self.assertEqual(cueva.zona, Zone.LINEA_APOYO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes + 1)  # -1 +2

    def test_c3360_activada_destruir_bota_4_o_descarta_1(self):
        # Opción 1: oponente Bota 4
        g = partida_onyria(seed=4119)
        _vigilia(g, P0)
        _relleno_castillos(g, 6)
        cueva = colocar_onyria(g, P0, 3360, Zone.LINEA_APOYO)
        castillo_p1 = len(list(g.state.jugadores[P1].castillo))

        _activar(g, P0, cueva, "cueva_montesinos_bota_o_descarta", "botar_4")
        _pasar_respuestas(g)
        self.assertEqual(cueva.zona, Zone.CEMENTERIO)
        self.assertEqual(len(list(g.state.jugadores[P1].castillo)), castillo_p1 - 4)

        # Opción 2: oponente Descarta 1
        g2 = partida_onyria(seed=4120)
        _vigilia(g2, P0)
        _relleno_castillos(g2)
        cueva2 = colocar_onyria(g2, P0, 3360, Zone.LINEA_APOYO)
        en_mano_p1 = colocar_onyria(g2, P1, ORO_SIN, Zone.MANO)

        _activar(g2, P0, cueva2, "cueva_montesinos_bota_o_descarta", "descartar_1")
        _pasar_respuestas(g2)
        if g2.elecciones and g2.elecciones[0].tipo.name == "CARTAS":
            g2.aplicar(Action.elegir_cartas([en_mano_p1.uid]))
        _pasar_respuestas(g2)
        self.assertEqual(cueva2.zona, Zone.CEMENTERIO)
        self.assertEqual(en_mano_p1.zona, Zone.CEMENTERIO)

    def test_c3360_cementerio_sube_antes_barajar_o_desterrar_f4b1(self):
        # Caso 1: oponente va a Barajar cartas de TU Cementerio (controlas Aliado) -> sube ANTES
        g = partida_onyria(seed=4121)
        _vigilia(g, P1)
        _relleno_castillos(g)
        cueva = colocar_onyria(g, P0, 3360, Zone.CEMENTERIO)
        colocar_onyria(g, P0, ALIADO_C1, Zone.LINEA_DEFENSA)

        EF.aplicar(g, ["barajar"], P1, n=1, objetivo="cementerio", de="oponente")
        _pasar_respuestas(g)
        self.assertEqual(cueva.zona, Zone.MANO)

        # Caso 2: oponente va a Desterrar cartas de SU PROPIO Cementerio -> Cueva también sube
        g2 = partida_onyria(seed=4122)
        _vigilia(g2, P1)
        _relleno_castillos(g2)
        cueva2 = colocar_onyria(g2, P0, 3360, Zone.CEMENTERIO)
        colocar_onyria(g2, P0, ALIADO_C1, Zone.LINEA_DEFENSA)
        cem_p1 = colocar_onyria(g2, P1, ORO_SIN, Zone.CEMENTERIO)

        EF.aplicar(g2, ["desterrar"], P1, n=1, zonas=[Zone.CEMENTERIO], a="controlador")
        _pasar_respuestas(g2)
        self.assertEqual(cueva2.zona, Zone.MANO)
        self.assertEqual(cem_p1.zona, Zone.DESTIERRO)

        # Caso 3 (negativo): si NO controlas Aliados, Cueva NO sube y es Desterrada
        g3 = partida_onyria(seed=4123)
        _vigilia(g3, P1)
        _relleno_castillos(g3)
        cueva3 = colocar_onyria(g3, P0, 3360, Zone.CEMENTERIO)

        EF.aplicar(g3, ["desterrar"], P1, n=1, zonas=[Zone.CEMENTERIO], a="rival")
        _pasar_respuestas(g3)
        self.assertEqual(cueva3.zona, Zone.DESTIERRO)

        # Caso 4 (negativo): efecto PROPIO no dispara la Cueva
        g4 = partida_onyria(seed=4124)
        _vigilia(g4, P0)
        _relleno_castillos(g4)
        cueva4 = colocar_onyria(g4, P0, 3360, Zone.CEMENTERIO)
        otro_cem = colocar_onyria(g4, P0, ORO_SIN, Zone.CEMENTERIO)
        colocar_onyria(g4, P0, ALIADO_C1, Zone.LINEA_DEFENSA)

        EF.aplicar(g4, ["desterrar"], P0, carta=otro_cem.uid, zonas=[Zone.CEMENTERIO])
        _pasar_respuestas(g4)
        self.assertEqual(cueva4.zona, Zone.CEMENTERIO)
        self.assertEqual(otro_cem.zona, Zone.DESTIERRO)

        # Caso 5 (negativo): si Cueva está en juego (no en Cementerio), NO sube
        g5 = partida_onyria(seed=4125)
        _vigilia(g5, P1)
        _relleno_castillos(g5)
        cueva5 = colocar_onyria(g5, P0, 3360, Zone.LINEA_APOYO)
        colocar_onyria(g5, P0, ALIADO_C1, Zone.LINEA_DEFENSA)
        cem_p1_b = colocar_onyria(g5, P1, ORO_SIN, Zone.CEMENTERIO)

        EF.aplicar(g5, ["desterrar"], P1, n=1, zonas=[Zone.CEMENTERIO], a="controlador")
        _pasar_respuestas(g5)
        self.assertEqual(cueva5.zona, Zone.LINEA_APOYO)
        self.assertEqual(cem_p1_b.zona, Zone.DESTIERRO)

        # Caso 6 (negativo): barajar/desterrar Cementerio con n=0 no dispara Cueva
        g6 = partida_onyria(seed=41251)
        _vigilia(g6, P1)
        _relleno_castillos(g6)
        cueva6 = colocar_onyria(g6, P0, 3360, Zone.CEMENTERIO)
        colocar_onyria(g6, P0, ALIADO_C1, Zone.LINEA_DEFENSA)
        EF.aplicar(g6, ["barajar"], P1, n=0, objetivo="cementerio", de="oponente")
        _pasar_respuestas(g6)
        self.assertEqual(cueva6.zona, Zone.CEMENTERIO)

    # ------------------------------------------------------------------
    # #3363 Dulcinea
    # ------------------------------------------------------------------
    def test_c3363_indestructible_y_al_ser_anulado_busca_aliado_u_oro(self):
        g = partida_onyria(seed=4126)
        _vigilia(g, P0)
        _oros(g, P0, 2)
        _talisman_anulador(g, 99050)
        g.state.jugadores[P0].castillo.clear()
        buscable = colocar_onyria(g, P0, ALIADO_C2, Zone.CASTILLO)
        colocar_onyria(g, P0, TOTEM_C2, Zone.CASTILLO)
        colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)

        dulcinea = colocar_onyria(g, P0, 3363, Zone.MANO)
        self.assertTrue(bool(dulcinea.texto_flags & K.KW_INDESTRUCTIBLE))
        anul = _colocar_sintetica(g, P1, 99050, Zone.MANO)

        g.aplicar(Action.jugar(dulcinea.uid))
        g.aplicar(Action.jugar(anul.uid))
        _pasar_respuestas(g)
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([buscable.uid]))
        _pasar_respuestas(g)

        self.assertEqual(dulcinea.zona, Zone.CEMENTERIO)
        self.assertEqual(buscable.zona, Zone.MANO)

    def test_c3363_etb_roba_1_y_baraja_coste_1_o_coste_2_rival(self):
        # Opción 1: Roba 1 y Baraja hasta 2 cartas de coste 1 en juego (de ambos)
        g = partida_onyria(seed=4127)
        _vigilia(g, P0)
        _relleno_castillos(g)
        _oros(g, P0, 2)
        dul = colocar_onyria(g, P0, 3363, Zone.MANO)
        c1_prop = colocar_onyria(g, P0, ARMA_C1, Zone.LINEA_APOYO)
        c1_riv = colocar_onyria(g, P1, ALIADO_C1, Zone.LINEA_DEFENSA)
        _neutralizar(g, c1_prop)
        _neutralizar(g, c1_riv)
        mano_antes = len(g.state.jugadores[P0].mano)

        g.aplicar(Action.jugar(dul.uid))
        _pasar_respuestas(g)
        self.assertTrue(g.elecciones and g.elecciones[0].tipo.name == "OPCION")
        g.aplicar(Action.elegir_opcion("coste_1"))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([c1_prop.uid, c1_riv.uid]))
        _pasar_respuestas(g)

        self.assertEqual(len(g.state.jugadores[P0].mano), mano_antes)  # -1 +1
        self.assertEqual(c1_prop.zona, Zone.CASTILLO)
        self.assertEqual(c1_riv.zona, Zone.CASTILLO)

        # Opción 2: Baraja hasta 1 carta oponente de coste 2
        g2 = partida_onyria(seed=4128)
        _vigilia(g2, P0)
        _relleno_castillos(g2)
        _oros(g2, P0, 2)
        dul2 = colocar_onyria(g2, P0, 3363, Zone.MANO)
        c2_riv = colocar_onyria(g2, P1, ALIADO_C2, Zone.LINEA_DEFENSA)
        c2_prop = colocar_onyria(g2, P0, ALIADO_C2_B, Zone.LINEA_DEFENSA)
        _neutralizar(g2, c2_riv)
        _neutralizar(g2, c2_prop)

        g2.aplicar(Action.jugar(dul2.uid))
        _pasar_respuestas(g2)
        g2.aplicar(Action.elegir_opcion("coste_2_rival"))
        if g2.elecciones and g2.elecciones[0].tipo.name == "CARTAS":
            self.assertEqual(list(g2.elecciones[0].candidatos), [c2_riv.uid])
            g2.aplicar(Action.elegir_cartas([c2_riv.uid]))
        _pasar_respuestas(g2)
        self.assertEqual(c2_riv.zona, Zone.CASTILLO)
        self.assertEqual(c2_prop.zona, Zone.LINEA_DEFENSA)

    # ------------------------------------------------------------------
    # #3368 Miguel de Cervantes
    # ------------------------------------------------------------------
    def test_c3368_activada_pone_aliado_cementerio_sin_habilidad(self):
        g = partida_onyria(seed=4129)
        _vigilia(g, P0)
        _relleno_castillos(g)
        cerv = colocar_onyria(g, P0, 3368, Zone.RESERVA_ORO)
        a_c2 = colocar_onyria(g, P0, ALIADO_C2, Zone.CEMENTERIO)
        a_c3 = colocar_onyria(g, P0, ALIADO_C3, Zone.CEMENTERIO)
        en_mesa = colocar_onyria(g, P0, ALIADO_C1, Zone.LINEA_DEFENSA)

        # Si controlas Aliados, no se puede activar
        self.assertEqual(activaciones_onyria(g, cerv), [])

        # Al dejar de controlar Aliados, sí se activa y solo elige coste <= 2
        g.state.mover(en_mesa, Zone.CEMENTERIO, razon="test")
        _activar(g, P0, cerv, "miguel_de_cervantes_pone_aliado_cementerio")
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            self.assertNotIn(a_c3.uid, g.elecciones[0].candidatos)
            self.assertIn(a_c2.uid, g.elecciones[0].candidatos)
            g.aplicar(Action.elegir_cartas([a_c2.uid]))
        _pasar_respuestas(g)

        self.assertEqual(a_c2.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(C.silenciada(g, a_c2))
        self.assertEqual(a_c3.zona, Zone.CEMENTERIO)

    def test_c3368_disparada_aliado_anulado_coste_2_genera_oro(self):
        g = partida_onyria(seed=4130)
        _vigilia(g, P0)
        _relleno_castillos(g)
        _oros(g, P0, 6)
        _talisman_anulador(g, 99060)

        colocar_onyria(g, P0, 3368, Zone.RESERVA_ORO)
        from plantilla_onyria import neutralizar_onyria
        a_c1 = colocar_onyria(g, P0, ALIADO_C1, Zone.MANO)
        a_c2 = colocar_onyria(g, P0, ALIADO_C2, Zone.MANO)
        a_c2_b = colocar_onyria(g, P0, ALIADO_C2_B, Zone.MANO)
        neutralizar_onyria(g, g.db.get(a_c1.def_id))
        neutralizar_onyria(g, g.db.get(a_c2.def_id))
        neutralizar_onyria(g, g.db.get(a_c2_b.def_id))
        anul1 = _colocar_sintetica(g, P1, 99060, Zone.MANO)
        anul2 = _colocar_sintetica(g, P1, 99060, Zone.MANO)
        anul3 = _colocar_sintetica(g, P1, 99060, Zone.MANO)

        # Aliado coste 1 anulado: NO genera Oro
        g.aplicar(Action.jugar(a_c1.uid))
        g.aplicar(Action.jugar(anul1.uid))
        _pasar_respuestas(g)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)

        # Aliado coste 2 anulado: SÍ genera 1 Oro restringido a Aliados coste 2+
        g.aplicar(Action.jugar(a_c2.uid))
        g.aplicar(Action.jugar(anul2.uid))
        _pasar_respuestas(g)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 1)
        creds = g.state.jugadores[P0].creditos_oro_virtual
        self.assertEqual(len(creds), 1)
        self.assertEqual(creds[0].restriccion.coste_impreso_min, 2)

        # 1/turno: jugar a_c2_b consume el Oro virtual generado (para Aliado coste 2+)
        # y al ser anulado el mismo turno NO genera un segundo Oro virtual.
        g.aplicar(Action.jugar(a_c2_b.uid))
        g.aplicar(Action.jugar(anul3.uid))
        _pasar_respuestas(g)
        self.assertEqual(g.state.jugadores[P0].oro_virtual, 0)

    # ------------------------------------------------------------------
    # #3374 Hattori Hanzo (F4B-2)
    # ------------------------------------------------------------------
    def test_c3374_furia_imbloqueable_y_activada_mas2_dano_destierro(self):
        g = partida_onyria(seed=4131)
        _vigilia(g, P0)
        _relleno_castillos(g)
        hanzo = colocar_onyria(g, P0, 3374, Zone.LINEA_DEFENSA)
        self.assertTrue(bool(hanzo.texto_flags & K.KW_FURIA))
        self.assertTrue(bool(hanzo.texto_flags & K.KW_IMBLOQUEABLE))

        f_antes = g.fuerza_efectiva(hanzo)
        _activar(g, P0, hanzo, "hattori_hanzo_fuerza_y_destierro")
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([hanzo.uid]))
        _pasar_respuestas(g)

        self.assertEqual(g.fuerza_efectiva(hanzo), f_antes + 2)
        self.assertEqual(g.destino_dano_combate(hanzo), "destierro")
        # 1/turno
        self.assertEqual(
            [a for a in activaciones_onyria(g, hanzo)
             if "hattori_hanzo_fuerza_y_destierro" in _clave_de(g, hanzo, a)],
            [],
        )

    def test_c3374_respuesta_afectado_sube_y_muestra_aliado_c2_f4b2(self):
        # Caso 1: efecto OPONENTE afecta a Hanzo -> sube a Mano y pone Aliado coste 2 en juego
        g = partida_onyria(seed=4132)
        _vigilia(g, P1)
        _talisman_destruye_aliados(g, 99070, n=1, de="rival", coste=0)
        g.state.jugadores[P0].castillo.clear()
        colocar_onyria(g, P0, ORO_SIN, Zone.CASTILLO)
        al_c2 = colocar_onyria(g, P0, ALIADO_C2, Zone.CASTILLO)
        colocar_onyria(g, P0, ALIADO_C1, Zone.CASTILLO)
        colocar_onyria(g, P1, ORO_SIN, Zone.CASTILLO)
        _neutralizar(g, al_c2)

        hanzo = colocar_onyria(g, P0, 3374, Zone.LINEA_DEFENSA)
        tal = _colocar_sintetica(g, P1, 99070, Zone.MANO)

        g.aplicar(Action.jugar(tal.uid))
        if g.elecciones and g.elecciones[0].tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas([hanzo.uid]))
        _activar(g, P0, hanzo, "hattori_hanzo_sube_cuando_afectado")
        _pasar_respuestas(g)

        self.assertEqual(hanzo.zona, Zone.MANO)
        self.assertEqual(al_c2.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(list(g.state.jugadores[P0].castillo)), 2)

        # Caso 2: efecto PROPIO afecta a Hanzo (origen="cualquiera") -> también dispara
        g2 = partida_onyria(seed=4133)
        _vigilia(g2, P0)
        _talisman_destruye_aliados(g2, 99071, n=1, de="propio", coste=0)
        g2.state.jugadores[P0].castillo.clear()
        al_c2_b = colocar_onyria(g2, P0, ALIADO_C2, Zone.CASTILLO)
        colocar_onyria(g2, P0, ORO_SIN, Zone.CASTILLO)
        colocar_onyria(g2, P1, ORO_SIN, Zone.CASTILLO)
        _neutralizar(g2, al_c2_b)

        hanzo2 = colocar_onyria(g2, P0, 3374, Zone.LINEA_DEFENSA)
        tal_prop = _colocar_sintetica(g2, P0, 99071, Zone.MANO)
        g2.aplicar(Action.jugar(tal_prop.uid))
        if g2.elecciones and g2.elecciones[0].tipo.name == "CARTAS":
            g2.aplicar(Action.elegir_cartas([hanzo2.uid]))
        _activar(g2, P0, hanzo2, "hattori_hanzo_sube_cuando_afectado")
        _pasar_respuestas(g2)
        self.assertEqual(hanzo2.zona, Zone.MANO)
        self.assertEqual(al_c2_b.zona, Zone.LINEA_DEFENSA)

        # Caso 3 (negativo): si otro Aliado es afectado, Hanzo NO puede responder (solo_fuente)
        g3 = partida_onyria(seed=4134)
        _vigilia(g3, P1)
        _relleno_castillos(g3)
        _talisman_destruye_aliados(g3, 99072, n=1, de="rival", coste=0)
        hanzo3 = colocar_onyria(g3, P0, 3374, Zone.LINEA_DEFENSA)
        otro3 = colocar_onyria(g3, P0, ALIADO_C1, Zone.LINEA_DEFENSA)
        _neutralizar(g3, otro3)
        tal3 = _colocar_sintetica(g3, P1, 99072, Zone.MANO)

        g3.aplicar(Action.jugar(tal3.uid))
        if g3.elecciones and g3.elecciones[0].tipo.name == "CARTAS":
            g3.aplicar(Action.elegir_cartas([otro3.uid]))
        if g3.elecciones and g3.elecciones[0].tipo.name == "RESPUESTA":
            self.assertEqual(
                [a for a in activaciones_onyria(g3, hanzo3)
                 if "hattori_hanzo_sube_cuando_afectado" in _clave_de(g3, hanzo3, a)],
                [],
            )
            _pasar_respuestas(g3)

        # Caso 4 (negativo): si Hanzo NO puede salir del juego, no muestra ni pone Aliado coste 2
        g4 = partida_onyria(seed=4135)
        _vigilia(g4, P1)
        _registrar_def_sintetica(
            g4, 99073, "DebilitarTest99073", CardType.TALISMAN, 0,
            {
                "resolucion_talisman": {
                    "objetivos_declaracion": [
                        {
                            "clave": "obj",
                            "clase": "carta",
                            "zonas": ["en_juego"],
                            "de": "rival",
                            "filtro": "aliado",
                            "n": 1,
                            "minimo": 1,
                        }
                    ],
                    "programa": [
                        {
                            "v": "modificar_fuerza",
                            "params": {
                                "carta": {"ref": "obj"},
                                "n": 1,
                                "signo": "pierde",
                                "duracion": "turno",
                            },
                        }
                    ],
                }
            },
        )
        g4.state.jugadores[P0].castillo.clear()
        al_c2_c = colocar_onyria(g4, P0, ALIADO_C2, Zone.CASTILLO)
        colocar_onyria(g4, P1, ORO_SIN, Zone.CASTILLO)
        hanzo4 = colocar_onyria(g4, P0, 3374, Zone.LINEA_DEFENSA)
        hanzo4.no_puede_salir_hasta_turno = g4.state.turno + 1
        tal4 = _colocar_sintetica(g4, P1, 99073, Zone.MANO)

        g4.aplicar(Action.jugar(tal4.uid))
        if g4.elecciones and g4.elecciones[0].tipo.name == "CARTAS":
            g4.aplicar(Action.elegir_cartas([hanzo4.uid]))
        _activar(g4, P0, hanzo4, "hattori_hanzo_sube_cuando_afectado")
        _pasar_respuestas(g4)

        self.assertEqual(hanzo4.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(al_c2_c.zona, Zone.CASTILLO)


if __name__ == "__main__":
    unittest.main()
