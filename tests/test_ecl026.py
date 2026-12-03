"""F3 cierre (ECL-026): P1 tipo requerido, P2 «no puede salir del juego»,
P6 Armas al Cementerio por conversión y P7 #228 con lectura amplia.

Criterio: ``Documentacion/jugabilidad/F3_adopciones.md`` («Adopciones de
ECL-026») y el dictamen ``ECL-026_cierre_f3.md``. P3 (Miguel) va en otro
encargo.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, DB, TP, Zone, colocar, definicion_libre, eventos,
)
from test_jugar_verbo import (  # noqa: E402
    aliado, foto, montar, quitar_oro_de_prueba,
)
from myl.engine import efectos as E  # noqa: E402
from tests.test_cartas_F3_prevenir import (  # noqa: E402
    activar, cerrar, en_mesa, oro_real,
)
from tests.test_prevenir_8c2 import (  # noqa: E402
    cancelador, convertir_perm, elegir_si_hay,
)

P0, P1 = 0, 1


def resolver_todo(g, limite=30):
    """Resuelve elecciones pendientes (orden, respuestas, opciones, cartas)."""
    for _ in range(limite):
        if not g.elecciones:
            return
        e = g.elecciones[0]
        t = e.tipo.value
        if t == "orden":
            g.aplicar(Action.elegir_orden(next(
                u for u in e.candidatos if u not in e.eleccion_uids)))
        elif t == "opcion":
            g.aplicar(Action.elegir_opcion(e.opciones[0]))
        elif t == "respuesta":
            g.aplicar(Action.no_responder())
        else:
            g.aplicar(Action.elegir_cartas(
                tuple(e.candidatos[:e.minimo])))
    raise AssertionError("eleccion sin terminar")


def cp(g, criterio):
    return [e for e in eventos(g, "criterio_provisional_aplicado")
            if e.datos.get("criterio") == criterio]


# ======================================================================
# P7 · #228 Serafín con lectura amplia (revisa ECL-025 / CP-084)
# ======================================================================
class P7Serafin228(unittest.TestCase):
    def _escena(self, seed, tipo=CardType.TOTEM, zona=Zone.LINEA_APOYO,
                coste_destierra=False, serafin=True):
        """P0 usa una habilidad fixture; P1 juega un cancelador; devuelve
        la partida en el Paso D del cancelador."""
        g = montar(seed)
        quitar_oro_de_prueba(g)
        d = definicion_libre(g, tipo)
        t = colocar(g, P0, d.numero, zona)
        decl = {"clave": "fix:ecl026_p7", "una_vez_por_turno": True,
                "momentos": ["vigilia_propia"],
                "programa": [{"v": "robar", "params": {"n": 1}}]}
        if not zona.en_juego:
            decl["zona"] = zona.name.lower()
        if coste_destierra:
            decl["coste"] = {"tipo": "accion", "accion": "desterrar",
                             "fuente": True}
        g.habilidades[t.def_id] = {"activadas": [decl]}
        g.registrar_habilidades_de(t)
        ser = en_mesa(g, P0, 228, Zone.LINEA_DEFENSA) if serafin else None
        canc = cancelador(g, P1)
        oro_real(g, P0, 0)
        acc = activar(g, P0, t)
        self.assertTrue(acc)
        g.aplicar(acc[0])
        return g, t, ser, canc

    def _cancelar(self, g, t, canc):
        g.aplicar(Action.jugar(canc.uid))
        elegir_si_hay(g, t)

    def test_habilidad_usada_desde_el_cementerio_se_cubre_y_se_previene(self):
        g, t, ser, canc = self._escena(91, zona=Zone.CEMENTERIO)
        self._cancelar(g, t, canc)
        antes = foto(g)
        acc = activar(g, P0, ser)
        self.assertEqual(foto(g), antes)                       # consulta pura
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        elegir_si_hay(g, t)
        cerrar(g)
        self.assertEqual(eventos(g, "habilidad_cancelada"), [])
        self.assertEqual(eventos(g, "cancelacion_fallida")[-1]
                         .datos["motivo"], "prevenida")
        self.assertEqual(len(cp(g, "CP-084")), 1)

    def test_fuente_que_salio_del_juego_como_coste_se_cubre(self):
        g, t, ser, canc = self._escena(92, coste_destierra=True)
        self.assertIs(t.zona, Zone.DESTIERRO)                  # coste pagado
        self._cancelar(g, t, canc)
        acc = activar(g, P0, ser)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        elegir_si_hay(g, t)
        cerrar(g)
        self.assertEqual(eventos(g, "cancelacion_fallida")[-1]
                         .datos["motivo"], "prevenida")

    def test_fuente_aliado_en_juego_sigue_cubierta(self):
        g, t, ser, canc = self._escena(93, tipo=CardType.ALIADO,
                                       zona=Zone.LINEA_DEFENSA)
        self._cancelar(g, t, canc)
        self.assertEqual(len(activar(g, P0, ser)), 1)

    def test_habilidad_de_un_arma_no_se_cubre_en_ninguna_zona(self):
        for seed, zona in ((94, Zone.LINEA_APOYO), (95, Zone.CEMENTERIO)):
            with self.subTest(zona=zona):
                g, t, ser, canc = self._escena(seed, tipo=CardType.ARMA,
                                               zona=zona)
                self._cancelar(g, t, canc)
                self.assertEqual(activar(g, P0, ser), [])

    def test_el_tipo_se_fija_en_el_paso_a_totem_luego_oro(self):
        g, t, ser, canc = self._escena(96)
        convertir_perm(g, P0, t, a="oro", sin_habilidad=False)
        self.assertIs(g.state.tipo_efectivo(t), CardType.ORO)
        self._cancelar(g, t, canc)
        self.assertEqual(len(activar(g, P0, ser)), 1)

    def test_el_tipo_se_fija_en_el_paso_a_oro_luego_aliado_no_se_cubre(self):
        g = montar(97)
        quitar_oro_de_prueba(g)
        d = definicion_libre(g, CardType.ORO)
        t = colocar(g, P0, d.numero, Zone.LINEA_APOYO)
        g.habilidades[t.def_id] = {"activadas": [{
            "clave": "fix:ecl026_p7_oro", "una_vez_por_turno": True,
            "momentos": ["vigilia_propia"],
            "programa": [{"v": "robar", "params": {"n": 1}}]}]}
        g.registrar_habilidades_de(t)
        ser = en_mesa(g, P0, 228, Zone.LINEA_DEFENSA)
        canc = cancelador(g, P1)
        acc = activar(g, P0, t)
        if not acc:                                  # un Oro no suele estar en
            self.skipTest("fixture de Oro sin activada ofrecida")  # línea
        g.aplicar(acc[0])
        convertir_perm(g, P0, t, a="aliado", sin_habilidad=False, fuerza=1)
        self._cancelar(g, t, canc)
        self.assertEqual(activar(g, P0, ser), [])

    def test_serafin_bajo_no_puede_salir_no_se_ofrece(self):
        g, t, ser, canc = self._escena(98, zona=Zone.CEMENTERIO)
        ser.no_puede_salir_hasta_turno = g.state.turno + 2     # marcador #085
        self._cancelar(g, t, canc)
        self.assertEqual(activar(g, P0, ser), [])

    def test_segundo_serafin_previene_la_cancelacion_del_primero(self):
        g, t, s1, canc1 = self._escena(99)
        s2 = en_mesa(g, P0, 228, Zone.LINEA_APOYO)
        canc2 = cancelador(g, P1)
        self._cancelar(g, t, canc1)
        acc = activar(g, P0, s1)
        self.assertTrue(acc)
        g.aplicar(acc[0])                  # s1 se Destierra (coste)
        elegir_si_hay(g, t)
        self.assertIs(s1.zona, Zone.DESTIERRO)
        # P1 cancela la prevención de s1 (cuya fuente ya salió del juego).
        g.aplicar(Action.jugar(canc2.uid))
        elegir_si_hay(g, s1)
        self.assertEqual(len(activar(g, P0, s2)), 1)


# ======================================================================
# P2 · «No puede salir del juego» concedido (#151)
# ======================================================================
NSJ = {"restricciones": [{
    "clave": "restr:no_puede_salir", "texto": "No puede salir del juego",
    "objetivo": "propia", "prohibe": "salir_del_juego"}]}


def azi_nsj(g, dueno=P0, extra=None):
    """#151 convertido en Oro con «No puede salir del juego» en Oro Pagado."""
    azi = colocar(g, dueno, 151, Zone.LINEA_DEFENSA)
    h = dict(NSJ)
    h.update(extra or {})
    E.convertir(g, dueno, carta=azi.uid, a="oro", duracion="proximo_turno",
                habilidad=h, zona="oro_pagado", fuente=azi)
    return azi


