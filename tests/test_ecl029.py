"""ECL-029 (D.TRIGMOV): P7 (#300 Lucifer en el Cementerio), P5 (#089/#233
escudo en linea), P8c (#114 Los Siete Sellos), P1 (#004/#054 Uriel jugable
desde el Destierro), P3 (#126 Arakiel) y P8a/P8b (#071 Camael, #112 Diadema).

Criterio: F4_adopciones.md (Adopciones de ECL-029) y el dictamen
ECL-029_trigmov.md. Registro: F4_ecl029.md.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    DB, Action, CardInst, CardType, PlantillaCartas, TP, Zone, colocar,
    candidatas_fixture, elegir_fixture, entrada_de, eventos, jugar_desde_mano,
    partida, poner_oro_en_reserva, relleno,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.costes import Coste, pagar_accion, puede_pagar_accion  # noqa: E402
from myl.engine.game import GameError  # noqa: E402
from test_cartas_oleada3_trigmov import (  # noqa: E402
    al_tope, con_filler_encima, en_juego, pasar_decisiones,
)
from test_disparadores_movimiento import (  # noqa: E402
    fixture, llenar, nueva, snapshot,
)
from tests import test_anular as A  # noqa: E402
from tests.test_buscar_jugar_talismanes import oros  # noqa: E402

P0, P1 = 0, 1


def cp(g, criterio):
    return [e for e in eventos(g, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == criterio]


def elegir_objetivo(g, uid, limite=10):
    """Declara las disparadas y elige ``uid`` en la ranura `objetivo`."""
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        elif e.parametro == "objetivo" and uid in e.candidatos:
            g.aplicar(Action.elegir_cartas((uid,)))
        else:
            pasar_decisiones(g, limite=1)


# ======================================================================
# P7 - #300 Lucifer: la rama del Cementerio
# ======================================================================
class P7LuciferCementerio(PlantillaCartas):
    def _escena(self, seed, de=P1):
        g = nueva(seed)
        llenar(g, 8)
        l = en_juego(g, P0, 300)
        victima = colocar(g, de, 300, Zone.CEMENTERIO)    # tiene Exhumar
        return g, l, victima

    def _entra_oro(self, g):
        poner_oro_en_reserva(g, fixture(g, P0, Zone.MANO, CardType.ORO))

    def test_c300_p7_entrada_del_catalogo_completa(self):
        self.assert_entrada(300, completo_carta=True)

    def test_c300_p7_un_cementerio_rival_es_objetivo_del_paso_a(self):
        g, l, v = self._escena(2901)
        self._entra_oro(g)
        for _ in range(4):
            e = g.elecciones[0]
            if e.parametro == "objetivo":
                break
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        self.assertEqual(g.elecciones[0].parametro, "objetivo")
        self.assertIn(v.uid, g.elecciones[0].candidatos)

    def test_c300_p7_el_cementerio_propio_tambien_es_objetivo(self):
        g, l, v = self._escena(2902, de=P0)
        self._entra_oro(g)
        elegir_objetivo(g, v.uid)
        self.assertTrue(C.silenciada(g, v))

    def test_c300_p7_la_carta_del_cementerio_rival_pierde_su_habilidad(self):
        g, l, v = self._escena(2903)
        self.assertTrue(g._tiene_exhumar(v))
        self._entra_oro(g)
        elegir_objetivo(g, v.uid)
        self.assertTrue(C.silenciada(g, v))
        self.assertFalse(g._tiene_exhumar(v))

    def test_c300_p7_sin_habilidad_no_se_ofrece_exhumarla(self):
        g, l, v = self._escena(2904, de=P0)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertIn(v, g.exhumables(P0))
        self._entra_oro(g)
        elegir_objetivo(g, v.uid)
        self.assertNotIn(v, g.exhumables(P0))

    def test_c300_p7_el_silencio_termina_al_salir_del_cementerio(self):
        g, l, v = self._escena(2905)
        self._entra_oro(g)
        elegir_objetivo(g, v.uid)
        self.assertTrue(C.silenciada(g, v))
        g.state.mover(v, Zone.DESTIERRO)
        self.assertFalse(C.silenciada(g, v))
        g.state.mover(v, Zone.CEMENTERIO)           # copia nueva
        self.assertFalse(C.silenciada(g, v))
        self.assertEqual(
            [e for e in v.efectos_temporales if e.clave == "silencio"], [])

    def test_c300_p7_el_silencio_dura_hasta_tu_proximo_turno(self):
        g, l, v = self._escena(2906)
        self._entra_oro(g)
        elegir_objetivo(g, v.uid)
        g.state.expirar_efectos_fin_turno()
        self.assertTrue(C.silenciada(g, v))
        g.state.expirar_efectos_comienzo_turno(P1)  # no es el turno del Lucifer
        self.assertTrue(C.silenciada(g, v))
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertFalse(C.silenciada(g, v))

    def test_c300_p7_activada_del_cementerio_deja_de_estar_disponible(self):
        g, l, v = self._escena(2907, de=P0)
        self.assertTrue(C.puede_activar_habilidades(g, v)[0])
        self._entra_oro(g)
        elegir_objetivo(g, v.uid)
        self.assertFalse(C.puede_activar_habilidades(g, v)[0])
        self.assertFalse(C.puede_disparar_habilidades(g, v)[0])

    def test_c300_p7_abraham_en_el_cementerio_es_inmune(self):
        g, l, _ = self._escena(2908)
        abraham = colocar(g, P1, 89, Zone.CEMENTERIO)
        self._entra_oro(g)
        elegir_objetivo(g, abraham.uid)
        self.assertFalse(C.silenciada(g, abraham))
        self.assertEqual(
            [e.datos["motivo"] for e in eventos(g, "objetivo_no_vigente")],
            ["inmunidad"])

    def test_c300_p7_si_la_carta_sale_antes_del_paso_e_se_resuelve_al_0(self):
        g, l, v = self._escena(2909)
        self._entra_oro(g)
        # Paso A: se declara el objetivo; antes de resolver la copia cambia.
        for _ in range(6):
            e = g.elecciones[0]
            if e.parametro == "objetivo":
                g.aplicar(Action.elegir_cartas((v.uid,)))
                break
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        g.state.mover(v, Zone.DESTIERRO)
        g.state.mover(v, Zone.CEMENTERIO)
        pasar_decisiones(g)
        self.assertFalse(C.silenciada(g, v))

    def test_c300_p7_la_carta_en_juego_sigue_siendo_objetivo(self):
        g, l, v = self._escena(2910)
        victima = fixture(g, P1, Zone.LINEA_DEFENSA, CardType.ALIADO,
                          coste_min=1)
        self._entra_oro(g)
        elegir_objetivo(g, victima.uid)
        self.assertTrue(C.silenciada(g, victima))
        self.assertFalse(C.silenciada(g, v))


# ======================================================================
# P5 - #089 Abraham / #233 Miguel Grau: escudo en linea
# ======================================================================
class P5AbrahamEscudoEnLinea(PlantillaCartas):
    def _escena(self, seed, castillo=10):
        g = nueva(seed)
        llenar(g, castillo)
        a = al_tope(g, P0, 89)
        f = con_filler_encima(g, P0)
        return g, a, f

    def test_c089_p5_la_rama_desterrar_ya_no_es_una_disparada(self):
        e = entrada_de(89)
        self.assertEqual(
            [p["evento"] for p in e["programa"]], ["comienzo_turno"])
        self.assertTrue(e["interrumpe_movimiento"])
        self.assert_entrada(89, completo_carta=True)

    def test_c089_p5_desterrar_del_tope_por_efecto_oponente_corta_el_resto(self):
        g, a, f = self._escena(2951)
        resto = g.state.jugadores[P0].castillo[2]
        antes = len(g.state.jugadores[P0].castillo)
        movidas = E.desterrar(g, P1, n=3, a="rival", zonas=("castillo",))
        self.assertEqual(len(movidas), 2)
        self.assertEqual((f.zona, a.zona), (Zone.DESTIERRO, Zone.DESTIERRO))
        self.assertIs(resto.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 2)

    def test_c089_p5_en_linea_sin_disparada_sin_paso_d_ni_eleccion(self):
        g, a, f = self._escena(2952)
        E.desterrar(g, P1, n=3, a="rival", zonas=("castillo",))
        self.assertEqual(list(g.elecciones), [])
        self.assertEqual(eventos(g, "movida_dispara"), [])
        self.assertEqual(eventos(g, "movida_efecto"), [])
        self.assertEqual(len(eventos(g, "desterrar_interrumpido")), 1)

    def test_c089_p5_no_consume_el_limite_por_defecto(self):
        g, a, f = self._escena(2953)
        E.desterrar(g, P1, n=3, a="rival", zonas=("castillo",))
        self.assertEqual(
            [e for e in eventos(g, "disparada_declarada")
             if e.datos.get("carta") == a.uid], [])

    def test_c089_p5_el_resto_del_efecto_sigue_si_no_va_tras_luego(self):
        # «Destierra tres del tope y Roba una carta»: Robar no es parte de
        # lo que se detiene.
        g, a, f = self._escena(2954)
        E.desterrar(g, P1, n=3, a="rival", zonas=("castillo",))
        mano = len(g.state.jugadores[P1].mano)
        E.robar(g, P1, n=1)
        self.assertEqual(len(g.state.jugadores[P1].mano), mano + 1)

    def test_c089_p5_tras_luego_no_se_aplica(self):
        g, a, f = self._escena(2955)
        mano = len(g.state.jugadores[P1].mano)
        r = E.luego(g, P1, verbos_1=["desterrar"], verbos_2=["robar"],
                    n=3, a="rival", zonas=("castillo",))
        self.assertEqual(r["cumplimiento"], "incompleta")
        self.assertEqual(len(g.state.jugadores[P1].mano), mano)

    def test_c089_p5_efecto_propio_no_interrumpe(self):
        g, a, f = self._escena(2956)
        resto = g.state.jugadores[P0].castillo[2]
        E.desterrar(g, P0, n=3, a="propio", zonas=("castillo",))
        self.assertEqual(resto.zona, Zone.DESTIERRO)

    def test_c089_p5_oponente_se_mide_por_el_controlador_del_efecto(self):
        # La fuente es una carta de P0 (dueno de Abraham) pero el efecto lo
        # controla P1: es un efecto oponente.
        g, a, f = self._escena(2957)
        ajena = fixture(g, P0, Zone.LINEA_DEFENSA, CardType.ALIADO)
        resto = g.state.jugadores[P0].castillo[2]
        movidas = g.desterrar_varias([f, a, resto], fuente=ajena,
                                     controlador=P1)
        self.assertEqual(len(movidas), 2)
        self.assertIs(resto.zona, Zone.CASTILLO)

    def test_c089_p5_el_marco_fija_al_controlador_del_efecto(self):
        from myl.engine.marcos import MarcoHabilidad
        g, a, f = self._escena(2958)
        ajena = fixture(g, P0, Zone.LINEA_DEFENSA, CardType.ALIADO)
        resto = g.state.jugadores[P0].castillo[2]
        marco = MarcoHabilidad(id=991, controlador=P1, fuente=ajena.uid)
        marco.en_e = True
        g.en_curso.append(marco)
        try:
            movidas = g.desterrar_varias([f, a, resto], fuente=ajena)
        finally:
            g.en_curso.remove(marco)
        self.assertEqual(len(movidas), 2)

    def test_c089_p5_un_coste_de_desterrar_no_la_activa(self):
        g, a, f = self._escena(2959)
        resto = g.state.jugadores[P0].castillo[2]
        c = Coste(accion="desterrar", n=3, zona="castillo",
                  texto="Destierra tres cartas del tope de tu Castillo")
        ok, _ = puede_pagar_accion(g, P0, c)
        if ok:
            try:
                pagar_accion(g, P0, c)
            except Exception:
                pass
        # Nunca se corta un coste: o se paga entero o no se paga.
        self.assertEqual(eventos(g, "desterrar_interrumpido"), [])
        self.assertEqual(eventos(g, "movida_dispara"), [])
        if ok:
            self.assertEqual(resto.zona, Zone.DESTIERRO)

    def test_c089_p5_la_razon_de_coste_no_interrumpe_aunque_haya_fuente(self):
        g, a, f = self._escena(2960)
        rival = fixture(g, P1, Zone.LINEA_DEFENSA, CardType.ALIADO)
        resto = g.state.jugadores[P0].castillo[2]
        g.desterrar_varias([f, a, resto], razon="coste_desterrar",
                           fuente=rival)
        self.assertIs(resto.zona, Zone.DESTIERRO)

    def test_c089_p5_botado_por_dano_sigue_siendo_escudo_de_dano(self):
        g, a, f = self._escena(2962)
        antes = len(g.state.jugadores[P0].castillo)
        E.botar(g, P1, n=4, a="rival")
        self.assertEqual(a.zona, Zone.DESTIERRO)
        self.assertEqual(f.zona, Zone.CEMENTERIO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 2)
        self.assertEqual(eventos(g, "movida_dispara"), [])

    def test_c089_p5_dano_propio_tambien_es_escudo_de_dano(self):
        g, a, f = self._escena(2963)
        antes = len(g.state.jugadores[P0].castillo)
        E.botar(g, P0, n=4, a="propio")
        self.assertEqual(a.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 2)

    def test_c233_p5_miguel_grau_botado_por_dano_es_escudo_en_linea(self):
        g = nueva(2964)
        llenar(g, 10)
        m = al_tope(g, P0, 233)
        antes = len(g.state.jugadores[P0].castillo)
        E.botar(g, P1, n=3, a="rival")
        self.assertEqual(m.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].castillo), antes - 1)
        self.assertEqual(list(g.elecciones), [])
        self.assertEqual(eventos(g, "movida_dispara"), [])

    def test_c233_p5_un_coste_de_botar_no_activa_el_escudo(self):
        g = nueva(2965)
        llenar(g, 10)
        m = al_tope(g, P0, 233)
        c = Coste(accion="botar", n=2, texto="Bota dos cartas")
        pagar_accion(g, P0, c)
        self.assertEqual(m.zona, Zone.CEMENTERIO)
        self.assertEqual(eventos(g, "escudo_dano"), [])


# ======================================================================
# P8c - #114 Los Siete Sellos: exime solo los costes adicionales (B2)
# ======================================================================
def otro_no_sello(g):
    return next(x for x in DB.all() if x.tipo is CardType.TALISMAN
                and x.coste_oro is not None
                and x.numero.lstrip("0") not in
                {"42", "61", "62", "106", "107", "140", "169"})


class P8cSieteSellos(PlantillaCartas):
    def _escena(self, seed, con_siete=True, jugador=P0):
        from test_cartas_oleada3_cant import poner_def
        g = nueva(seed)
        llenar(g, 10)
        if con_siete:
            siete = colocar(g, jugador, 114, Zone.RESERVA_ORO)
            g.registrar_habilidades_de(siete)
        else:
            siete = None
        raguel = colocar(g, P1, 120, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(raguel)
        sello = colocar(g, jugador, 62, Zone.MANO)       # Talisman Sello
        d = next(x for x in DB.all() if x.tipo is CardType.TALISMAN
                 and x.coste_oro is not None and x.id != sello.def_id)
        otro = poner_def(g, jugador, d, Zone.MANO)       # Talisman no Sello
        g.state.registrar_historial(jugador, "jugada", tipo_carta="talisman",
                                    coste=1)
        return g, siete, sello, otro

    def test_c114_p8c_entrada_del_catalogo_completa(self):
        e = self.assert_entrada(114, completo_carta=True)
        self.assertEqual(e["exime_costes_adicionales"], {"filtro": "sello"})

    def test_c114_p8c_sin_los_siete_sellos_el_sello_paga_el_recargo(self):
        g, _, sello, otro = self._escena(2981, con_siete=False)
        self.assertEqual(g.coste_efectivo(sello, jugador=P0),
                         g.db.get(sello.def_id).coste_oro + 1)

    def test_c114_p8c_con_los_siete_sellos_el_sello_no_paga_adicionales(self):
        g, _, sello, otro = self._escena(2982)
        self.assertEqual(g.coste_efectivo(sello, jugador=P0),
                         g.db.get(sello.def_id).coste_oro)
        self.assertEqual(g.coste_adicional_total(sello, P0), 0)

    def test_c114_p8c_un_talisman_que_no_es_sello_sigue_pagando(self):
        g, _, sello, otro = self._escena(2983)
        self.assertEqual(g.coste_efectivo(otro, jugador=P0),
                         g.db.get(otro.def_id).coste_oro + 1)

    def test_c114_p8c_solo_para_su_controlador(self):
        g, siete, sello, otro = self._escena(2984)
        ajeno = colocar(g, P1, 61, Zone.MANO)            # Sello del oponente
        g.state.registrar_historial(P1, "jugada", tipo_carta="talisman",
                                    coste=1)
        self.assertEqual(g.coste_efectivo(ajeno, jugador=P1),
                         g.db.get(ajeno.def_id).coste_oro + 1)

    def test_c114_p8c_no_exime_el_coste_impreso(self):
        g, _, sello, _ = self._escena(2985)
        self.assertEqual(g.coste_efectivo(sello, jugador=P0),
                         g.db.get(sello.def_id).coste_oro)
        self.assertGreater(g.db.get(sello.def_id).coste_oro, 0)

    def test_c114_p8c_no_exime_los_aumentos_b1(self):
        g, _, sello, _ = self._escena(2986)
        entrada = dict(g.habilidades.get(sello.def_id) or {})
        entrada["coste_propio"] = [{"clave": "b1", "efecto": "aumentar",
                                    "n": 1}]
        g.habilidades[sello.def_id] = entrada
        self.assertEqual(g.coste_efectivo(sello, jugador=P0),
                         g.db.get(sello.def_id).coste_oro + 1)

    def test_c114_p8c_exime_el_recargo_de_jugar_sin_pagar_el_coste(self):
        g, siete, sello, _ = self._escena(2987)
        inca = colocar(g, P1, 208, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(inca)
        self.assertEqual(
            g.coste_adicional_total(sello, P0, sin_pagar_coste=True), 0)
        self.assertEqual(
            g.coste_adicional_total(sello, P0, sin_pagar_coste=True,
                                    sin_eximir=True), 2)

    def test_c114_p8c_sin_habilidad_no_exime(self):
        g, siete, sello, _ = self._escena(2988)
        g.state.silenciar(siete)
        self.assertTrue(C.silenciada(g, siete))
        self.assertEqual(g.coste_efectivo(sello, jugador=P0),
                         g.db.get(sello.def_id).coste_oro + 1)

    def test_c114_p8c_fuera_del_juego_no_exime(self):
        g, siete, sello, _ = self._escena(2989)
        g.state.mover(siete, Zone.CEMENTERIO, razon="prueba")
        self.assertEqual(g.coste_efectivo(sello, jugador=P0),
                         g.db.get(sello.def_id).coste_oro + 1)

    def test_c114_p8c_tambien_alcanza_a_un_sello_en_juego_su_habilidad(self):
        g, siete, sello, _ = self._escena(2990)
        en_mesa = colocar(g, P0, 61, Zone.LINEA_APOYO)
        self.assertEqual(g.exime_costes_adicionales(P0, en_mesa), [siete.uid])

    def test_c114_p8c_jugar_un_sello_cobra_menos_y_avisa_una_vez(self):
        from test_disparadores_movimiento import talisman
        g, siete, _, otro = self._escena(2991)
        sello = talisman(g, P0, numero=62)
        base = g.db.get(sello.def_id).coste_oro
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(base + 1):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(sello.uid))
        self.assertEqual(
            [e.datos["coste"] for e in eventos(g, "coste_pagado")], [base])
        self.assertEqual(len(cp(g, "CP-095")), 1)

    def test_c114_p8c_jugar_un_talisman_no_sello_cobra_todo_y_no_avisa(self):
        from test_disparadores_movimiento import talisman
        g, siete, _, otro = self._escena(2992)
        t = talisman(g, P0, numero=otro_no_sello(g).numero)
        base = g.db.get(t.def_id).coste_oro
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(base + 1):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(
            [e.datos["coste"] for e in eventos(g, "coste_pagado")],
            [base + 1])
        self.assertEqual(cp(g, "CP-095"), [])

    def test_c114_p8c_sin_recargo_que_eximir_no_avisa(self):
        from test_disparadores_movimiento import talisman
        g = nueva(2993)
        llenar(g, 10)
        siete = colocar(g, P0, 114, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(siete)
        sello = talisman(g, P0, numero=62)
        g.state.turno_de = g.state.activo = P0
        g.state.tp = TP.VIGILIA_LIBRE
        for _ in range(g.db.get(sello.def_id).coste_oro):
            g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(sello.uid))
        self.assertEqual(cp(g, "CP-095"), [])

    def test_c114_p8c_las_consultas_son_puras(self):
        g, siete, sello, _ = self._escena(2994)
        antes = snapshot(g)
        g.exime_costes_adicionales(P0, sello)
        g.coste_efectivo(sello, jugador=P0)
        g.acciones_legales()
        self.assertEqual(snapshot(g), antes)


# ======================================================================
# P1 - #004/#054 Uriel: "jugarlo de tu Destierro" es un permiso de jugar
# ======================================================================
def vigilia(g, jugador=P0):
    g.state.turno_de = g.state.activo = jugador
    g.state.tp = TP.VIGILIA_LIBRE


def jugar_del_destierro(uid):
    return Action.jugar(uid, via_destierro=True)


class P1UrielDestierro(PlantillaCartas):
    def _escena(self, seed, numero=4, oros=1):
        g = nueva(seed)
        llenar(g, 8)
        u = colocar(g, P0, numero, Zone.DESTIERRO)
        vigilia(g)
        for _ in range(oros):
            g.state.oro_de_prueba(P0)
        return g, u

    def test_c004_p1_entrada_del_catalogo_sin_activada_de_jugar(self):
        for n in (4, 54):
            e = self.assert_entrada(n, completo_carta=True)
            self.assertEqual(e["jugable_desde"], ["destierro"])
            self.assertEqual([a["clave"] for a in e["activadas"]],
                             ["activada:uriel_repartir_roba_destierra"])

    def test_c004_p1_sin_oro_no_se_ofrece(self):
        g, u = self._escena(2911, oros=0)
        self.assertNotIn(jugar_del_destierro(u.uid), g.acciones_legales())
        self.assertEqual(
            [a for a in g.acciones_legales()
             if a.uid == u.uid and a.tipo.name == "ACTIVAR_HABILIDAD"], [])

    def test_c004_p1_con_oro_en_la_vigilia_propia_se_ofrece_como_jugar(self):
        g, u = self._escena(2912)
        self.assertIn(jugar_del_destierro(u.uid), g.acciones_legales())
        # No hay ninguna activada que lo juegue.
        self.assertEqual(
            [a for a in g.acciones_legales()
             if a.uid == u.uid and a.tipo.name == "ACTIVAR_HABILIDAD"], [])

    def test_c004_p1_jugarlo_paga_su_coste_y_entra_en_juego(self):
        g, u = self._escena(2913)
        g.aplicar(jugar_del_destierro(u.uid))
        pasar_decisiones(g)
        self.assertIs(u.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(
            [e.datos["coste"] for e in eventos(g, "coste_pagado")], [1])
        self.assertEqual(eventos(g, "jugada_declarada")[0].datos["origen"],
                         "Destierro")

    def test_c054_p1_la_reimpresion_tambien(self):
        g, u = self._escena(2914, numero=54)
        self.assertIn(jugar_del_destierro(u.uid), g.acciones_legales())
        g.aplicar(jugar_del_destierro(u.uid))
        pasar_decisiones(g)
        self.assertIs(u.zona, Zone.LINEA_DEFENSA)

    def test_c004_p1_no_se_ofrece_en_la_guerra_ni_en_el_turno_rival(self):
        g, u = self._escena(2915)
        g.state.tp = TP.GUERRA_TALISMANES
        g.state.prioridad = P0
        g.state.pases_consecutivos = 0
        self.assertNotIn(jugar_del_destierro(u.uid), g.acciones_legales(P0))
        g.state.tp = TP.VIGILIA_LIBRE
        g.state.turno_de = g.state.activo = P1
        self.assertNotIn(jugar_del_destierro(u.uid), g.acciones_legales(P0))

    def test_c004_p1_solo_del_destierro_propio(self):
        g = nueva(2916)
        llenar(g, 8)
        u = colocar(g, P1, 4, Zone.DESTIERRO)
        vigilia(g)
        g.state.oro_de_prueba(P0)
        with self.assertRaises(GameError):
            g.aplicar(jugar_del_destierro(u.uid))
        self.assertIs(u.zona, Zone.DESTIERRO)

    def test_c004_p1_una_carta_sin_el_permiso_no_se_juega_del_destierro(self):
        g = nueva(2917)
        llenar(g, 8)
        x = fixture(g, P0, Zone.DESTIERRO, CardType.ALIADO, coste_max=1)
        vigilia(g)
        g.state.oro_de_prueba(P0)
        with self.assertRaises(GameError):
            g.aplicar(jugar_del_destierro(x.uid))
        self.assertNotIn(jugar_del_destierro(x.uid), g.acciones_legales())

    def test_c004_p1_no_es_una_habilidad_sin_marco_ni_limite_por_turno(self):
        g, u = self._escena(2918)
        otra = colocar(g, P0, 54, Zone.DESTIERRO)
        g.aplicar(jugar_del_destierro(u.uid))
        pasar_decisiones(g)
        self.assertEqual(eventos(g, "habilidad_declarada"), [])
        self.assertEqual(
            [m for m in g.en_curso if m.__class__.__name__ ==
             "MarcoHabilidad"], [])
        # El unico tope es el de un Uriel por turno, que cubre toda entrada.
        ok, _ = g.puede_entrar_en_juego(otra, P0, via="jugar")
        self.assertFalse(ok)

    def test_c004_p1_la_activada_de_uriel_no_gasta_el_permiso(self):
        g, u = self._escena(2919)
        en_mesa = en_juego(g, P0, 4)
        vigilia(g)
        otra = colocar(g, P0, 54, Zone.DESTIERRO)
        g.aplicar(Action.habilidad(en_mesa.uid))
        pasar_decisiones(g)
        ok, _ = g.puede_entrar_en_juego(otra, P0, via="jugar")
        self.assertTrue(ok)
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertIn(jugar_del_destierro(otra.uid), g.acciones_legales())

    def test_c004_p1_anulada_permanece_en_el_destierro_y_no_se_cancela(self):
        """FAQ de Alucard aplicada a Uriel: anulada, no cambia de zona."""
        g = A.preparar(2920, P0, "siempre")
        u = colocar(g, P0, 4, Zone.DESTIERRO)
        oros(g, P0, 1)
        an = A.anulador(g, P1)
        g.aplicar(jugar_del_destierro(u.uid))
        # El Paso D es de una JUGADA: solo se responde anulando.
        marco = g.en_curso[-1]
        self.assertEqual(marco.__class__.__name__, "MarcoJugada")
        g.aplicar(Action.jugar(an.uid))
        A.pasar_ventanas(g)
        self.assertIs(u.zona, Zone.DESTIERRO)
        self.assertFalse(u.jugandose)

    def test_c004_p1_no_se_combina_con_exhumar_ni_con_sin_coste(self):
        g, u = self._escena(2922)
        with self.assertRaises(GameError):
            g._jugar_carta(P0, u.uid, None, via_destierro=True,
                           via_exhumar=True)
        with self.assertRaises(GameError):
            g._jugar_carta(P0, u.uid, None, via_destierro=True,
                           sin_coste=True)
        self.assertIs(u.zona, Zone.DESTIERRO)

    def test_c004_p1_un_rechazo_no_cobra_ni_cambia_el_estado(self):
        g, u = self._escena(2923)
        otro = colocar(g, P0, 54, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(otro)
        g._registrar_entrada_para_limites(otro)        # un Uriel ya entro
        antes = snapshot(g)
        with self.assertRaises(GameError):
            g.aplicar(jugar_del_destierro(u.uid))
        self.assertEqual(snapshot(g), antes)

    def test_c004_p1_silenciado_por_nombre_no_se_ofrece(self):
        from myl.engine.cards import EFECTO_SILENCIO_NOMBRE
        g, u = self._escena(2924)
        otro = fixture(g, P1, Zone.LINEA_DEFENSA, CardType.ALIADO)
        g.state.agregar_efecto_temporal(
            otro, EFECTO_SILENCIO_NOMBRE, nombre=g.state.nombre_de(u))
        self.assertTrue(C.silenciada(g, u))
        self.assertNotIn(jugar_del_destierro(u.uid), g.acciones_legales())

    def test_c004_p1_la_consulta_es_pura(self):
        g, u = self._escena(2925)
        antes = snapshot(g)
        g.acciones_legales()
        g.jugables_desde_destierro(P0)
        self.assertEqual(snapshot(g), antes)

    def test_c004_p1_avisa_una_vez_solo_al_jugarlo(self):
        g, u = self._escena(2926)
        g.acciones_legales()
        self.assertEqual(cp(g, "CP-096"), [])
        g.aplicar(jugar_del_destierro(u.uid))
        pasar_decisiones(g)
        self.assertEqual(len(cp(g, "CP-096")), 1)

    def test_c004_p1_jugarlo_de_la_mano_no_avisa(self):
        g = nueva(2927)
        llenar(g, 8)
        u = colocar(g, P0, 4, Zone.MANO)
        vigilia(g)
        g.state.oro_de_prueba(P0)
        g.aplicar(Action.jugar(u.uid))
        pasar_decisiones(g)
        self.assertEqual(cp(g, "CP-096"), [])


# ======================================================================
# P3 - #126 Arakiel: "Descarta una carta para jugarlo sin pagar su coste"
# ======================================================================
MODO_BARAJA = "baraja_cementerios"
MODO_JUEGA = "descarta_y_juega_una_copia"


def conducir(g, modo, *, hasta=None, copia=None, limite=25):
    """Acepta la disparada, elige ``modo`` en el Paso A, acepta la primera
    carta de cada coste/seleccion, ``copia`` en la busqueda del Castillo y
    pasa las ventanas. Si ``hasta(g)`` se cumple, se detiene ahi."""
    for _ in range(limite):
        if not g.elecciones or (hasta is not None and hasta(g)):
            return
        e = g.elecciones[0]
        if e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        elif e.parametro == "modo":
            g.aplicar(Action.elegir_opcion(modo))
        elif e.clave.startswith("buscar") and copia is not None:
            g.aplicar(Action.elegir_cartas((copia.uid,)))
        elif e.tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:max(e.minimo, 1)])))
        elif e.tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        else:
            return


class P3Arakiel(PlantillaCartas):
    def _escena(self, seed, mano=2, cementerio=3):
        g = nueva(seed)
        llenar(g, 8)
        a = colocar(g, P0, 126, Zone.MANO)
        cartas = relleno(g, P0, Zone.MANO, mano) if mano else []
        if cementerio:
            relleno(g, P1, Zone.CEMENTERIO, cementerio)
        return g, a, cartas

    def test_c126_p3_entrada_del_catalogo_completa(self):
        e = self.assert_entrada(126, completo_carta=True)
        modos = e["programa"][0]["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos], [MODO_BARAJA, MODO_JUEGA])
        self.assertEqual(modos[1]["coste"],
                         {"tipo": "accion", "accion": "descartar", "n": 1})

    def test_c126_p3_los_dos_modos_se_eligen_en_el_paso_a(self):
        g, a, cartas = self._escena(2931)
        E.barajar(g, P0, carta=a.uid)
        conducir(g, MODO_JUEGA, hasta=lambda g: g.elecciones[0].parametro == "modo")
        e = g.elecciones[0]
        self.assertEqual(e.opciones, (MODO_BARAJA, MODO_JUEGA))
        # En el Paso A todavia no se ha pagado nada.
        self.assertTrue(all(c.zona is Zone.MANO for c in cartas))

    def test_c126_p3_descartar_para_jugarlo_sin_pagar_su_coste(self):
        g, a, cartas = self._escena(2932)
        E.barajar(g, P0, carta=a.uid)
        conducir(g, MODO_JUEGA, copia=a)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(
            [c.zona for c in cartas].count(Zone.CEMENTERIO), 1)
        self.assertEqual(eventos(g, "coste_pagado"), [])
        self.assertEqual(
            g.state.jugadores[P0].jugadas_sin_coste_este_turno, 1)
        self.assertTrue(
            eventos(g, "carta_jugada_declarada")[0].datos[
                "coste_impreso_exento"])

    def test_c126_p3_el_castillo_se_baraja_tras_la_busqueda(self):
        g, a, cartas = self._escena(2933)
        E.barajar(g, P0, carta=a.uid)
        conducir(g, MODO_JUEGA, copia=a)
        self.assertEqual(len(eventos(g, "buscar_resuelto")), 1)
        # Una vez al Barajar a Arakiel desde la Mano y otra tras la busqueda.
        barajados = [e for e in eventos(g, "barajar_castillo")
                     if e.jugador == P0]
        self.assertEqual(len(barajados), 2)
        orden = [e.tipo for e in g.state.log.events
                 if e.tipo in ("jugada_sin_coste", "barajar_castillo")]
        self.assertEqual(orden[-2:], ["jugada_sin_coste", "barajar_castillo"])

    def test_c126_p3_el_descarte_es_el_coste_se_paga_antes_del_paso_d(self):
        g, a, cartas = self._escena(2934)
        g.modo_ventana_respuesta = "siempre"
        E.barajar(g, P0, carta=a.uid)
        conducir(g, MODO_JUEGA, copia=a,
                 hasta=lambda g: g.elecciones[0].tipo.name == "RESPUESTA")
        self.assertEqual(g.elecciones[0].tipo.name, "RESPUESTA")
        self.assertEqual(
            [c.zona for c in cartas].count(Zone.CEMENTERIO), 1)   # Paso B
        self.assertIs(a.zona, Zone.CASTILLO)                       # aun no E

    def test_c126_p3_el_descarte_no_se_devuelve_si_ya_no_hay_copia(self):
        g, a, cartas = self._escena(2935)
        g.modo_ventana_respuesta = "siempre"
        E.barajar(g, P0, carta=a.uid)
        conducir(g, MODO_JUEGA,
                 hasta=lambda g: g.elecciones[0].tipo.name == "RESPUESTA")
        # Otro efecto saca a Arakiel del Castillo antes del Paso E.
        g.state.mover(a, Zone.MANO)
        conducir(g, MODO_JUEGA)
        self.assertIs(a.zona, Zone.MANO)
        self.assertEqual(
            [c.zona for c in cartas].count(Zone.CEMENTERIO), 1)
        self.assertEqual(eventos(g, "carta_jugada_declarada"), [])

    def test_c126_p3_sin_cartas_en_la_mano_no_se_ofrece_el_modo(self):
        g, a, cartas = self._escena(2936, mano=0, cementerio=3)
        E.barajar(g, P0, carta=a.uid)
        conducir(g, MODO_BARAJA,
                 hasta=lambda g: g.elecciones[0].parametro == "modo")
        # Un solo modo ofrecible: no se pregunta el modo.
        self.assertTrue(not g.elecciones
                        or g.elecciones[0].parametro != "modo")
        self.assertEqual(cp(g, "CP-097"), [])

    def test_c126_p3_sin_mano_ni_cementerios_la_disparada_no_se_utiliza(self):
        g, a, cartas = self._escena(2937, mano=0, cementerio=0)
        E.barajar(g, P0, carta=a.uid)
        conducir(g, MODO_JUEGA)
        self.assertIs(a.zona, Zone.CASTILLO)
        self.assertEqual(eventos(g, "carta_jugada_declarada"), [])

    def test_c126_p3_el_modo_barajar_sigue_funcionando_sin_descartar(self):
        g, a, cartas = self._escena(2938)
        cem = g.state.jugadores[P1].cementerio
        antes = len(cem)
        E.barajar(g, P0, carta=a.uid)
        conducir(g, MODO_BARAJA)
        self.assertEqual([c.zona for c in cartas],
                         [Zone.MANO] * len(cartas))
        self.assertLess(len(cem), antes)
        self.assertEqual(cp(g, "CP-097"), [])

    def test_c126_p3_cualquier_copia_del_castillo_vale(self):
        g, a, cartas = self._escena(2939)
        otra = colocar(g, P0, 126, Zone.CASTILLO)
        E.barajar(g, P0, carta=a.uid)
        conducir(g, MODO_JUEGA, copia=otra)
        self.assertIs(otra.zona, Zone.LINEA_DEFENSA)
        self.assertIs(a.zona, Zone.CASTILLO)

    def test_c126_p3_un_recargo_adicional_se_paga(self):
        g, a, cartas = self._escena(2940)
        inca = colocar(g, P0, 208, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(inca)
        g.state.oro_de_prueba(P0)
        E.barajar(g, P0, carta=a.uid)
        conducir(g, MODO_JUEGA, copia=a)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(
            [e.datos["coste"] for e in eventos(g, "coste_pagado")], [1])

    def test_c126_p3_avisa_una_vez_al_elegir_el_modo(self):
        g, a, cartas = self._escena(2941)
        E.barajar(g, P0, carta=a.uid)
        conducir(g, MODO_JUEGA, copia=a)
        self.assertEqual(len(cp(g, "CP-097")), 1)

    def test_c126_p3_las_consultas_no_avisan(self):
        g, a, cartas = self._escena(2942)
        g.acciones_legales()
        self.assertEqual(cp(g, "CP-097"), [])

    def test_c126_p3_descartado_no_dispara_la_rama(self):
        g, a, cartas = self._escena(2943)
        g.descartar_varias(P0, [a])
        conducir(g, MODO_JUEGA)
        self.assertEqual(cp(g, "CP-097"), [])
        self.assertIs(a.zona, Zone.CEMENTERIO)


# ======================================================================
# P8a - #071 Camael: ETB busca un Arma y la juega reduciendo su coste
# ======================================================================
def resolver_todo(g, *, origen=None, carta=None, limite=30):
    """Conduce las elecciones: acepta disparadas, ``origen`` en la OPCION de
    origen de Buscar, ``carta`` en la seleccion, la primera candidata en lo
    demas y no responder en el Paso D."""
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        if e.parametro == "declaracion_disparadores":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        elif e.tipo.name == "OPCION":
            op = origen if origen in (e.opciones or ()) else e.opciones[0]
            g.aplicar(Action.elegir_opcion(op))
        elif (carta is not None and carta.uid in (e.candidatos or ())
              and e.tipo.name == "CARTAS"):
            g.aplicar(Action.elegir_cartas((carta.uid,)))
        elif e.tipo.name == "CARTAS":
            g.aplicar(Action.elegir_cartas(tuple(e.candidatos[:max(e.minimo, 1)])))
        elif e.tipo.name == "RESPUESTA":
            g.aplicar(Action.no_responder())
        else:
            return


def arma_de_coste(g, coste):
    """Un Arma real de ese coste. Prefiere las que no tienen entrada (fixture
    estable) y, si el catalogo las ha conectado todas, una sin programa de
    disparo; el catalogo crece y no puede dejar el test sin candidata."""
    candidatas = [d for d in DB.all()
                  if d.tipo is CardType.ARMA and d.coste_oro == coste]
    libres = [d for d in candidatas if d.id not in g.habilidades]
    sin_programa = [
        d for d in candidatas
        if not (g.habilidades.get(d.id) or {}).get("programa")
    ]
    return (libres or sin_programa or candidatas)[0]


class P8aCamael(PlantillaCartas):
    def _escena(self, seed, zona=Zone.CEMENTERIO, coste_arma=1, oros=4):
        g = nueva(seed)
        llenar(g, 8)
        relleno(g, P0, Zone.LINEA_DEFENSA, 1)           # portador
        cam = colocar(g, P0, 71, Zone.MANO)
        d = arma_de_coste(g, coste_arma)
        arma = colocar(g, P0, d.numero, zona)
        for _ in range(oros):
            g.state.oro_de_prueba(P0)
        return g, cam, arma

    def test_c071_p8a_entrada_del_catalogo_completa(self):
        e = self.assert_entrada(71, completo_carta=True)
        self.assertEqual([p["evento"] for p in e["programa"]],
                         ["etb", "jugada"])

    def test_c071_p8a_el_etb_juega_un_arma_del_cementerio_reduciendo_un_oro(self):
        g, cam, arma = self._escena(2961, coste_arma=2)
        jugar_desde_mano(g, cam)
        resolver_todo(g, origen="cementerio_propio", carta=arma)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual(
            [e.datos["coste"] for e in eventos(g, "coste_pagado")], [2, 1])

    def test_c071_p8a_el_minimo_es_cero_y_no_es_jugar_sin_pagar_el_coste(self):
        g, cam, arma = self._escena(2962, coste_arma=1)
        jugar_desde_mano(g, cam)
        resolver_todo(g, origen="cementerio_propio", carta=arma)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual(
            [e.datos["coste"] for e in eventos(g, "coste_pagado")][-1], 0)
        self.assertEqual(
            g.state.jugadores[P0].jugadas_sin_coste_este_turno, 0)

    def test_c071_p8a_tambien_se_busca_en_el_castillo(self):
        g, cam, arma = self._escena(2963, zona=Zone.CASTILLO, coste_arma=2)
        jugar_desde_mano(g, cam)
        resolver_todo(g, origen="castillo_propio", carta=arma)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual(
            [e.datos["coste"] for e in eventos(g, "coste_pagado")], [2, 1])

    def test_c071_p8a_la_jugada_del_arma_dispara_la_jugada_de_camael(self):
        g, cam, arma = self._escena(2964, coste_arma=1)
        manos = relleno(g, P1, Zone.MANO, 2)
        mesa = relleno(g, P1, Zone.LINEA_DEFENSA, 1)[0]
        jugar_desde_mano(g, cam)
        resolver_todo(g, origen="cementerio_propio", carta=arma)
        descartadas = [c for c in manos if c.zona is Zone.CEMENTERIO]
        self.assertEqual(len(descartadas), 1)
        self.assertIs(mesa.zona, Zone.CASTILLO)

    def test_c071_p8a_sin_arma_no_hace_nada(self):
        g, cam, arma = self._escena(2965, coste_arma=1)
        g.state.mover(arma, Zone.DESTIERRO)
        jugar_desde_mano(g, cam)
        resolver_todo(g)
        self.assertIs(cam.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(
            [e.datos["coste"] for e in eventos(g, "coste_pagado")], [2])

    def test_c071_p8a_buscar_rechaza_reduccion_fuera_de_jugar(self):
        from myl.engine.efectos import ErrorDeEfecto
        g = nueva(2966)
        llenar(g, 8)
        with self.assertRaises(ErrorDeEfecto):
            E.buscar_castillo(g, P0, destino="mano",
                              reduccion_coste={"cantidad": 1, "minimo": 0})
        with self.assertRaises(ErrorDeEfecto):
            E.buscar_castillo(
                g, P0, destino="jugar", autorizar_jugar_desde_origen=True,
                sin_pagar_coste_impreso=True,
                reduccion_coste={"cantidad": 1, "minimo": 0})


# ======================================================================
# P8b - #112 Diadema Angelical: juega un Aliado o Totem y no puede ser Anulado
# ======================================================================
class P8bDiadema(PlantillaCartas):
    def _escena(self, seed, coste_aliado=2, oros=3):
        from test_cartas_oleada3_cant import poner_def
        g = nueva(seed)
        llenar(g, 8)
        di = colocar(g, P0, 112, Zone.MANO)
        d = elegir_fixture(
            g, [x for x in DB.all() if x.tipo is CardType.ALIADO
                and x.coste_oro == coste_aliado],
            motivo="Aliado de coste pedido")
        x = poner_def(g, P0, d, Zone.MANO)
        vigilia(g)
        for _ in range(oros):
            g.state.oro_de_prueba(P0)
        return g, di, x

    def test_c112_p8b_entrada_del_catalogo_completa(self):
        e = self.assert_entrada(112, completo_carta=True)
        self.assertEqual([a["clave"] for a in e["activadas"]],
                         ["activada:diadema_baraja_y_juega_aliado_o_totem"])

    def test_c112_p8b_se_ofrece_desde_la_mano_si_se_puede_pagar(self):
        g, di, x = self._escena(2971)
        self.assertIn(Action.habilidad(di.uid), g.acciones_legales())

    def test_c112_p8b_sin_oro_para_el_coste_no_se_ofrece(self):
        g, di, x = self._escena(2972, oros=0)
        self.assertNotIn(Action.habilidad(di.uid), g.acciones_legales())


    def test_c112_p8b_no_compromete_el_ultimo_oro_sin_recursos_para_jugar(self):
        from myl.engine.game import GameError
        g, di, x = self._escena(910523, coste_aliado=1, oros=1)
        accion = Action.habilidad(di.uid)
        oro = tuple(c.uid for c in g.state.jugadores[P0].reserva_oro)
        self.assertNotIn(accion, g.acciones_legales())
        with self.assertRaises(GameError):
            g.aplicar(accion)
        self.assertIs(di.zona, Zone.MANO)
        self.assertIs(x.zona, Zone.MANO)
        self.assertEqual(tuple(c.uid for c in g.state.jugadores[P0].reserva_oro), oro)
        self.assertFalse(eventos(g, "coste_pagado"))

    def test_c112_p8b_no_se_ofrece_sin_aliado_o_totem_pagable(self):
        g, di, x = self._escena(910524, oros=3)
        g.state.mover(x, Zone.CASTILLO, index="fondo", razon="fixture")
        self.assertNotIn(Action.habilidad(di.uid), g.acciones_legales())

    def test_c112_p8b_no_se_ofrece_si_la_carta_compatible_sigue_siendo_cara(self):
        g, di, x = self._escena(910525, coste_aliado=4, oros=3)
        self.assertNotIn(Action.habilidad(di.uid), g.acciones_legales())

    def test_c112_p8b_con_dos_oros_ofrece_y_cobra_ambos_sin_anulacion(self):
        g, di, x = self._escena(910526, coste_aliado=2, oros=2)
        accion = Action.habilidad(di.uid)
        self.assertIn(accion, g.acciones_legales())
        g.aplicar(accion)
        resolver_todo(g, carta=x)
        self.assertIs(di.zona, Zone.CASTILLO)
        self.assertIs(x.zona, Zone.LINEA_DEFENSA)
        self.assertEqual([e.datos["coste"] for e in eventos(g, "coste_pagado")], [1, 1])
        self.assertEqual(len(g.state.jugadores[P0].reserva_oro), 0)

    def test_c112_p8b_baraja_paga_un_oro_y_juega_reduciendo_un_oro(self):
        g, di, x = self._escena(2973, coste_aliado=2)
        g.aplicar(Action.habilidad(di.uid))
        resolver_todo(g, carta=x)
        self.assertIs(di.zona, Zone.CASTILLO)
        self.assertIs(x.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(
            [e.datos["coste"] for e in eventos(g, "coste_pagado")], [1, 1])

    def test_c112_p8b_el_minimo_de_la_reduccion_es_uno(self):
        g, di, x = self._escena(2974, coste_aliado=1)
        g.aplicar(Action.habilidad(di.uid))
        resolver_todo(g, carta=x)
        self.assertIs(x.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(
            [e.datos["coste"] for e in eventos(g, "coste_pagado")], [1, 1])

    def test_c112_p8b_la_jugada_no_puede_ser_anulada(self):
        g, di, x = self._escena(2975, coste_aliado=1)
        g.modo_ventana_respuesta = "siempre"
        an = A.anulador(g, P1)
        g.aplicar(Action.habilidad(di.uid))
        for _ in range(12):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.name == "RESPUESTA":
                jugadas = [m for m in g.en_curso
                           if m.__class__.__name__ == "MarcoJugada"]
                if jugadas:
                    break
                g.aplicar(Action.no_responder())
            elif e.tipo.name == "CARTAS":
                g.aplicar(Action.elegir_cartas((x.uid,)))
            else:
                break
        jugadas = [m for m in g.en_curso
                   if m.__class__.__name__ == "MarcoJugada"]
        self.assertEqual(len(jugadas), 1)
        self.assertIn("anular", jugadas[0].inmunidades_fijadas)
        self.assertFalse(g.puede_anular_marco(jugadas[0], an)[0])

    def test_c112_p8b_una_jugada_normal_si_se_puede_anular(self):
        g, di, x = self._escena(2976, coste_aliado=1)
        g.modo_ventana_respuesta = "siempre"
        an = A.anulador(g, P1)
        g.aplicar(Action.jugar(x.uid))
        jugadas = [m for m in g.en_curso
                   if m.__class__.__name__ == "MarcoJugada"]
        self.assertEqual(len(jugadas), 1)
        self.assertTrue(g.puede_anular_marco(jugadas[0], an)[0])

    def test_c112_p8b_solo_un_aliado_o_totem(self):
        from test_cartas_oleada3_cant import poner_def
        g, di, x = self._escena(2977, coste_aliado=1)
        d = elegir_fixture(g, candidatas_fixture(
            CardType.TALISMAN, g=g, coste=1, excluir=(251,)))
        tal = poner_def(g, P0, d, Zone.MANO)
        g.aplicar(Action.habilidad(di.uid))
        resolver_todo(g, carta=tal)
        self.assertIs(tal.zona, Zone.MANO)
        self.assertIs(x.zona, Zone.LINEA_DEFENSA)

    def test_c112_p8b_no_anulable_es_booleano_estricto(self):
        from myl.engine.efectos import ErrorDeEfecto
        g, di, x = self._escena(2978)
        with self.assertRaises(ErrorDeEfecto):
            E.jugar(g, P0, origen="mano", no_anulable=1)


# ======================================================================
# Avisos de auditoria (CP-093, CP-094)
# ======================================================================
class AvisosP7P5(PlantillaCartas):
    def test_cp093_avisa_una_vez_al_silenciar_una_carta_del_cementerio(self):
        g = nueva(2995)
        llenar(g, 8)
        en_juego(g, P0, 300)
        v = colocar(g, P1, 300, Zone.CEMENTERIO)
        poner_oro_en_reserva(g, fixture(g, P0, Zone.MANO, CardType.ORO))
        self.assertEqual(cp(g, "CP-093"), [])
        elegir_objetivo(g, v.uid)
        self.assertEqual(len(cp(g, "CP-093")), 1)

    def test_cp093_no_avisa_al_silenciar_una_carta_en_juego(self):
        g = nueva(2996)
        llenar(g, 8)
        en_juego(g, P0, 300)
        victima = fixture(g, P1, Zone.LINEA_DEFENSA, CardType.ALIADO,
                          coste_min=1)
        poner_oro_en_reserva(g, fixture(g, P0, Zone.MANO, CardType.ORO))
        elegir_objetivo(g, victima.uid)
        self.assertEqual(cp(g, "CP-093"), [])

    def test_cp094_avisa_una_vez_al_cortar_el_desterrar_y_no_en_consultas(self):
        g = nueva(2997)
        llenar(g, 10)
        al_tope(g, P0, 89)
        con_filler_encima(g, P0)
        g.acciones_legales()
        self.assertEqual(cp(g, "CP-094"), [])
        E.desterrar(g, P1, n=3, a="rival", zonas=("castillo",))
        self.assertEqual(len(cp(g, "CP-094")), 1)

    def test_cp094_no_avisa_si_no_corta(self):
        g = nueva(2998)
        llenar(g, 10)
        al_tope(g, P0, 89)
        E.desterrar(g, P0, n=3, a="propio", zonas=("castillo",))
        self.assertEqual(cp(g, "CP-094"), [])


if __name__ == "__main__":
    unittest.main()

