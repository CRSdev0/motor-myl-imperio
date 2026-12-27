"""Revisión línea por línea de Titanes: cartas que elegían por el jugador o
simplificaban su texto impreso."""
from __future__ import annotations

import json
import os
import sys
import unittest
from pathlib import Path

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine import modcoste as MC  # noqa: E402
from myl.engine.actions import Action  # noqa: E402
from myl.engine.cards import CardType  # noqa: E402
from myl.engine.keywords import (  # noqa: E402
    KW_EXHUMAR, KW_IMBLOQUEABLE,
)
from myl.engine.timing import TP  # noqa: E402
from myl.engine.zones import Zone  # noqa: E402
from tests.plantilla_titanes import (  # noqa: E402
    activaciones_titanes, colocar_titanes, def_de_titanes, partida_titanes,
    relleno_titanes, responder_titanes,
)
from tests.test_sublote_titanes_f3h import (  # noqa: E402
    _aliado_inerte, _en_vigilia, _oro_inerte,
)

DEF, CEM, DES = Zone.LINEA_DEFENSA, Zone.CEMENTERIO, Zone.DESTIERRO
MANO, CAS = Zone.MANO, Zone.CASTILLO


def mesa(seed: int = 1, castillos: int = 0):
    g = partida_titanes(seed=seed)
    _en_vigilia(g, 0)
    if castillos:
        relleno_titanes(g, 0, CAS, castillos)
        relleno_titanes(g, 1, CAS, castillos)
    return g


def jugar(g, inst, oros: int | None = None):
    n = def_de_titanes(
        g.db.get(inst.def_id).numero).coste_oro if oros is None else oros
    for _ in range(n or 0):
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
    g.aplicar(Action.jugar(inst.uid))


def elegir(g, *cartas):
    """Elige y confirma: una selección por debajo del máximo queda abierta."""
    uids = tuple(c if isinstance(c, int) else c.uid for c in cartas)
    e = g.elecciones[0]
    g.aplicar(Action.elegir_cartas(uids))
    if g.elecciones and g.elecciones[0] is e:
        g.aplicar(Action.elegir_cartas(uids))


def opcion(g, clave):
    g.aplicar(Action.elegir_opcion(clave))


def aceptar(g):
    """Acepta la disparada opcional pendiente."""
    elegir(g, *g.elecciones[0].candidatos)