def azi_control(g, dueno=P0):
    """Igual que ``azi_nsj`` pero con otra habilidad concedida (control)."""
    azi = colocar(g, dueno, 151, Zone.LINEA_DEFENSA)
    E.convertir(g, dueno, carta=azi.uid, a="oro", duracion="proximo_turno",
                habilidad={"keywords": ["Furia"]}, zona="oro_pagado",
                fuente=azi)
    return azi


RUTAS = {
    "desterrar": lambda g, a: E.desterrar(g, P1, n=1, a="rival"),
    "destruir": lambda g, a: E.destruir(g, P1, n=1, a="rival"),
    "barajar": lambda g, a: E.barajar(g, P1, n=1, objetivo="en_juego"),
    "subir": lambda g, a: E.subir(g, P1, uids=[a.uid]),
    "poner_en_castillo": lambda g, a: E.poner_en_castillo(
        g, P1, carta=a.uid, posicion="tope"),
    "barajar_todas": lambda g, a: E.barajar_todas(g, P1),
    "destruir_en": lambda g, a: E.destruir_en(
        g, P1, a="rival", zona="Oro Pagado"),
}


class P2NoPuedeSalir(unittest.TestCase):
    def _g(self, seed):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        return g

    def test_predicado_unico_la_concedida_impide_salir(self):
        g = self._g(110)
        azi = azi_nsj(g)
        self.assertIs(azi.zona, Zone.ORO_PAGADO)
        self.assertFalse(g.state.puede_salir_del_juego(azi))
        g2 = self._g(111)
        ctrl = azi_control(g2)
        self.assertTrue(g2.state.puede_salir_del_juego(ctrl))

    def test_ninguna_ruta_la_saca_del_juego(self):
        for nombre, ruta in RUTAS.items():
            with self.subTest(ruta=nombre):
                g = self._g(112)
                azi = azi_nsj(g)
                ruta(g, azi)
                self.assertIs(azi.zona, Zone.ORO_PAGADO)

    def test_el_control_sin_la_restriccion_si_sale(self):
        for nombre, ruta in RUTAS.items():
            with self.subTest(ruta=nombre):
                g = self._g(113)
                azi = azi_control(g)
                ruta(g, azi)
                self.assertIsNot(azi.zona, Zone.ORO_PAGADO)

    def test_un_efecto_global_la_omite_y_resuelve_el_resto(self):
        g = self._g(114)
        azi = azi_nsj(g)
        otra = azi_control(g)
        E.barajar_todas(g, P1)
        self.assertIs(azi.zona, Zone.ORO_PAGADO)
        self.assertIs(otra.zona, Zone.CASTILLO)

    def test_no_es_candidata_de_un_coste_y_el_rechazo_no_muta(self):
        from myl.engine.costes import (
            Coste, CosteNoPagable, pagar_accion, puede_pagar_accion,
        )
        for accion in ("subir", "destruir", "poner_en_castillo"):
            with self.subTest(accion=accion):
                g = self._g(115)
                azi = azi_nsj(g)
                oro_real(g, P0, 1)
                antes = foto(g)
                coste = Coste(oro=0, accion=accion, n=1,
                              seleccion=(azi.uid,))
                self.assertFalse(puede_pagar_accion(g, P0, coste)[0])
                self.assertEqual(foto(g), antes)             # consulta pura
                with self.assertRaises(CosteNoPagable):
                    pagar_accion(g, P0, coste)
                self.assertEqual(foto(g), antes)             # sin mutar nada
                self.assertIs(azi.zona, Zone.ORO_PAGADO)

    def test_barajar_o_en_juego_no_la_ofrece_ni_la_acepta(self):
        from myl.engine.costes import (
            Coste, CosteNoPagable, pagar_accion, puede_pagar_accion,
        )
        g = self._g(116)
        azi = azi_nsj(g)
        antes = foto(g)
        sin_sel = Coste(oro=0, accion="barajar", n=1, o_en_juego=True)
        self.assertFalse(puede_pagar_accion(g, P0, sin_sel)[0])
        con_sel = Coste(oro=0, accion="barajar", n=1, o_en_juego=True,
                        seleccion=(azi.uid,))
        self.assertFalse(puede_pagar_accion(g, P0, con_sel)[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, P0, con_sel)
        # El rechazo deja un evento de auditoría ``coste_insuficiente_verificado``
        # (comportamiento previo, fijado en test_costes); zonas y RNG intactos.
        self.assertEqual((foto(g)[0], foto(g)[2]), (antes[0], antes[2]))
        self.assertIs(azi.zona, Zone.ORO_PAGADO)

    def test_una_habilidad_cuyo_coste_la_saca_de_si_misma_no_se_ofrece(self):
        for accion in ("desterrar", "destruir", "barajar"):
            with self.subTest(accion=accion):
                g = self._g(117)
                azi = azi_nsj(g, extra={"activadas": [{
                    "clave": "act:autocoste", "texto": "x",
                    "una_vez_por_turno": True, "momentos": ["vigilia_propia"],
                    "coste": {"tipo": "accion", "accion": accion,
                              "fuente": True},
                    "programa": [{"v": "robar", "params": {"n": 1}}]}]})
                self.assertEqual(activar(g, P0, azi), [])

    def test_una_activada_sin_coste_de_salida_si_se_ofrece(self):
        g = self._g(118)
        azi = azi_nsj(g, extra={"activadas": [{
            "clave": "act:sin_coste", "texto": "x", "una_vez_por_turno": True,
            "momentos": ["vigilia_propia"],
            "programa": [{"v": "robar", "params": {"n": 1}}]}]})
        self.assertEqual(len(activar(g, P0, azi)), 1)

    def test_desaparece_si_la_carta_pierde_la_habilidad(self):
        g = self._g(119)
        azi = azi_nsj(g)
        self.assertFalse(g.state.puede_salir_del_juego(azi))
        E.perder_habilidad(g, P1, carta=azi.uid, duracion="fin_de_turno")
        self.assertTrue(g.state.puede_salir_del_juego(azi))
        E.desterrar(g, P1, n=1, a="rival")
        self.assertIs(azi.zona, Zone.DESTIERRO)

    def test_el_marcador_no_desaparece_con_el_silencio(self):
        g = self._g(120)
        azi = azi_nsj(g)
        E.perder_habilidad(g, P1, carta=azi.uid, duracion="fin_de_turno",
                           y_no_sale_del_juego=True)
        self.assertFalse(g.state.puede_salir_del_juego(azi))
        E.desterrar(g, P1, n=1, a="rival")
        self.assertIs(azi.zona, Zone.ORO_PAGADO)

    def test_expira_la_conversion_y_vuelve_a_poder_salir(self):
        g = self._g(121)
        azi = azi_nsj(g)
        self.assertFalse(g.state.puede_salir_del_juego(azi))
        azi.efectos_temporales.clear()           # expiración (CP-074)
        self.assertTrue(g.state.puede_salir_del_juego(azi))

    def test_no_impide_moverse_dentro_del_juego_ni_ser_convertida(self):
        g = self._g(122)
        azi = azi_nsj(g)
        g.state.mover(azi, Zone.RESERVA_ORO)
        self.assertIs(azi.zona, Zone.RESERVA_ORO)
        E.convertir(g, P1, carta=azi.uid, a="mismo_tipo", sin_habilidad=True)
        self.assertTrue(g.state.puede_salir_del_juego(azi))

    def test_fuera_del_juego_no_hay_restriccion(self):
        g = self._g(123)
        azi = azi_nsj(g)
        g.state.mover(azi, Zone.CEMENTERIO)
        self.assertTrue(g.state.puede_salir_del_juego(azi))

    def test_aliado_con_la_restriccion_impresa_no_es_destruido_en_combate(self):
        from myl.engine.game import _declaraciones_restricciones

        g = self._g(124)
        bloq = aliado(g, P1, 1, Zone.LINEA_DEFENSA)
        atq = aliado(g, P0, 2, Zone.LINEA_ATAQUE)
        g.restricciones_declaradas[bloq.def_id] = _declaraciones_restricciones(
            NSJ)
        self.assertFalse(g.state.puede_salir_del_juego(bloq))
        atq.fuerza_mod = 10                       # el atacante gana el choque
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.atacantes = [atq.uid]
        g.bloqueos = {bloq.uid: atq.uid}
        castillo = len(g.state.jugadores[P1].castillo)
        g._asignar_dano()
        self.assertIs(bloq.zona, Zone.LINEA_DEFENSA)
        self.assertLess(len(g.state.jugadores[P1].castillo), castillo)


# ======================================================================
# P1 · Tipo requerido tras convertir (#151, #152)
# ======================================================================
def activada_robar(clave="fix:ecl026_p1", requiere="aliado", **extra):
    d = {"clave": clave, "texto": "Roba una carta.", "una_vez_por_turno": True,
         "momentos": ["vigilia_propia"],
         "programa": [{"v": "robar", "params": {"n": 1}}]}
    if requiere:
        d["requiere_tipo"] = requiere
    d.update(extra)
    return d


def aliado_con(g, jugador, entrada, zona=Zone.LINEA_DEFENSA, n=2):
    a = aliado(g, jugador, n, zona)
    g.habilidades[a.def_id] = entrada
    g.registrar_habilidades_de(a)
    return a


class P1TipoRequerido(unittest.TestCase):
    def _g(self, seed):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        return g

    def test_activada_con_requiere_tipo_no_se_ofrece_si_cambia_de_tipo(self):
        g = self._g(130)
        a = aliado_con(g, P0, {"activadas": [activada_robar()]})
        self.assertEqual(len(activar(g, P0, a)), 1)
        convertir_perm(g, P0, a, a="totem", sin_habilidad=False)
        self.assertIs(g.state.tipo_efectivo(a), CardType.TOTEM)
        antes = foto(g)
        self.assertEqual(activar(g, P0, a), [])          # consulta pura
        self.assertEqual(foto(g), antes)

    def test_la_activada_sin_requiere_tipo_se_conserva_convertida(self):
        g = self._g(131)
        a = aliado_con(g, P0, {"activadas": [
            activada_robar("fix:libre", requiere=None)]})
        convertir_perm(g, P0, a, a="totem", sin_habilidad=False)
        self.assertEqual(len(activar(g, P0, a)), 1)

    def test_al_recuperar_el_tipo_la_activada_vuelve(self):
        g = self._g(132)
        a = aliado_con(g, P0, {"activadas": [activada_robar()]})
        convertir_perm(g, P0, a, a="totem", sin_habilidad=False)
        self.assertEqual(activar(g, P0, a), [])
        a.efectos_temporales.clear()                     # expira (CP-074)
        self.assertEqual(len(activar(g, P0, a)), 1)

    def test_paso_a_rechaza_sin_mutar_estado_log_ni_rng(self):
        g = self._g(133)
        a = aliado_con(g, P0, {"activadas": [activada_robar()]})
        acc = activar(g, P0, a)[0]
        convertir_perm(g, P0, a, a="totem", sin_habilidad=False)
        antes = foto(g)
        with self.assertRaises(Exception):
            g.aplicar(acc)
        self.assertEqual(foto(g), antes)

    def test_paso_e_no_resuelve_si_la_fuente_cambio_de_tipo_en_el_paso_d(self):
        from tests.test_prevenir_8c2 import talisman_libre

        g = self._g(134)
        a = aliado_con(g, P0, {"activadas": [activada_robar()]})
        g.categorias_respuesta_aplicables = frozenset({"en_respuesta"})
        resp = talisman_libre(g, P1, 1)
        g.habilidades[resp.def_id] = {"resolucion_talisman": {
            "respuesta": {"categoria": "en_respuesta"},
            "objetivos_declaracion": [],
            "programa": [{"v": "convertir", "params": {
                "carta": a.uid, "a": "totem", "sin_habilidad": False}}]}}
        g.aplicar(activar(g, P0, a)[0])
        self.assertTrue(g.elecciones)                     # Paso D abierto
        g.aplicar(Action.jugar(resp.uid))
        cerrar(g)
        self.assertIs(g.state.tipo_efectivo(a), CardType.TOTEM)
        self.assertEqual(eventos(g, "habilidad_no_resuelta")[-1]
                         .datos["motivo"], "tipo_requerido")
        self.assertEqual(
            [e for e in eventos(g, "robar") if e.jugador == P0
             and e.datos.get("tp") != "ROBAR_Y_LIMITE"], [])

    def test_continua_que_nombra_el_tipo_deja_de_dar_su_bono(self):
        from myl.engine.game import _declaraciones_continuas

        g = self._g(135)
        a = aliado(g, P0, 2, Zone.LINEA_DEFENSA)
        g.continuas_declaradas[a.def_id] = _declaraciones_continuas({
            "continuas": [{
                "clave": "cont:fix_este_aliado_mas2",
                "texto": "Este Aliado gana 2 de Fuerza.",
                "ambito": "fuente", "requiere_tipo": "aliado",
                "efectos": [{"tipo": "fuerza", "valor": 2}]}]})
        base = g.fuerza_efectiva(a)
        self.assertEqual(base, g.state.db.get(a.def_id).fuerza + 2)
        convertir_perm(g, P0, a, a="totem", sin_habilidad=False)
        otro = aliado(g, P0, 3, Zone.LINEA_DEFENSA)
        self.assertEqual(g.fuerza_efectiva(otro),
                         g.state.db.get(otro.def_id).fuerza)
        # Convertido en Tótem el bono no se aplica a la fuente ni a nadie.
        from myl.engine import continuas as C
        self.assertEqual(C.auras_de(g, P0), [])
        a.efectos_temporales.clear()
        self.assertEqual(g.fuerza_efectiva(a), base)       # y vuelve

    def test_continua_que_no_nombra_el_tipo_se_conserva_152_como_oro(self):
        from myl.engine.game import _declaraciones_continuas

        g = self._g(136)
        azi = colocar(g, P0, 152, Zone.LINEA_DEFENSA)
        g.continuas_declaradas[azi.def_id] = _declaraciones_continuas({
            "continuas": [{
                "clave": "cont:fix_152_demas_aliados_mas1",
                "texto": "Tus demás Aliados ganan 1 de Fuerza.",
                "ambito": "aliados_propios", "excluye_fuente": True,
                "efectos": [{"tipo": "fuerza", "valor": 1}]}]})
        otro = aliado(g, P0, 3, Zone.LINEA_DEFENSA)
        E.convertir(g, P0, carta=azi.uid, a="oro", duracion="proximo_turno",
                    zona="oro_pagado", sin_habilidad=False,
                    habilidad={"keywords": ["Furia"]}, fuente=azi)
        self.assertIs(g.state.tipo_efectivo(azi), CardType.ORO)
        self.assertEqual(g.fuerza_efectiva(otro),
                         g.state.db.get(otro.def_id).fuerza + 1)

    def test_portador_de_un_arma_convertida_deja_de_dar_fuerza(self):
        from myl.engine.game import _declaraciones_continuas

        g = self._g(137)
        port = aliado(g, P0, 2, Zone.LINEA_DEFENSA)
        from plantilla_cartas import candidatas_fixture, neutralizar

        arma = candidatas_fixture(CardType.ARMA, g=g)[0]
        neutralizar(g, arma)
        w = colocar(g, P0, arma.numero, Zone.LINEA_APOYO)
        port.armas.append(w.uid)
        g.continuas_declaradas[w.def_id] = _declaraciones_continuas({
            "continuas": [{
                "clave": "cont:fix_portador_mas1",
                "texto": "El portador gana 1 de Fuerza.",
                "ambito": "portador", "requiere_tipo": "arma",
                "efectos": [{"tipo": "fuerza", "valor": 1}]}]})
        base = g.state.db.get(port.def_id).fuerza
        self.assertEqual(g.fuerza_efectiva(port), base + 1)
        convertir_perm(g, P0, w, a="totem", sin_habilidad=False)
        self.assertEqual(g.fuerza_efectiva(port), base)

    def test_disparada_con_requiere_tipo_no_se_declara_y_no_bloquea_al_bloque(
            self):
        from tests.test_cartas_F3_agrupar_exhumar import a_fase_final, montar_turno

        g = montar_turno(7301)
        quitar_oro_de_prueba(g)
        propia = {"evento": "fase_final", "turno": "propio",
                  "clave": "fase_final:fix_tipo", "op": "secuencia",
                  "requiere_tipo": "aliado",
                  "pasos": [{"v": "robar", "params": {"n": 1}}]}
        libre = dict(propia, clave="fase_final:fix_libre")
        libre.pop("requiere_tipo")
        a = aliado_con(g, P0, {"programa": [propia]}, n=2)
        b = aliado_con(g, P0, {"programa": [libre]}, n=3)
        convertir_perm(g, P0, a, a="totem", sin_habilidad=False)
        a_fase_final(g)
        resolver_todo(g)
        usadas = [e.datos["clave"] for e in eventos(g, "disparada_no_utilizada")
                  if e.datos.get("motivo") == "tipo_requerido"]
        self.assertEqual(usadas, ["fase_final:fix_tipo"])
        robos = [e for e in eventos(g, "robar") if e.jugador == P0
                 and e.datos.get("tp") != "ROBAR_Y_LIMITE"]
        self.assertEqual(len(robos), 1)                   # solo la libre

    def test_requiere_tipo_desconocido_es_error_de_datos(self):
        from myl.engine.game import _declaraciones_continuas

        with self.assertRaises(ValueError):
            _declaraciones_continuas({"continuas": [{
                "clave": "c", "requiere_tipo": "dragon", "efectos": []}]})

    def test_catalogo_requiere_tipo_valido_y_texto_marcado(self):
        """Validador de catálogo (ECL-026 P1): todo ``requiere_tipo`` impreso
        es válido y cada continua de ``portador`` de un Arma conectada lo
        lleva."""
        from plantilla_cartas import CATALOGO, def_de
        from myl.engine import continuas as C

        def recorrer(o, ruta=""):
            if isinstance(o, dict):
                if "requiere_tipo" in o:
                    C.validar_requiere_tipo(o["requiere_tipo"], ruta)
                for k, v in o.items():
                    recorrer(v, ruta + "/" + str(k))
            elif isinstance(o, list):
                for i, v in enumerate(o):
                    recorrer(v, f"{ruta}[{i}]")

        recorrer(CATALOGO["cartas"])
        for num, e in CATALOGO["cartas"].items():
            for c in e.get("continuas") or ():
                if c.get("ambito") == "portador":
                    self.assertEqual(
                        c.get("requiere_tipo"), "arma",
                        f"#{num} {c['clave']}: continua del portador sin "
                        "requiere_tipo: arma")


# ======================================================================
# P6 · Armas al Cementerio por conversión (CP-071 revisado)
# ======================================================================
class P6ArmasPorConversion(unittest.TestCase):
    def _g(self, seed):
        g = montar(seed)
        quitar_oro_de_prueba(g)
        return g

    def _portador_con_garras(self, g, dueno_portador=P0, dueno_arma=P0):
        port = aliado(g, dueno_portador, 2, Zone.LINEA_DEFENSA)
        arma = colocar(g, dueno_arma, 172, Zone.LINEA_APOYO,
                       controlador=dueno_portador)
        g.registrar_habilidades_de(arma)
        port.armas.append(arma.uid)
        return port, arma

    def _castillo(self, g, j):
        return len(g.state.jugadores[j].castillo)

    def test_c172_el_arma_sale_del_juego_y_dispara_su_salida(self):
        g = self._g(140)
        port, arma = self._portador_con_garras(g)
        c1 = self._castillo(g, P1)
        convertir_perm(g, P0, port, a="totem", sin_habilidad=False)
        resolver_todo(g)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertIn(arma, g.state.jugadores[P0].cementerio)
        self.assertEqual(port.armas, [])
        self.assertEqual(c1 - self._castillo(g, P1), 2)       # P1 Bota dos
        self.assertEqual(len(eventos(g, "salida_efecto")), 1)

    def test_no_cuenta_como_destruida(self):
        g = self._g(141)
        port, arma = self._portador_con_garras(g)
        convertir_perm(g, P0, port, a="totem", sin_habilidad=False)
        resolver_todo(g)
        razones = [e.datos.get("razon") for e in eventos(g, "mover")
                   if e.datos.get("carta") == arma.uid]
        self.assertEqual(razones, ["portador_deja_de_ser_aliado"])
        self.assertFalse([e for e in g.state.log.events
                          if "destru" in e.tipo])
        despacho = [e for e in eventos(g, "salida_dispara")
                    if e.datos.get("carta") == arma.uid]
        self.assertEqual(len(despacho), 1)

    def test_arma_ajena_cae_en_el_cementerio_de_su_dueno(self):
        g = self._g(142)
        port, arma = self._portador_con_garras(g, P0, P1)
        convertir_perm(g, P0, port, a="totem", sin_habilidad=False)
        resolver_todo(g)
        self.assertIn(arma, g.state.jugadores[P1].cementerio)
        # Dispara con el controlador que tenia al salir (P0): P1 Bota dos.
        self.assertEqual(eventos(g, "salida_efecto")[-1].jugador, P0)

    def test_salida_con_caracteristicas_de_origen_sin_habilidad_no_dispara(self):
        g = self._g(143)
        port, arma = self._portador_con_garras(g)
        E.perder_habilidad(g, P1, carta=arma.uid, duracion="fin_de_turno")
        c1 = self._castillo(g, P1)
        convertir_perm(g, P0, port, a="totem", sin_habilidad=False)
        resolver_todo(g)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertEqual(self._castillo(g, P1), c1)

    def test_al_reconvertir_al_portador_el_arma_no_vuelve(self):
        g = self._g(144)
        port, arma = self._portador_con_garras(g)
        convertir_perm(g, P0, port, a="totem", sin_habilidad=False)
        resolver_todo(g)
        convertir_perm(g, P0, port, a="aliado", sin_habilidad=False)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertEqual(port.armas, [])

    def test_conversion_a_mismo_tipo_no_envia_el_arma(self):
        g = self._g(145)
        port, arma = self._portador_con_garras(g)
        convertir_perm(g, P0, port, a="aliado", sin_habilidad=False,
                       fuerza=3)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)
        self.assertEqual(port.armas, [arma.uid])

    def test_expirar_la_conversion_envia_el_arma_y_dispara_su_salida(self):
        g = self._g(146)
        d = definicion_libre(g, CardType.TOTEM)
        tot = colocar(g, P0, d.numero, Zone.LINEA_APOYO)
        E.convertir(g, P0, carta=tot.uid, a="aliado", fuerza=1,
                    duracion="fin_de_turno")
        arma = colocar(g, P0, 172, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(arma)
        tot.armas.append(arma.uid)
        c1 = self._castillo(g, P1)
        g._concluir_efectos_de_turno()                # fin del turno
        resolver_todo(g)
        self.assertIs(g.state.tipo_efectivo(tot), CardType.TOTEM)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertEqual(c1 - self._castillo(g, P1), 2)

    def test_la_consulta_no_deja_salidas_pendientes(self):
        g = self._g(147)
        port, arma = self._portador_con_garras(g)
        antes = foto(g)
        g.acciones_legales(P0)
        self.assertEqual(foto(g), antes)
        self.assertEqual(g.state.salidas_armas_pendientes, [])


# ======================================================================
# #151 Azi Demoniaco, conectada con ECL-026 (P1 + P2 + convertir carta=fuente)
# ======================================================================
class Azi151(unittest.TestCase):
    def _g(self, seed):
        from tests.test_cartas_F3_agrupar_exhumar import montar_turno

        g = montar_turno(seed)
        quitar_oro_de_prueba(g)
        azi = colocar(g, P0, 151, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(azi)
        return g, azi

    def _convertir(self, g, azi):
        acc = activar(g, P0, azi)
        self.assertEqual(len(acc), 1)
        g.aplicar(acc[0])
        cerrar(g)

    def test_c151_unica(self):
        from myl.engine.keywords import KW_UNICA

        self.assertTrue(DB.get(colocar(montar(1), P0, 151,
                                       Zone.MANO).def_id).texto_flags & KW_UNICA)

    def test_c151_activada_convierte_en_oro_pagado_hasta_tu_proximo_turno(self):
        g, azi = self._g(9151)
        self._convertir(g, azi)
        self.assertIs(g.state.tipo_efectivo(azi), CardType.ORO)
        self.assertIs(azi.zona, Zone.ORO_PAGADO)
        # Mismo turno: ni "una vez en tu turno" ni el tipo permiten reusarla.
        antes = foto(g)
        self.assertEqual(activar(g, P0, azi), [])
        self.assertEqual(foto(g), antes)
        # Expira al comienzo de tu próximo turno (CP-074): vuelve a ser Aliado.
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertIs(g.state.tipo_efectivo(azi), CardType.ALIADO)
        self.assertIs(azi.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(len(activar(g, P0, azi)), 1)       # y la tiene otra vez

    def test_c151_no_puede_salir_del_juego(self):
        g, azi = self._g(9152)
        self._convertir(g, azi)
        self.assertFalse(g.state.puede_salir_del_juego(azi))
        for nombre, ruta in RUTAS.items():
            with self.subTest(ruta=nombre):
                ruta(g, azi)
                self.assertIs(azi.zona, Zone.ORO_PAGADO)
        # al expirar la conversión, vuelve a poder salir
        g.state.expirar_efectos_comienzo_turno(P0)
        self.assertTrue(g.state.puede_salir_del_juego(azi))
        E.desterrar(g, P1, n=1, a="rival")
        self.assertIs(azi.zona, Zone.DESTIERRO)

    def test_c151_fase_final_baraja_o_destierra_una_carta_de_un_cementerio(self):
        from tests.test_cartas_F3_agrupar_exhumar import a_fase_final

        for modo, destino in (("barajar", Zone.CASTILLO),
                              ("desterrar", Zone.DESTIERRO)):
            with self.subTest(modo=modo):
                g, azi = self._g(9153)
                x = aliado(g, P1, 2, Zone.CEMENTERIO)
                self._convertir(g, azi)
                a_fase_final(g)
                for _ in range(10):
                    if not g.elecciones:
                        break
                    e = g.elecciones[0]
                    if e.tipo.value == "opcion":
                        g.aplicar(Action.elegir_opcion(modo))
                    elif e.tipo.value == "cartas":
                        g.aplicar(Action.elegir_cartas((x.uid,)))
                    else:
                        g.aplicar(Action.no_responder())
                self.assertIs(x.zona, destino)
                self.assertEqual(len(eventos(g, "fase_final_efecto")), 1)

    def test_c151_la_activada_no_se_ofrece_si_ya_es_un_oro(self):
        """ECL-026 P1, caso 1: convertida en Oro (sin pasar por la activada)
        tampoco puede usar «convierte este Aliado»."""
        g, azi = self._g(9154)
        convertir_perm(g, P0, azi, a="oro", sin_habilidad=False)
        self.assertEqual(activar(g, P0, azi), [])


if __name__ == "__main__":
    unittest.main()
