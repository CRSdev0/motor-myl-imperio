"""Auditoría cerrada del verbo genérico Desterrar y sus costes.

Los programas compuestos de esta suite son sintéticos: verifican las primitivas
del motor sin atribuir texto nuevo a cartas del catálogo.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import Action, CardDb, CardType, Game, Zone  # noqa: E402
from myl.engine.cards import CardInst  # noqa: E402
from myl.engine import continuas as C  # noqa: E402
from myl.engine.efectos import (  # noqa: E402
    ErrorDeEfecto, aplicar_programa, desterrar,
)
from myl.engine.costes import Coste, CosteNoPagable, pagar_accion, puede_pagar_accion  # noqa: E402
from myl.engine.keywords import KW_INDESTRUCTIBLE, KW_INDESTERRABLE  # noqa: E402
from myl.engine.state import ErrorDeInvariante  # noqa: E402


DB = CardDb.load()


def nueva(seed: int = 901) -> Game:
    g = Game(
        [construir_mazo(DB, seed=seed, nombre="A"),
         construir_mazo(DB, seed=seed + 1, nombre="B")],
        DB, seed=seed * 7, nombres=("A", "B"),
    )
    while g.pendientes_mul:
        g.aplicar(g.acciones_legales()[0])
    return g


def definicion(numero: str):
    return next(d for d in DB.all()
                if d.numero.lstrip("0") == numero.lstrip("0"))


def poner(g: Game, numero: str, dueno: int, zona: Zone,
          *, controlador: int | None = None, uid: int | None = None) -> CardInst:
    d = definicion(numero)
    en_juego = zona.en_juego
    c = CardInst(
        uid=g.st.nuevo_uid() if uid is None else uid,
        def_id=d.id,
        owner=dueno,
        controller=(controlador if controlador is not None else (dueno if en_juego else None)),
        zona=zona,
        texto_flags=d.texto_flags,
    )
    if zona is Zone.CASTILLO:
        g.st.jugadores[dueno].castillo.append(c)
    else:
        g.st.jugadores[c.jugador_de_juego].zona(zona).append(c)
    return c


def aliado_normal():
    return next(d for d in DB.by_type(CardType.ALIADO)
                if not d.texto_flags & KW_INDESTERRABLE)


def oro_normal():
    return DB.by_type(CardType.ORO)[0]


class AuditoriaDesterrar(unittest.TestCase):
    def test_zonas_en_juego_mano_cementerio_y_castillo(self) -> None:
        g = nueva()
        zonas = (
            Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE, Zone.LINEA_APOYO,
            Zone.RESERVA_ORO, Zone.ORO_PAGADO,
        )
        for zona in zonas:
            numero = oro_normal().numero if zona in (Zone.RESERVA_ORO, Zone.ORO_PAGADO) else aliado_normal().numero
            c = poner(g, numero, 0, zona)
            self.assertTrue(g.desterrar(c), zona.value)
            self.assertEqual(c.zona, Zone.DESTIERRO, zona.value)
            self.assertIsNone(c.controller, zona.value)

        for zona in (Zone.MANO, Zone.CEMENTERIO, Zone.CASTILLO):
            c = poner(g, aliado_normal().numero, 0, zona)
            self.assertTrue(g.desterrar(c), zona.value)
            self.assertEqual(c.zona, Zone.DESTIERRO, zona.value)

    def test_indesterrable_impresa_solo_protege_en_juego(self) -> None:
        g = nueva()
        ind = next(d for d in DB.by_type(CardType.ALIADO)
                   if d.texto_flags & KW_INDESTERRABLE)
        mesa = poner(g, ind.numero, 0, Zone.LINEA_DEFENSA)
        self.assertTrue(g.es_indesterrable(mesa))
        self.assertFalse(g.desterrar(mesa))
        self.assertEqual(mesa.zona, Zone.LINEA_DEFENSA)

        for zona in (Zone.MANO, Zone.CEMENTERIO, Zone.CASTILLO):
            c = poner(g, ind.numero, 0, zona)
            self.assertFalse(g.es_indesterrable(c), zona.value)
            self.assertTrue(g.desterrar(c), zona.value)
            self.assertEqual(c.zona, Zone.DESTIERRO, zona.value)

    def test_indesterrable_otorgada_por_continua_existente(self) -> None:
        g = nueva()
        fuente = poner(g, aliado_normal().numero, 0, Zone.LINEA_DEFENSA)
        objetivo = poner(g, aliado_normal().numero, 0, Zone.LINEA_DEFENSA)
        g.continuas_declaradas[fuente.def_id] = [C._Declaracion(
            clave="continua:test_indesterrable",
            texto="otorga Indesterrable",
            efectos=[{"tipo": "keyword", "keyword": "indesterrable"}],
        )]
        self.assertTrue(C.tiene_keyword_por_aura(g, objetivo, "indesterrable"))
        self.assertTrue(g.es_indesterrable(objetivo))
        self.assertFalse(g.desterrar(objetivo))
        self.assertEqual(objetivo.zona, Zone.LINEA_DEFENSA)
        coste = Coste(accion="desterrar", n=1, zona=Zone.LINEA_DEFENSA,
                      seleccion=(objetivo.uid,))
        self.assertFalse(puede_pagar_accion(g, 0, coste)[0])

    def test_indestructible_sola_no_impide_desterrar(self) -> None:
        g = nueva()
        d = next(d for d in DB.by_type(CardType.ALIADO)
                 if d.texto_flags & KW_INDESTRUCTIBLE
                 and not d.texto_flags & KW_INDESTERRABLE)
        c = poner(g, d.numero, 0, Zone.LINEA_DEFENSA)
        self.assertTrue(g.desterrar(c))
        self.assertEqual(c.zona, Zone.DESTIERRO)

    def test_objetivo_indesterrable_legal_pero_movimiento_prevenido(self) -> None:
        g = nueva()
        d = next(d for d in DB.by_type(CardType.ALIADO)
                 if d.texto_flags & KW_INDESTERRABLE)
        c = poner(g, d.numero, 1, Zone.LINEA_DEFENSA)
        resultado = desterrar(
            g, 0, 1, a="rival",
            filtro=lambda card, _ctx: bool(card.texto_flags & KW_INDESTERRABLE),
        )
        self.assertEqual(resultado, [])
        self.assertEqual(c.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(g.elecciones)
        self.assertTrue(any(e.tipo == "destierro_bloqueado"
                            and e.datos.get("carta") == c.uid
                            for e in g.st.log.events))
        self.assertFalse(any(e.tipo == "mover" and e.datos.get("carta") == c.uid
                             for e in g.st.log.events))
        self.assertFalse(any(e.tipo == "salida_dispara"
                             and e.datos.get("carta") == c.uid
                             for e in g.st.log.events))

    def test_coste_indesterrable_impagable_antes_de_cobrar(self) -> None:
        g = nueva()
        target = next(d for d in DB.by_type(CardType.ALIADO)
                      if d.texto_flags & KW_INDESTERRABLE)
        c = poner(g, target.numero, 0, Zone.LINEA_DEFENSA)
        oro = g.st.oro_de_prueba(0)
        coste = Coste(oro=1, accion="desterrar", n=1,
                      zona=Zone.LINEA_DEFENSA, seleccion=(c.uid,))
        self.assertFalse(puede_pagar_accion(g, 0, coste)[0])
        oro_antes = tuple(x.uid for x in g.st.jugadores[0].reserva_oro)
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, coste)
        self.assertEqual(tuple(x.uid for x in g.st.jugadores[0].reserva_oro), oro_antes)
        self.assertEqual(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(c.zona, Zone.LINEA_DEFENSA)

    def test_coste_respeta_uid_elegido_y_no_consume_rng(self) -> None:
        g = nueva()
        p = g.st.jugadores[0]
        p.mano.clear()
        a = poner(g, aliado_normal().numero, 0, Zone.MANO)
        b = poner(g, aliado_normal().numero, 0, Zone.MANO)
        coste = Coste(accion="desterrar", n=1, seleccion=(b.uid,))
        self.assertTrue(puede_pagar_accion(g, 0, coste)[0])
        rng_antes = g.rng.getstate()
        resultado = pagar_accion(g, 0, coste)
        self.assertEqual(resultado.cartas, [b.uid])
        self.assertEqual(a.zona, Zone.MANO)
        self.assertEqual(b.zona, Zone.DESTIERRO)
        self.assertEqual(g.rng.getstate(), rng_antes)

    def test_coste_sin_seleccion_detecta_conjunto_compatible(self) -> None:
        g = nueva()
        p = g.st.jugadores[0]
        for z in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE,
                  Zone.LINEA_APOYO, Zone.RESERVA_ORO, Zone.ORO_PAGADO):
            p.zona(z).clear()
        host1 = poner(g, aliado_normal().numero, 0, Zone.LINEA_DEFENSA)
        host2 = poner(g, aliado_normal().numero, 0, Zone.LINEA_DEFENSA)
        arma_def = definicion("0256")
        arma1 = poner(g, arma_def.numero, 0, Zone.LINEA_DEFENSA)
        arma2 = poner(g, arma_def.numero, 0, Zone.LINEA_DEFENSA)
        host1.armas.append(arma1.uid)
        host2.armas.append(arma2.uid)

        self.assertFalse(puede_pagar_accion(
            g, 0, Coste(accion="desterrar", n=3,
                        zona=Zone.LINEA_DEFENSA),
        )[0])
        self.assertTrue(puede_pagar_accion(
            g, 0, Coste(accion="desterrar", n=2,
                        zona=Zone.LINEA_DEFENSA),
        )[0])
        independent = poner(g, aliado_normal().numero, 0, Zone.LINEA_DEFENSA)
        self.assertTrue(puede_pagar_accion(
            g, 0, Coste(accion="desterrar", n=3,
                        zona=Zone.LINEA_DEFENSA),
        )[0])
        self.assertEqual(independent.zona, Zone.LINEA_DEFENSA)

    def test_consulta_coste_repetida_es_pura_incluso_con_continua_malformada(self) -> None:
        g = nueva()
        p = g.st.jugadores[0]
        p.zona(Zone.LINEA_DEFENSA).clear()
        fuente = poner(g, aliado_normal().numero, 0, Zone.LINEA_DEFENSA)
        target = poner(g, aliado_normal().numero, 0, Zone.LINEA_DEFENSA)
        g.continuas_declaradas[fuente.def_id] = [C._Declaracion(
            clave="continua:test_condicion_no_reconocida",
            texto="programa sintético",
            condiciones=[{"tipo": "condicion_no_registrada"}],
            efectos=[{"tipo": "keyword", "keyword": "indesterrable"}],
        )]
        coste = Coste(oro=1, accion="desterrar", n=1,
                      zona=Zone.LINEA_DEFENSA)
        zonas_antes = {
            (j.indice, z): tuple(c.uid for c in j.zona(z))
            for j in g.st.jugadores for z in Zone
        }
        log_antes = tuple(g.st.log.events)
        rng_antes = g.rng.getstate()
        for _ in range(5):
            self.assertTrue(puede_pagar_accion(g, 0, coste)[0])
        self.assertEqual(zonas_antes, {
            (j.indice, z): tuple(c.uid for c in j.zona(z))
            for j in g.st.jugadores for z in Zone
        })
        self.assertEqual(tuple(g.st.log.events), log_antes)
        self.assertEqual(g.rng.getstate(), rng_antes)
        self.assertEqual(target.zona, Zone.LINEA_DEFENSA)

    def test_coste_cero_y_recursos_insuficientes(self) -> None:
        g = nueva()
        p = g.st.jugadores[0]
        p.mano.clear()
        coste_cero = Coste(accion="desterrar", n=0)
        self.assertTrue(puede_pagar_accion(g, 0, coste_cero)[0])
        rng_antes = g.rng.getstate()
        self.assertEqual(pagar_accion(g, 0, coste_cero).cartas, [])
        self.assertEqual(g.rng.getstate(), rng_antes)
        self.assertFalse(g.elecciones)
        insuficiente = Coste(accion="desterrar", n=1, zona=Zone.MANO)
        self.assertFalse(puede_pagar_accion(g, 0, insuficiente)[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, insuficiente)

    def test_coste_desde_castillo_usa_tope_sin_eleccion_ni_filtro(self) -> None:
        g = nueva()
        p = g.st.jugadores[0]
        p.castillo.clear()
        cartas = [poner(g, aliado_normal().numero, 0, Zone.CASTILLO)
                  for _ in range(3)]
        rng_antes = g.rng.getstate()
        coste = Coste(accion="desterrar", n=1, zona=Zone.CASTILLO)
        self.assertTrue(puede_pagar_accion(g, 0, coste)[0])
        self.assertEqual(pagar_accion(g, 0, coste).cartas, [cartas[0].uid])
        self.assertEqual(list(p.castillo), cartas[1:])
        self.assertEqual(g.rng.getstate(), rng_antes)
        self.assertFalse(g.elecciones)
        filtrado = Coste(accion="desterrar", n=1, zona=Zone.CASTILLO,
                         filtro="aliado")
        self.assertFalse(puede_pagar_accion(g, 0, filtrado)[0])

    def test_coste_rechaza_portador_y_arma_sin_gastar_oro(self) -> None:
        g = nueva()
        p = g.st.jugadores[0]
        p.zona(Zone.LINEA_DEFENSA).clear()
        host = poner(g, aliado_normal().numero, 0, Zone.LINEA_DEFENSA)
        arma = poner(g, definicion("0256").numero, 0, Zone.LINEA_DEFENSA)
        host.armas.append(arma.uid)
        oro = g.st.oro_de_prueba(0)
        coste = Coste(oro=1, accion="desterrar", n=2,
                      zona=Zone.LINEA_DEFENSA,
                      seleccion=(host.uid, arma.uid))
        self.assertFalse(puede_pagar_accion(g, 0, coste)[0])
        with self.assertRaises(CosteNoPagable):
            pagar_accion(g, 0, coste)
        self.assertEqual(oro.zona, Zone.RESERVA_ORO)
        self.assertEqual(host.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(arma.zona, Zone.LINEA_DEFENSA)

    def test_armas_pueden_ser_pago_entre_si_sin_portador(self) -> None:
        g = nueva()
        p = g.st.jugadores[0]
        p.zona(Zone.LINEA_DEFENSA).clear()
        host = poner(g, aliado_normal().numero, 0, Zone.LINEA_DEFENSA)
        a = poner(g, definicion("0256").numero, 0, Zone.LINEA_DEFENSA)
        b = poner(g, definicion("0256").numero, 0, Zone.LINEA_DEFENSA)
        host.armas.extend((a.uid, b.uid))
        coste = Coste(accion="desterrar", n=2, zona=Zone.LINEA_DEFENSA,
                      seleccion=(a.uid, b.uid))
        self.assertTrue(puede_pagar_accion(g, 0, coste)[0])
        self.assertEqual(pagar_accion(g, 0, coste).cartas, [a.uid, b.uid])
        self.assertEqual(host.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(host.armas, [])

    def test_candidatas_de_coste_siguen_control_no_propiedad(self) -> None:
        g = nueva()
        g.st.jugadores[0].zona(Zone.LINEA_DEFENSA).clear()
        arma = poner(g, definicion("0256").numero, 1,
                     Zone.LINEA_DEFENSA, controlador=0)
        coste = Coste(accion="desterrar", n=1, zona=Zone.LINEA_DEFENSA,
                      seleccion=(arma.uid,))
        self.assertTrue(puede_pagar_accion(g, 0, coste)[0])
        pagar_accion(g, 0, coste)
        self.assertEqual(arma.zona, Zone.DESTIERRO)
        self.assertIn(arma, g.st.jugadores[1].destierro)

    def test_destierro_de_controlador_rival_va_al_destierro_del_dueno(self) -> None:
        g = nueva()
        c = poner(g, aliado_normal().numero, 0, Zone.LINEA_DEFENSA,
                  controlador=1)
        self.assertTrue(g.desterrar(c))
        self.assertIn(c, g.st.jugadores[0].destierro)
        self.assertNotIn(c, g.st.jugadores[1].destierro)
        self.assertIsNone(c.controller)

    def test_arrastre_de_arma_va_a_su_dueno(self) -> None:
        g = nueva()
        host = poner(g, aliado_normal().numero, 0, Zone.LINEA_DEFENSA)
        arma = poner(g, definicion("0256").numero, 1,
                     Zone.LINEA_DEFENSA, controlador=0)
        # Incluso una referencia repetida no debe dejar el Arma desterrada
        # vinculada al permanente que permanece en juego.
        host.armas.extend((arma.uid, arma.uid))
        self.assertTrue(g.desterrar(host))
        self.assertIn(host, g.st.jugadores[0].destierro)
        self.assertIn(arma, g.st.jugadores[1].destierro)
        self.assertEqual(host.armas, [])
        self.assertIsNone(arma.controller)
        ubicaciones_arma = sum(
            arma in j.zona(z) for j in g.st.jugadores for z in Zone
        )
        self.assertEqual(ubicaciones_arma, 1)

    def test_carcosa_dispara_salida_automaticamente_desde_mesa(self) -> None:
        for modo in ("directo", "efecto"):
            with self.subTest(modo=modo):
                g = nueva(913 if modo == "directo" else 914)
                carcosa = poner(g, "0257", 0, Zone.LINEA_APOYO)
                self.assertEqual(g.registrar_habilidades_de(carcosa), 4)  # F4: etb, 2 comienzo_turno, salida
                castillo_rival = len(g.st.jugadores[1].castillo)
                if modo == "directo":
                    self.assertTrue(g.desterrar(carcosa))
                else:
                    resultado = desterrar(
                        g, 0, 1, filtro=lambda d, _ctx: d.numero.lstrip("0") == "257",
                    )
                    self.assertEqual(resultado, [carcosa.uid])
                salidas = [e for e in g.st.log.events
                           if e.tipo == "salida_dispara"
                           and e.datos.get("carta") == carcosa.uid]
                self.assertEqual(len(salidas), 1)
                self.assertFalse(salidas[0].datos["suprimida"])
                self.assertEqual(carcosa.zona, Zone.DESTIERRO)
                self.assertLess(len(g.st.jugadores[1].castillo), castillo_rival)

    def test_no_hay_salida_dispara_desde_zonas_fuera_de_juego(self) -> None:
        for zona in (Zone.MANO, Zone.CEMENTERIO, Zone.CASTILLO):
            with self.subTest(zona=zona.value):
                g = nueva(920 + list((Zone.MANO, Zone.CEMENTERIO, Zone.CASTILLO)).index(zona))
                carcosa = poner(g, "0257", 0, zona)
                g.registrar_habilidades_de(carcosa)
                castillo_rival = len(g.st.jugadores[1].castillo)
                self.assertTrue(g.desterrar(carcosa))
                self.assertFalse(any(e.tipo == "salida_dispara"
                                     and e.datos.get("carta") == carcosa.uid
                                     for e in g.st.log.events))
                self.assertEqual(len(g.st.jugadores[1].castillo), castillo_rival)

    def test_salida_de_portador_y_arma_notificada_una_vez(self) -> None:
        g = nueva()
        host = poner(g, "0257", 0, Zone.LINEA_DEFENSA)
        arma = poner(g, "0172", 0, Zone.LINEA_DEFENSA)
        host.armas.append(arma.uid)
        self.assertEqual(g.registrar_habilidades_de(host), 4)
        # #172 tiene tres disparadas (etb, fase_final y salida): el conteo
        # comprueba que se registran todas, y abajo que la SALIDA se avisa
        # una sola vez.
        self.assertEqual(g.registrar_habilidades_de(arma), 3)
        self.assertTrue(g.desterrar(host))
        eventos = [e for e in g.st.log.events if e.tipo == "salida_dispara"]
        por_uid = {uid: sum(e.datos.get("carta") == uid for e in eventos)
                   for uid in (host.uid, arma.uid)}
        self.assertEqual(por_uid, {host.uid: 1, arma.uid: 1})

    def test_castillo_toma_tope_o_fondo_sin_eleccion_ni_barajar(self) -> None:
        g = nueva()
        p = g.st.jugadores[0]
        p.castillo.clear()
        g.st.log.clear()
        cartas = [poner(g, aliado_normal().numero, 0, Zone.CASTILLO)
                  for _ in range(5)]
        resultado_tope = desterrar(g, 0, 2, zonas=("castillo",))
        self.assertEqual(resultado_tope, [c.uid for c in cartas[:2]])
        self.assertEqual(list(p.castillo), cartas[2:])
        self.assertFalse(g.elecciones)
        self.assertFalse(any(e.tipo == "barajar_castillo" for e in g.st.log.events))

        g2 = nueva(931)
        p2 = g2.st.jugadores[0]
        p2.castillo.clear()
        g2.st.log.clear()
        fondo = [poner(g2, aliado_normal().numero, 0, Zone.CASTILLO)
                 for _ in range(5)]
        resultado_fondo = desterrar(g2, 0, 2, zonas=("fondo_castillo",))
        self.assertEqual(resultado_fondo, [c.uid for c in fondo[-2:]])
        self.assertEqual(list(p2.castillo), fondo[:-2])
        self.assertFalse(g2.elecciones)
        self.assertFalse(any(e.tipo == "barajar_castillo" for e in g2.st.log.events))

    def test_castillo_no_se_mezcla_en_eleccion_con_zonas_visibles(self) -> None:
        g = nueva()
        p = g.st.jugadores[0]
        for zona in (Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE,
                     Zone.LINEA_APOYO, Zone.RESERVA_ORO, Zone.ORO_PAGADO):
            p.zona(zona).clear()
        p.castillo.clear()
        visible = poner(g, aliado_normal().numero, 0, Zone.LINEA_DEFENSA)
        oculta = poner(g, aliado_normal().numero, 0, Zone.CASTILLO)
        rng_antes = g.rng.getstate()

        with self.assertRaises(ErrorDeEfecto):
            desterrar(
                g, 0, 1,
                zonas=("linea_defensa", "castillo"),
            )

        self.assertEqual(visible.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(oculta.zona, Zone.CASTILLO)
        self.assertFalse(g.elecciones)
        self.assertEqual(g.rng.getstate(), rng_antes)

    def test_derrota_al_desterrar_ultima_carta_y_cada_jugador_se_detiene(self) -> None:
        g = nueva()
        for j in g.st.jugadores:
            j.castillo.clear()
        ultima_p0 = poner(g, aliado_normal().numero, 0, Zone.CASTILLO)
        ultima_p1 = poner(g, aliado_normal().numero, 1, Zone.CASTILLO)
        res = desterrar(g, 0, 1, zonas=("castillo",), cada_jugador=True)
        self.assertEqual(res, [ultima_p0.uid])
        self.assertEqual(g.st.ganador, 1)
        self.assertEqual(ultima_p0.zona, Zone.DESTIERRO)
        self.assertEqual(ultima_p1.zona, Zone.CASTILLO)
        self.assertEqual([e.datos.get("perdedor") for e in g.st.log.events
                          if e.tipo == "fin"], [0])

    def test_cada_jugador_empieza_por_el_turno_activo_no_por_controlador(self) -> None:
        g = nueva()
        for j in g.st.jugadores:
            j.castillo.clear()
        ultima_activo = poner(g, aliado_normal().numero, 1, Zone.CASTILLO)
        ultima_controlador = poner(g, aliado_normal().numero, 0, Zone.CASTILLO)
        g.st.turno_de = 1

        resultado = desterrar(
            g, 0, 1, zonas=("castillo",), cada_jugador=True,
        )

        self.assertEqual(resultado, [ultima_activo.uid])
        self.assertEqual(g.st.ganador, 0)
        self.assertEqual(ultima_activo.zona, Zone.DESTIERRO)
        self.assertEqual(ultima_controlador.zona, Zone.CASTILLO)

    def test_derrota_aborta_pasos_posteriores_del_programa(self) -> None:
        g = nueva()
        for j in g.st.jugadores:
            j.castillo.clear()
        ultima_p0 = poner(g, aliado_normal().numero, 0, Zone.CASTILLO)
        ultima_p1 = poner(g, aliado_normal().numero, 1, Zone.CASTILLO)
        g.st.log.clear()
        aplicar_programa(g, [
            {"v": "desterrar", "params": {"n": 1, "zonas": ["castillo"],
                                            "cada_jugador": True}},
            {"v": "robar", "params": {"n": 1}},
        ], 0)
        self.assertEqual(g.st.ganador, 1)
        self.assertEqual(ultima_p1.zona, Zone.CASTILLO)
        self.assertFalse(any(e.tipo == "robar" for e in g.st.log.events))
        self.assertEqual(ultima_p0.zona, Zone.DESTIERRO)

    def test_cantidad_cero_invalida_y_modo_carta_respetan_contrato(self) -> None:
        g = nueva()
        c = poner(g, aliado_normal().numero, 0, Zone.LINEA_DEFENSA)
        for n in (0,):
            self.assertEqual(desterrar(g, 0, n, carta=c.uid), [])
        self.assertFalse(g.elecciones)
        self.assertEqual(c.zona, Zone.LINEA_DEFENSA)
        for n in (-1, "1", True):
            with self.subTest(n=n), self.assertRaises((TypeError, ValueError)):
                desterrar(g, 0, n)
        self.assertEqual(c.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(g.elecciones)
        self.assertEqual(desterrar(g, 0, 1, zonas=("mano",), carta=c.uid), [])
        self.assertEqual(c.zona, Zone.LINEA_DEFENSA)
        with self.assertRaises(ValueError):
            desterrar(g, 0, 2, carta=c.uid)
        with self.assertRaises(ErrorDeEfecto):
            desterrar(g, 0, 1, zonas=("zona_desconocida",), carta=c.uid)
        self.assertEqual(c.zona, Zone.LINEA_DEFENSA)

    def test_candidata_revalidada_si_cambia_de_zona_antes_de_elegir(self) -> None:
        g = nueva()
        a = poner(g, aliado_normal().numero, 1, Zone.LINEA_DEFENSA)
        b = poner(g, aliado_normal().numero, 1, Zone.LINEA_DEFENSA)
        resultado = desterrar(g, 0, 1, a="rival")
        self.assertEqual(resultado, [])
        self.assertEqual(len(g.elecciones), 1)
        g.st.mover(a, Zone.CEMENTERIO, razon="test_cambio_de_zona")
        g.aplicar(Action.elegir_cartas([a.uid]))
        self.assertEqual(a.zona, Zone.CEMENTERIO)
        self.assertEqual(b.zona, Zone.LINEA_DEFENSA)
        self.assertFalse(g.elecciones)
        eventos = [e for e in g.st.log.events if e.tipo == "desterrar_elegido"]
        self.assertEqual(eventos[-1].datos.get("elegidas"), [])

    def test_eleccion_de_mano_privada_en_accion_y_log(self) -> None:
        g = nueva()
        p1 = g.st.jugadores[1]
        p1.mano.clear()
        cartas = [poner(g, aliado_normal().numero, 1, Zone.MANO) for _ in range(2)]
        desterrar(g, 0, 1, zonas=("mano",), a="rival")
        self.assertEqual(len(g.elecciones), 1)
        self.assertTrue(g.elecciones[0].privada)
        g.aplicar(Action.elegir_cartas([cartas[1].uid]))
        publicos = [e for e in g.st.log.events
                    if e.destinatarios_privados is None
                    and e.tipo in ("accion", "eleccion_resuelta", "desterrar_elegido")]
        self.assertFalse(any(e.datos.get("eleccion") == [cartas[1].uid]
                             or e.datos.get("elegidas") == [cartas[1].uid]
                             for e in publicos))
        self.assertTrue(any(e.tipo == "eleccion_resuelta"
                            and e.datos.get("eleccion") == [cartas[1].uid]
                            and e.destinatarios_privados == (1,)
                            for e in g.st.log.events))

    def test_repartir_mantiene_desterrar_como_destierro_y_barajar(self) -> None:
        g = nueva()
        p = g.st.jugadores[0]
        p.cementerio.clear()
        barajar = poner(g, aliado_normal().numero, 0, Zone.CEMENTERIO)
        exiliar = poner(g, aliado_normal().numero, 0, Zone.CEMENTERIO)
        programa = [{
            "op": "repartir", "n": 2, "zonas": ["cementerio"],
            "verbos": [
                {"v": "barajar", "params": {"n": 1, "objetivo": "cementerio"}},
                {"v": "desterrar", "params": {"n": 1, "zonas": ["cementerio"]}},
            ],
        }]
        aplicar_programa(g, programa, 0)
        if g.elecciones:
            g.aplicar(Action.elegir_cartas([barajar.uid]))
        if g.elecciones:
            g.aplicar(Action.elegir_cartas([barajar.uid]))
        if g.elecciones:
            g.aplicar(Action.elegir_cartas([exiliar.uid]))
        self.assertEqual(barajar.zona, Zone.CASTILLO)
        self.assertEqual(exiliar.zona, Zone.DESTIERRO)
        self.assertFalse(any(e.tipo == "destruccion" for e in g.st.log.events))
        self.assertFalse(any(e.tipo == "botar_castillo" for e in g.st.log.events))
        self.assertFalse(any(e.tipo in ("descartar", "descarte_dispara")
                             for e in g.st.log.events))

    def test_rechaza_instancia_inexistente_duplicada_y_ya_desterrada(self) -> None:
        g = nueva()
        ausente = poner(g, aliado_normal().numero, 0, Zone.LINEA_DEFENSA)
        g.st.jugadores[0].linea_defensa.remove(ausente)
        self.assertFalse(g.desterrar(ausente))

        duplicada = poner(g, aliado_normal().numero, 0, Zone.LINEA_DEFENSA)
        g.st.jugadores[1].linea_defensa.append(duplicada)
        with self.assertRaises(ErrorDeInvariante):
            g.desterrar(duplicada)
        g.st.jugadores[1].linea_defensa.remove(duplicada)

        self.assertTrue(g.desterrar(duplicada))
        self.assertFalse(g.desterrar(duplicada))


if __name__ == "__main__":
    unittest.main(verbosity=2)
