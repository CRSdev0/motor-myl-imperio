"""FB-PA complementaria (V1-V6): proteccion, capacidad y Armas reales.

Este fichero cierra la comprobacion complementaria pedida sobre el lote FB-PA.
No amplia el catalogo ni cambia el motor: usa cartas reales de Angeles y
Demonios y, solo cuando la edicion no tiene la carta exacta, fixtures
sinteticos construidos con los mecanismos que el motor ya expone.

Criterios comprobados (los diez del encargo):

* V1: una proteccion "no puede perder su habilidad" dirigida al portador.
  El motor NO tiene un selector de restriccion ``portador``. Se documenta la
  limitacion y se comprueba el equivalente real (#224 Abu Simbel protege a
  todos tus Aliados) y el cese de la proteccion al silenciar o retirar el Arma.
* V2: capacidad impresa de un Aliado para portar dos Armas. Se modela como
  continua propia ``ambito="solo_fuente"``; al silenciar al Aliado cae y se
  conserva la ULTIMA Arma, mientras la anterior va al Cementerio de su dueno
  sin ser destruida.
* V3: Aliado de P0 y Arma de P1. Destruccion, destierro, barajado, perdida de
  la condicion de Aliado y destruccion del Arma: cada carta acaba en la zona
  de SU dueno y solo la destruccion del Arma emite evento de destruccion.
* V4: "cuando sea portada" frente a "cuando entre en juego". El catalogo no
  tiene disparador de portacion/anexion; si tiene ETB (#171) y "cuando juegues
  un Arma" (#071), que el motor distingue como ``etb`` y ``jugada``. Un efecto
  ya resuelto no se revierte ni se repite al silenciar al portador.
* V5: la activada del Arma se EJECUTA con el portador silenciado (#187 y
  #235, esta con el coste real de destruir el Arma) y deja de ofrecerse si es
  el Arma la que pierde su habilidad (#142).
* V6: Indestructible real de #171 + #123 bloquea una operacion de Destruir;
  si el Arma se silencia deja de concederlo y la destruccion procede; al
  expirar el silencio vuelve a concederlo sin reanexar.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    CardInst, CardType, Zone, colocar, def_de, definicion_libre, entrada_de,
    eventos, jugar_desde_mano, partida, relleno,
)
from myl.engine import continuas as C, efectos as E  # noqa: E402
from myl.engine.game import EVENTOS_CONOCIDOS  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE  # noqa: E402
from test_cartas_oleada3_fuerza import activaciones, responder  # noqa: E402
from test_cartas_oleada3_trigmov import pasar_decisiones  # noqa: E402

P0, P1 = 0, 1
ALIADO = 88          # Matusalen: sin keywords impresas
PORTADOR = 158       # Cush: sin keywords impresas
ARMADURA = 141       # +1 Fuerza e Indesterrable
ALAS = 171           # Imbloqueable; si el portador es Angel, Indestructible
ANGEL = 123          # Angel Raziel: el filtro de #171 es por nombre
HACHA = 187          # activada de Vigilia + "no puede perder su habilidad"
CADENAS = 142        # activada de Vigilia que busca un Arma
LANZA_ARGENTA = 235  # activada con coste real: Destruir esta Arma para Robar 3
ABU_SIMBEL = 224     # proteccion real de todos tus Aliados
CAMAEL = 71          # "cuando juegues un Arma" (evento ``jugada``)


def _montar(numero_arma, numero_portador, seed, *, arma_owner=None,
            segundo_portador=None):
    """Aliado con un Arma anexada. ``arma_owner`` permite el caso cruzado."""
    g = partida(seed)
    portador = colocar(g, P0, numero_portador, Zone.LINEA_DEFENSA)
    otro = (colocar(g, P0, segundo_portador, Zone.LINEA_DEFENSA)
            if segundo_portador is not None else None)
    if arma_owner is None:
        arma = colocar(g, P0, numero_arma, Zone.LINEA_APOYO)
    else:
        d = def_de(numero_arma)
        arma = CardInst(
            uid=g.state.nuevo_uid(), def_id=d.id, owner=arma_owner,
            controller=P0, zona=Zone.LINEA_APOYO, texto_flags=d.texto_flags,
        )
        g.state.jugadores[P0].zona(Zone.LINEA_APOYO).append(arma)
        # Un Arma ajena puede jugarse sobre un Aliado controlado por P0; se
        # valida por la ruta real antes de anexarla en el escenario.
        g._validar_portador_arma(P0, arma, portador.uid)
    portador.armas.append(arma.uid)
    return g, portador, arma, otro


def _proteccion_de_aliados(g, arma, filtro=None):
    """Restriccion sintetica 'el portador no puede perder su habilidad'.

    El motor no ofrece ``objetivo="portador"``: se usa el selector real
    ``aliado`` con alcance del controlador, que alcanza a todos sus Aliados.
    """
    return C._Declaracion(
        clave="fb_pa_v1:protege_portador",
        texto="El portador no puede perder su habilidad.",
        objetivo="aliado", alcance="controlador",
        prohibe="perder_habilidad", filtro=dict(filtro or {}),
    )


def _capacidad_propia(g, portador, n=2):
    """Habilidad propia del Aliado: 'puede portar N Armas'.

    Se declara sobre el propio Aliado con ``ambito="solo_fuente"``, que es la
    forma que usa el motor para una continua impresa de la propia carta.
    """
    return C._Declaracion(
        clave="fb_pa_v2:capacidad_propia",
        texto=f"Puede portar {n} Armas.",
        ambito="solo_fuente",
        efectos=[{"tipo": "capacidad_armas", "n": n}],
        condiciones=[],
    )


def _razones(g, carta):
    return [e.datos.get("razon") for e in eventos(g, "mover")
            if e.datos.get("carta") == carta.uid]


class FBPAV1ProteccionDelPortador(unittest.TestCase):
    """V1: no existe selector de restriccion para el portador concreto."""

    def test_v1_no_hay_selector_portador_en_restricciones(self):
        self.assertNotIn("portador", C.SELECTORES)
        self.assertEqual(set(C.SELECTORES), {"oro", "aliado", "totem", "arma", "carta"})

    def test_v1_el_selector_aliado_protege_tambien_a_b(self):
        g, a, arma, b = _montar(ARMADURA, ALIADO, 91101,
                                segundo_portador=77)
        g.restricciones_declaradas[arma.def_id] = [
            _proteccion_de_aliados(g, arma)]

        self.assertTrue(C.protegida(g, a))
        self.assertTrue(C.protegida(g, b),
                        "el selector 'aliado' no distingue al portador")
        self.assertEqual(E.perder_habilidad(g, P1, carta=a.uid), [])
        self.assertEqual(E.perder_habilidad(g, P1, carta=b.uid), [])

    def test_v1_filtro_portando_arma_no_identifica_al_portador_concreto(self):
        g, a, arma, b = _montar(ARMADURA, ALIADO, 91102,
                                segundo_portador=PORTADOR)
        g.restricciones_declaradas[arma.def_id] = [
            _proteccion_de_aliados(g, arma, filtro={"portando_arma": True})]

        self.assertTrue(C.protegida(g, a))
        self.assertFalse(C.protegida(g, b))

        otra = colocar(g, P0, CADENAS, Zone.LINEA_APOYO)
        b.armas.append(otra.uid)
        self.assertTrue(C.protegida(g, b),
                        "portar CUALQUIER Arma no equivale a portar ESTA Arma")

    def test_v1_la_proteccion_cesa_si_el_arma_pierde_su_habilidad(self):
        g, a, arma, _b = _montar(ARMADURA, ALIADO, 91103)
        g.restricciones_declaradas[arma.def_id] = [
            _proteccion_de_aliados(g, arma)]
        self.assertTrue(C.protegida(g, a))

        E.perder_habilidad(g, P0, carta=arma.uid)

        self.assertTrue(C.silenciada(g, arma))
        self.assertFalse(C.protegida(g, a))
        self.assertEqual(E.perder_habilidad(g, P1, carta=a.uid), [a.uid])

    def test_v1_la_proteccion_cesa_si_el_arma_sale_del_juego(self):
        g, a, arma, _b = _montar(ARMADURA, ALIADO, 91104)
        g.restricciones_declaradas[arma.def_id] = [
            _proteccion_de_aliados(g, arma)]
        self.assertTrue(C.protegida(g, a))

        g.state.mover(arma, Zone.CEMENTERIO, razon="fb_pa_v1")

        self.assertFalse(C.protegida(g, a))
        self.assertEqual(E.perder_habilidad(g, P1, carta=a.uid), [a.uid])

    def test_v1_la_carta_real_224_protege_a_todos_tus_aliados(self):
        g, a, _arma, b = _montar(ARMADURA, ALIADO, 91105,
                                 segundo_portador=77)
        abu = colocar(g, P0, ABU_SIMBEL, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(abu)

        self.assertTrue(C.protegida(g, a))
        self.assertTrue(C.protegida(g, b))


class FBPAV2CapacidadPropia(unittest.TestCase):
    """V2: capacidad adicional propia, no solo concedida desde fuera."""

    def test_v2_dos_armas_y_al_silenciar_conserva_la_ultima(self):
        g, a, primera, _b = _montar(ARMADURA, ALIADO, 91201)
        g.continuas_declaradas[a.def_id] = [_capacidad_propia(g, a)]
        self.assertEqual(g.capacidad_armas(a), 2)

        segunda = colocar(g, P0, CADENAS, Zone.LINEA_APOYO)
        self.assertIs(g._validar_portador_arma(P0, segunda, a.uid), a)
        a.armas.append(segunda.uid)

        E.perder_habilidad(g, P0, carta=a.uid)
        self.assertTrue(C.silenciada(g, a))
        self.assertEqual(g.capacidad_armas(a), 1)

        g._revalidar_armas(force=True)

        self.assertEqual(a.armas, [segunda.uid])
        self.assertIs(primera.zona, Zone.CEMENTERIO)
        self.assertIn(primera, g.state.jugadores[P0].cementerio)
        self.assertIn("capacidad_armas", _razones(g, primera))
        self.assertFalse(eventos(g, "destruccion"),
                         "el exceso no se considera destruido")

    def test_v2_con_una_sola_arma_no_se_retira(self):
        g, a, arma, _b = _montar(ARMADURA, ALIADO, 91202)
        g.continuas_declaradas[a.def_id] = [_capacidad_propia(g, a)]

        E.perder_habilidad(g, P0, carta=a.uid)
        g._revalidar_armas(force=True)

        self.assertEqual(a.armas, [arma.uid])
        self.assertIs(arma.zona, Zone.LINEA_APOYO)

    def test_v2_la_capacidad_externa_no_depende_del_aliado_silenciado(self):
        g, a, _arma, _b = _montar(ARMADURA, ALIADO, 91203)
        fuente = colocar(g, P0, definicion_libre(g, CardType.TOTEM).numero,
                         Zone.LINEA_APOYO)
        g.continuas_declaradas[fuente.def_id] = [C._Declaracion(
            clave="fb_pa_v2:capacidad_externa",
            texto="Tus Aliados pueden portar dos Armas.",
            ambito="aliados_propios",
            efectos=[{"tipo": "capacidad_armas", "n": 2}],
            condiciones=[],
        )]
        self.assertEqual(g.capacidad_armas(a), 2)

        E.perder_habilidad(g, P0, carta=a.uid)

        self.assertEqual(g.capacidad_armas(a), 2)


class FBPAV3DuenosDistintos(unittest.TestCase):
    """V3: Aliado de P0, Arma de P1; cada carta va a la zona de su dueno."""

    def _montar_cruzado(self, seed, portador=ALIADO):
        return _montar(CADENAS, portador, seed, arma_owner=P1)

    def test_v3_destruir_el_portador_manda_cada_carta_a_su_dueno(self):
        g, a, arma, _b = self._montar_cruzado(91301)

        self.assertEqual(E.destruir(g, P1, carta=a.uid), [a.uid])

        self.assertIs(a.zona, Zone.CEMENTERIO)
        self.assertIn(a, g.state.jugadores[P0].cementerio)
        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertIn(arma, g.state.jugadores[P1].cementerio)

    def test_v3_desterrar_el_portador_manda_cada_carta_a_su_dueno(self):
        g, a, arma, _b = self._montar_cruzado(91302)

        self.assertEqual(E.desterrar(g, P1, carta=a.uid, a="rival"), [a.uid])

        self.assertIs(a.zona, Zone.DESTIERRO)
        self.assertIn(a, g.state.jugadores[P0].destierro)
        self.assertIs(arma.zona, Zone.DESTIERRO)
        self.assertIn(arma, g.state.jugadores[P1].destierro)

    def test_v3_barajar_el_portador_manda_cada_carta_a_su_dueno(self):
        g, a, arma, _b = self._montar_cruzado(91303)

        self.assertEqual(E.barajar(g, P1, carta=a.uid), [a.uid])

        self.assertIs(a.zona, Zone.CASTILLO)
        self.assertIn(a, g.state.jugadores[P0].castillo)
        self.assertIs(arma.zona, Zone.CASTILLO)
        self.assertIn(arma, g.state.jugadores[P1].castillo)

    def test_v3_deja_de_ser_aliado_sin_salir_del_juego(self):
        g, a, arma, _b = self._montar_cruzado(91304)

        self.assertEqual(E.convertir(g, P0, carta=a.uid, a="oro"), [a.uid])
        g._revalidar_armas(force=True)

        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertIn(arma, g.state.jugadores[P1].cementerio)
        self.assertIn("portador_deja_de_ser_aliado", _razones(g, arma))
        self.assertFalse(eventos(g, "destruccion"),
                         "perder el portador no es una destruccion")

    def test_v3_el_arma_destruida_por_separado_no_arrastra_al_aliado(self):
        g, a, arma, _b = self._montar_cruzado(91305)

        self.assertEqual(E.destruir(g, P0, carta=arma.uid, a="propio"),
                         [arma.uid])

        self.assertIs(arma.zona, Zone.CEMENTERIO)
        self.assertIn(arma, g.state.jugadores[P1].cementerio)
        self.assertIs(a.zona, Zone.LINEA_DEFENSA)
        self.assertNotIn(arma.uid, a.armas)


class FBPAV4Disparadores(unittest.TestCase):
    """V4: ETB y "cuando juegues un Arma" son eventos distintos."""

    def test_v4_no_existe_evento_de_portar_o_anexar(self):
        # F4 edicion 168 (#2119 Brown Bess): el unico evento de portacion es
        # `cambio_portador`; no hay eventos de anexar/portar genericos.
        permitidos = {"cambio_portador"}
        self.assertFalse(any(("anex" in e or "port" in e) and e not in permitidos
                             for e in EVENTOS_CONOCIDOS),
                         "el motor solo tiene el evento `cambio_portador`")

    def test_v4_los_programas_reales_usan_etb_y_jugada(self):
        eventos_171 = {p["evento"] for p in entrada_de(ALAS)["programa"]}
        eventos_71 = {p["evento"] for p in entrada_de(CAMAEL)["programa"]}
        self.assertIn("etb", eventos_171)
        self.assertIn("jugada", eventos_71)

    def test_v4_etb_y_jugada_se_disparan_una_vez_y_no_se_repiten(self):
        g = partida(91401)
        portador = colocar(g, P0, PORTADOR, Zone.LINEA_DEFENSA)
        cam = colocar(g, P0, CAMAEL, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(cam)
        arma = colocar(g, P0, ALAS, Zone.MANO)
        relleno(g, P0, Zone.CASTILLO, 10)
        relleno(g, P1, Zone.MANO, 2)
        no_oro = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        mano0 = len(g.state.jugadores[P0].mano)

        jugar_desde_mano(g, arma, objetivo=portador.uid)
        pasar_decisiones(g)

        # El Arma sale de la mano (-1) y su ETB roba dos (+2).
        mano1 = len(g.state.jugadores[P0].mano)
        self.assertEqual(mano1, mano0 + 1)
        # La disparada "cuando juegues un Arma" hace Descarta y Baraja al rival.
        self.assertEqual(len(g.state.jugadores[P1].mano), 1)
        self.assertIs(no_oro.zona, Zone.CASTILLO)

        E.perder_habilidad(g, P0, carta=portador.uid)
        E.perder_habilidad(g, P0, carta=cam.uid)
        g.state.expirar_efectos_fin_turno()

        self.assertEqual(len(g.state.jugadores[P0].mano), mano1,
                         "el efecto ya resuelto no se revierte")
        self.assertEqual(len(g.state.jugadores[P1].mano), 1,
                         "la disparada no se repite al terminar el silencio")
        self.assertIs(no_oro.zona, Zone.CASTILLO)


class FBPAV5ActivarElArma(unittest.TestCase):
    """V5: la activada del Arma se ejecuta hasta resolverse."""

    def test_v5_187_activa_con_el_portador_silenciado(self):
        g, portador, arma, _b = _montar(HACHA, PORTADOR, 91501)
        relleno(g, P0, Zone.CASTILLO, 10)
        rival = colocar(g, P1, 77, Zone.LINEA_DEFENSA)
        mano0 = len(g.state.jugadores[P0].mano)

        E.perder_habilidad(g, P0, carta=portador.uid)
        self.assertTrue(C.silenciada(g, portador))
        self.assertFalse(C.silenciada(g, arma))

        acciones = [a for a in activaciones(g, arma)
                    if a.objetivo in (0, None)]
        self.assertTrue(acciones,
                        [a.tipo.name for a in g.acciones_legales(P0)])

        g.aplicar(acciones[0])
        responder(g, elegir=[rival.uid])

        self.assertIs(rival.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 + 1)

    def test_v5_un_arma_silenciada_no_ofrece_su_activada(self):
        g, portador, arma, _b = _montar(CADENAS, PORTADOR, 91502)
        relleno(g, P0, Zone.CASTILLO, 10)

        self.assertTrue(activaciones(g, arma))

        E.perder_habilidad(g, P0, carta=arma.uid)

        self.assertTrue(C.silenciada(g, arma))
        self.assertFalse(activaciones(g, arma))
        puede, _motivo = g.puede_activar_habilidad(
            arma, "activada:cadenas_buscar_arma")
        self.assertFalse(puede)

    def test_v5_235_paga_el_coste_real_y_resuelve(self):
        g, portador, arma, _b = _montar(LANZA_ARGENTA, PORTADOR, 91503)
        relleno(g, P0, Zone.CASTILLO, 10)
        mano0 = len(g.state.jugadores[P0].mano)

        E.perder_habilidad(g, P0, carta=portador.uid)
        self.assertTrue(C.silenciada(g, portador))
        self.assertFalse(C.silenciada(g, arma))

        # Opcion 1 del programa: "Destruir esta Arma para Robar tres cartas".
        acciones = [a for a in activaciones(g, arma) if a.objetivo == 1]
        self.assertTrue(acciones)
        self.assertIs(arma.zona, Zone.LINEA_APOYO)

        g.aplicar(acciones[0])

        self.assertIs(arma.zona, Zone.CEMENTERIO,
                      "el coste real de la activada debe pagarse")
        self.assertEqual(len(g.state.jugadores[P0].mano), mano0 + 3)


class FBPAV6IndestructibleReal(unittest.TestCase):
    """V6: Indestructible concedido por Arma, con Destruir de verdad."""

    def test_v6_el_arma_concede_indestructible_y_bloquea_destruir(self):
        g, portador, arma, _b = _montar(ALAS, ANGEL, 91601)
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_INDESTRUCTIBLE)

        E.perder_habilidad(g, P0, carta=portador.uid)

        self.assertTrue(C.silenciada(g, portador))
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_INDESTRUCTIBLE)
        self.assertEqual(E.destruir(g, P1, carta=portador.uid), [])
        self.assertIs(portador.zona, Zone.LINEA_DEFENSA)
        self.assertTrue(eventos(g, "indestructible"))
        self.assertIn(arma.uid, portador.armas)

    def test_v6_si_el_arma_pierde_su_habilidad_la_destruccion_procede(self):
        g, portador, arma, _b = _montar(ALAS, ANGEL, 91602)
        E.perder_habilidad(g, P0, carta=arma.uid)

        self.assertTrue(C.silenciada(g, arma))
        self.assertFalse(C.keywords_con_auras(g, portador) & KW_INDESTRUCTIBLE)
        self.assertEqual(E.destruir(g, P1, carta=portador.uid),
                         [portador.uid])
        self.assertIs(portador.zona, Zone.CEMENTERIO)

    def test_v6_al_expirar_el_silencio_vuelve_a_conceder_sin_reanexar(self):
        g, portador, arma, _b = _montar(ALAS, ANGEL, 91603)
        E.perder_habilidad(g, P0, carta=arma.uid)
        self.assertFalse(C.keywords_con_auras(g, portador) & KW_INDESTRUCTIBLE)

        g.state.expirar_efectos_fin_turno()

        self.assertFalse(C.silenciada(g, arma))
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_INDESTRUCTIBLE)
        self.assertIn(arma.uid, portador.armas)
        self.assertEqual(E.destruir(g, P1, carta=portador.uid), [])


if __name__ == "__main__":
    unittest.main()