class RevisionTitanes(unittest.TestCase):
    def test_c4123_cada_jugador_elige_el_aliado_que_conserva(self):
        for numero in (4123, 4183, 4239):
            with self.subTest(numero):
                g = mesa(castillos=9)
                propios = [_aliado_inerte(g, 0, DEF, coste=1) for _ in range(3)]
                ajenos = [_aliado_inerte(g, 1, DEF, coste=1) for _ in range(3)]
                jugar(g, colocar_titanes(g, 0, numero, MANO))
                self.assertEqual(g.elecciones[0].jugador, 0)
                elegir(g, propios[2])
                self.assertEqual(g.elecciones[0].jugador, 1)
                elegir(g, ajenos[1])
                self.assertEqual([c.zona is DEF for c in propios],
                                 [False, False, True])
                self.assertEqual([c.zona is DEF for c in ajenos],
                                 [False, True, False])

    def test_c4151_elige_cual_de_las_mostradas_destierra(self):
        g = mesa()
        _aliado_inerte(g, 0, CAS)
        _oro_inerte(g, 0, CAS)
        ajenas = relleno_titanes(g, 1, CAS, 5)
        jugar(g, colocar_titanes(g, 0, 4151, MANO))
        self.assertEqual(g.elecciones[0].candidatos,
                         tuple(c.uid for c in ajenas))
        elegir(g, ajenas[3])
        self.assertEqual([c for c in ajenas if c.zona is DES], [ajenas[3]])

    def test_c4226_elige_castillo_cartas_y_destino_de_cada_una(self):
        for lado, dueno in (("propio", 0), ("rival", 1)):
            with self.subTest(lado):
                g = mesa(castillos=6)
                top = list(g.state.jugadores[dueno].castillo)
                jugar(g, colocar_titanes(g, 0, 4226, MANO))
                opcion(g, lado)
                elegir(g, top[1], top[3], top[5])
                elegir(g, top[3])
                self.assertEqual([top[i].zona for i in (1, 3, 5)],
                                 [DES, CEM, DES])

    def test_c4114_puede_elegir_un_aliado_propio(self):
        g = mesa(castillos=5)
        mio = _aliado_inerte(g, 0, DEF, coste=2)
        _aliado_inerte(g, 1, DEF, coste=1)
        jugar(g, colocar_titanes(g, 0, 4114, MANO))
        elegir(g, mio)
        self.assertEqual(g.state.nombre_de(mio), "Titán")
        self.assertEqual(len(g.state.jugadores[1].cementerio), 2)

    def test_c4140_vuelve_como_arma_del_aliado_elegido(self):
        g = mesa()
        a, b = (_aliado_inerte(g, 0, DEF) for _ in range(2))
        ori = colocar_titanes(g, 0, 4140, DEF)
        E.destruir(g, 0, carta=ori.uid, a="propio")
        for _ in range(4):
            if not g.elecciones:
                break
            elegir(g, b)
        self.assertTrue(ori.zona.en_juego)
        self.assertIs(g.state.tipo_efectivo(ori), CardType.ARMA)
        self.assertEqual((a.armas, b.armas), ([], [ori.uid]))
        self.assertTrue(C.keywords_con_auras(g, b) & KW_IMBLOQUEABLE)
        self.assertEqual(g.fuerza_efectiva(b), g.fuerza_efectiva(a) + 2)

    def test_c4143_suma_de_costes_limitada_por_los_aliados_desterrados(self):
        g = mesa()
        for _ in range(2):
            _aliado_inerte(g, 0, DES)
        uno, dos = (_aliado_inerte(g, 1, DEF, coste=n) for n in (1, 2))
        jugar(g, colocar_titanes(g, 0, 4143, MANO))
        aceptar(g)
        with self.assertRaises(Exception):
            elegir(g, uno, dos)
        elegir(g, dos)
        self.assertEqual((uno.zona, dos.zona), (DEF, CAS))

    def test_c4144_aumenta_solo_los_titanes_elegidos(self):
        g = mesa(castillos=6)
        dyy = colocar_titanes(g, 0, 4144, DEF)
        otro = colocar_titanes(g, 1, 4114, DEF)
        antes = MC.coste_en_juego(g, dyy), MC.coste_en_juego(g, otro)
        nada = _oro_inerte(g, 0, MANO)
        for c in list(g.state.jugadores[0].castillo)[:1]:
            g.state.jugadores[0].castillo.remove(c)
            g.state.jugadores[0].castillo.appendleft(c)
        g.aplicar(activaciones_titanes(g, dyy)[0])
        elegir(g, otro)
        elegir(g, nada)
        self.assertEqual(
            (MC.coste_en_juego(g, dyy), MC.coste_en_juego(g, otro)),
            (antes[0], antes[1] + 2))
        self.assertEqual(len(g.state.jugadores[1].cementerio), 0)

    def test_c4242_elige_aliado_cementerio_y_castillo(self):
        g = mesa(castillos=12)
        jup = colocar_titanes(g, 0, 4242, DEF)
        a, b = (_aliado_inerte(g, 1, DEF) for _ in range(2))
        propias = [_oro_inerte(g, 0, CEM) for _ in range(4)]
        for _ in range(3):
            _oro_inerte(g, 1, CEM)
        for nombre in ("Argos", "Belta", "Bullnax", "Lycón", "Pallax"):
            d = next(d for d in g.db.all() if d.nombre == nombre)
            colocar_titanes(
                g, 0, d.numero,
                Zone.RESERVA_ORO if d.tipo is CardType.ORO else DEF)
        g.aplicar(activaciones_titanes(g, jup)[0])
        elegir(g, b)
        elegir(g, *propias[1:])
        opcion(g, "Castillo oponente")
        self.assertIs(a.zona, DEF)
        self.assertIn(b.zona, (CAS, DES))
        self.assertEqual([c.zona for c in propias], [CEM, CAS, CAS, CAS])
        self.assertEqual(len(g.state.jugadores[1].destierro), 10)

    def test_c4247_elige_que_aliado_va_a_la_mano(self):
        g = mesa()
        az = colocar_titanes(g, 0, 4247, DEF)
        a = _aliado_inerte(g, 0, CAS)
        _oro_inerte(g, 0, CAS)
        b = _aliado_inerte(g, 0, CAS)
        g.aplicar(activaciones_titanes(g, az)[0])
        elegir(g, b)
        self.assertEqual((a.zona, b.zona), (DES, MANO))

    def test_c4246_ataque_solo_si_ataca_sola(self):
        for otros in (0, 1):
            with self.subTest(otros):
                g = mesa()
                ak = colocar_titanes(g, 0, 4246, DEF)
                x = _aliado_inerte(g, 0, CEM)
                y = _aliado_inerte(g, 0, CEM)
                g.atacantes = [ak.uid] + [
                    _aliado_inerte(g, 0, DEF).uid for _ in range(otros)]
                g.disparar_ataque(ak)
                if otros:
                    self.assertFalse(g.elecciones)
                    continue
                aceptar(g)
                elegir(g, y)
                self.assertEqual((x.zona, y.zona), (CEM, DES))

    def test_c4257_elige_los_aliados_que_ganan_exhumar(self):
        g = mesa()
        v = colocar_titanes(g, 0, 4257, DEF)
        cem = [_aliado_inerte(g, 0, CEM) for _ in range(3)]
        g.aplicar(activaciones_titanes(g, v)[0])
        elegir(g, cem[0], cem[2])
        self.assertEqual([bool(C.keywords_con_auras(g, c) & KW_EXHUMAR)
                          for c in cem], [True, False, True])

    def test_c4259_busca_en_cualquier_castillo_y_lo_juega_pagando(self):
        g = mesa(castillos=4)
        tal = colocar_titanes(g, 1, 4285, CAS)
        jugar(g, colocar_titanes(g, 0, 4259, MANO), oros=6)
        aceptar(g)
        opcion(g, "castillo_rival")
        antes = len(g.state.jugadores[0].reserva_oro)
        elegir(g, tal)
        responder_titanes(g)
        self.assertIsNot(tal.zona, CAS)
        self.assertEqual(antes - len(g.state.jugadores[0].reserva_oro),
                         def_de_titanes(4285).coste_oro)

    def test_c4111_no_baraja_al_que_no_puede_salir(self):
        g = mesa()
        fijo = _aliado_inerte(g, 1, DEF)
        E.conceder_estado(g, 1, carta=fijo.uid, estado="no_sale",
                          duracion="proximo_turno")
        otro = _aliado_inerte(g, 1, DEF)
        bl = colocar_titanes(g, 0, 4111, MANO)
        jugar(g, bl)
        opcion(g, "barajar")
        self.assertEqual((fijo.zona, otro.zona, bl.zona), (DEF, CAS, DEF))

    def test_c4037_reduce_un_solo_oro(self):
        g = mesa()
        nu = colocar_titanes(g, 0, 4037, MANO)
        base = g.coste_efectivo(nu)
        colocar_titanes(g, 0, 4215, Zone.LINEA_APOYO)
        g.state.jugo_tipo_en_turno_propio_anterior = lambda *a, **k: True
        self.assertEqual(g.coste_efectivo(nu), base - 1)

    def test_c4071_un_disparo_por_cada_vez_que_pone_cartas(self):
        # Black Ursa (#4112) pone una carta en la mano; Demonio Tenebris
        # (#4288) Roba tres de una vez: dos disparos, cuatro cartas.
        g = mesa(castillos=20)
        colocar_titanes(g, 1, 4071, DEF)
        ursa = colocar_titanes(g, 0, 4112, DEF)
        dem = colocar_titanes(g, 0, 4288, DEF)
        g.aplicar(next(a for a in activaciones_titanes(g, ursa)
                       if a.objetivo in (0, None)))
        responder_titanes(g)
        self.assertEqual(len(g.state.jugadores[0].cementerio), 1)
        g.aplicar(activaciones_titanes(g, dem)[0])
        responder_titanes(g, opcion="3")
        self.assertEqual(len(g.state.jugadores[0].mano), 4)
        self.assertEqual(len(g.state.jugadores[0].cementerio), 4)

    def test_c4279_baraja_cartas_en_juego(self):
        g = mesa(castillos=5)
        rival = _aliado_inerte(g, 1, DEF, coste=3)
        cem = _aliado_inerte(g, 1, CEM, coste=1)
        t = colocar_titanes(g, 0, 4279, MANO)
        jugar(g, t, oros=2)
        opcion(g, "barajar")
        self.assertIn(rival.uid, g.elecciones[0].candidatos)
        self.assertNotIn(cem.uid, g.elecciones[0].candidatos)

    def test_c4110_y_otras_solo_en_tu_vigilia(self):
        for numero in (4110, 4158, 4254, 4093):
            with self.subTest(numero):
                g = mesa(castillos=4)
                _aliado_inerte(g, 1, DEF, coste=1)
                _oro_inerte(g, 0, Zone.RESERVA_ORO)
                port = _aliado_inerte(g, 0, DEF)
                zona = (Zone.LINEA_APOYO if def_de_titanes(numero).tipo
                        in (CardType.ARMA, CardType.TOTEM) else DEF)
                c = colocar_titanes(g, 0, numero, zona)
                if def_de_titanes(numero).tipo is CardType.ARMA:
                    port.armas.append(c.uid)
                self.assertTrue(activaciones_titanes(g, c))
                g.state.turno_de = g.state.activo = 1
                g.state.inactivo = 0
                self.assertFalse(activaciones_titanes(g, c))

    def test_c4015_rival_no_sube_aliados_de_ese_cementerio(self):
        for numero in (4015, 4025):
            with self.subTest(numero):
                g = mesa()
                colocar_titanes(g, 0, numero, DEF)
                al = _aliado_inerte(g, 0, CEM)
                fuente = _oro_inerte(g, 1, Zone.RESERVA_ORO)
                E.subir(g, 1, carta=al.uid, fuente=fuente)
                self.assertIs(al.zona, CEM)

    def test_c4025_rival_no_sube_aliados_de_ese_cementerio(self):
        self.test_c4015_rival_no_sube_aliados_de_ese_cementerio()

    def test_c4137_no_busca_si_buscar_esta_prohibido(self):
        g = mesa(castillos=2)
        g.prohibe_buscar_mirar_mostrar = lambda *a, **k: True
        tot = next(d for d in g.db.all()
                   if d.tipo is CardType.TOTEM and d.coste_oro == 1)
        c = colocar_titanes(g, 0, tot.numero, CAS)
        jugar(g, colocar_titanes(g, 0, 4137, MANO))
        responder_titanes(g, elegir=[c.uid])
        self.assertIs(c.zona, CAS)

    def test_condiciones_de_programas_bien_formadas(self):
        """Una condición mal escrita se evalúa siempre como falsa, sin avisar."""
        from myl.engine import condiciones as K

        # `en_zona` y `raza_minima` los resuelve el motor de continuas.
        propias = {"en_zona", "raza_minima", "portador_cumple"}
        malas = []

        def recorrer(nodo, ruta):
            if isinstance(nodo, list):
                for i, hijo in enumerate(nodo):
                    recorrer(hijo, f"{ruta}/{i}")
                return
            if not isinstance(nodo, dict):
                return
            for clave, valor in nodo.items():
                if clave in ("condicion", "condiciones"):
                    for cond in valor if isinstance(valor, list) else [valor]:
                        if (isinstance(cond, dict) and "tipo" in cond
                                and cond["tipo"] not in propias):
                            try:
                                K.validar(cond)
                            except ValueError as exc:
                                malas.append((ruta, str(exc)))
                recorrer(valor, f"{ruta}/{clave}")

        raiz = Path(__file__).resolve().parents[1] / "datos"
        for archivo in sorted(raiz.glob("programas*/*.json")):
            recorrer(json.loads(archivo.read_text(encoding="utf-8")),
                     archivo.name)
        self.assertEqual(malas, [])

    def test_c4098_agrupa_solo_si_esta_en_la_reserva(self):
        for zona, espera in ((Zone.RESERVA_ORO, DEF),
                             (Zone.ORO_PAGADO, Zone.LINEA_ATAQUE)):
            with self.subTest(zona):
                g = mesa(castillos=4)
                colocar_titanes(g, 0, 4098, zona)
                al = _aliado_inerte(g, 0, Zone.LINEA_ATAQUE)
                g.state.registrar_historial(0, "ataque", inst=al)
                g.state.tp = TP.INICIO_FASE_FINAL
                g._resolver_no_decision(TP.INICIO_FASE_FINAL)
                responder_titanes(g)
                self.assertIs(al.zona, espera)

    def test_c4133_sin_armas_destruye_un_aliado(self):
        for numero in (4133, 4193):
            with self.subTest(numero):
                g = mesa()
                barato = _aliado_inerte(g, 1, DEF, coste=2)
                _aliado_inerte(g, 1, DEF, coste=3)
                jugar(g, colocar_titanes(g, 0, numero, MANO))
                elegir(g, barato)
                self.assertIs(barato.zona, CEM)

    def test_c4014_solo_reacciona_en_tu_turno(self):
        for numero in (4014, 4024):
            for turno in (0, 1):
                with self.subTest(numero, turno=turno):
                    g = mesa(castillos=4)
                    colocar_titanes(g, 0, numero, DEF)
                    al = _aliado_inerte(g, 0, CEM)
                    _oro_inerte(g, 1, CEM)
                    g.state.turno_de = g.state.activo = turno
                    g.state.inactivo = 1 - turno
                    g.desterrar_varias([al], razon="desterrada", controlador=0)
                    g.despachar_destierro_pendientes()
                    self.assertIs(al.zona, DES)
                    self.assertEqual(bool(g.elecciones), turno == 0)

    def test_claves_de_programa_con_nombre_equivocado(self):
        """El motor ignora en silencio una clave que no conoce."""
        raiz = Path(__file__).resolve().parents[1] / "datos"
        for archivo in sorted(raiz.glob("programas*/*.json")):
            texto = archivo.read_text(encoding="utf-8")
            for clave in ('"sino"', '"solo_en_tu_turno"'):
                self.assertNotIn(clave, texto, archivo.name)

    def test_c4223_elige_que_oro_sube(self):
        g = mesa(castillos=5)
        g.state.tp = TP.PONER_ORO
        g.state.jugadores[0].reserva_oro.clear()
        embrion = colocar_titanes(g, 0, 4223, MANO)
        self.assertNotIn(Action.oro(embrion.uid), g.acciones_legales(0))
        a, b = (_oro_inerte(g, 0, Zone.RESERVA_ORO) for _ in range(2))
        self.assertIn(Action.oro(embrion.uid), g.acciones_legales(0))
        g.aplicar(Action.oro(embrion.uid))
        elegir(g, b)
        self.assertEqual((a.zona, b.zona, embrion.zona),
                         (Zone.RESERVA_ORO, MANO, Zone.RESERVA_ORO))

    def test_c4100_conserva_el_permiso_de_guerra_si_destruye_a_quien_lo_da(self):
        """El permiso de Molotok se comprueba al declarar, no tras el coste."""
        g = mesa(41)
        molotok = colocar_titanes(g, 0, 4063, DEF)
        alfa = colocar_titanes(g, 0, 4100, MANO)
        _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.state.tp = TP.GUERRA_TALISMANES
        g.aplicar(Action.jugar(alfa.uid))
        elegir(g, molotok)
        self.assertIs(molotok.zona, CEM)
        responder_titanes(g)
        self.assertIs(alfa.zona, DEF)

    def test_catalogo_titanes_sin_parciales(self):
        for numero in (4096, 4269, 4308):
            d = def_de_titanes(numero)
            g = mesa()
            self.assertIs(g.habilidades[d.id]["completo_carta"], True)


if __name__ == "__main__":
    unittest.main()
