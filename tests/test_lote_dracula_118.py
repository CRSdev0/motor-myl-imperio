"""Lote 118 de la edicion Dracula: #1026 LADY MINA HARKER.

Clausulas (texto impreso):
1. «Cuando entra o sale del juego, busca una carta en tu Castillo y ponla en tu
   mano».
2. «Cuando ataques con un solo Aliado, puedes nombrar una carta que no sea Oro».
3. «Jugar y/o utilizar habilidades de esa carta cuesta un Oro adicional hasta tu
   proximo turno».
4. «Tu oponente juega con su mano descubierta».

(2) exige un observador de la DECLARACION de ataque (`ataque_declarado`): la
carta que lo declara no es la que ataca, y el evento `ataque` solo oye a los
atacantes. (3) usa el recargo D.NOMBRAR N3 en AMBOS ambitos
(`coste_extra_ambito: "ambos"`). (4) es una continua informativa
(`mano_publica`); el motor no oculta Manos en el estado.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, colocar_dracula, def_de_dracula,
    eventos_dracula, partida_dracula, relleno_dracula, responder_dracula,
)

from myl.engine import CardType  # noqa: E402
from myl.engine import efectos as E  # noqa: E402

P0, P1 = 0, 1
MINA = 1026
MURCIELAGO = 1035        # nombre que se nombra en las pruebas
TALISMAN = 1046          # Sombra Eterea, se renombra para el recargo


def base(seed, *, castillo=6):
    g = partida_dracula(seed)
    g.state.turno = 5
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    for j in (P0, P1):
        relleno_dracula(g, j, Zone.CASTILLO, castillo,
                        excluir=(MINA, MURCIELAGO, TALISMAN))
    return g


def con_mina(g):
    mina = colocar_dracula(g, P0, MINA, Zone.LINEA_DEFENSA)
    g.registrar_habilidades_de(mina)
    return mina


def preparar_ataque(g, n_atacantes=1, atacante=P0):
    """Declara un ataque con ``n_atacantes`` Aliados de ``atacante``."""
    if atacante != P0:
        g.state.turno_de = g.state.activo = atacante
        g.state.inactivo = 1 - atacante
    atacantes = []
    for _ in range(n_atacantes):
        a = relleno_dracula(g, atacante, Zone.LINEA_DEFENSA, 1,
                            excluir=(MINA, MURCIELAGO, TALISMAN))[0]
        a.turno_entrada_juego = g.state.turno - 1
        atacantes.append(a)
    g.state.tp = TP.DECLARAR_ATAQUE
    g._declarar_ataque([a.uid for a in atacantes])
    return atacantes


def carta_renombrada(g, numero):
    t = colocar_dracula(g, P0, TALISMAN, Zone.MANO)
    t.def_id = def_de_dracula(numero).id
    return t


class LadyMinaHarker1007(PlantillaDracula):
    # --- catalogo -----------------------------------------------------
    def test_c1026_entrada_del_catalogo(self):
        e = self.assert_entrada(MINA, completo_carta=True)
        eventos = [p["evento"] for p in e["programa"]]
        self.assertEqual(eventos, ["etb", "salida", "ataque_declarado"])
        ataque = e["programa"][2]
        self.assertEqual(ataque["cuando"],
                         {"jugador": "propio", "n_atacantes": 1})
        self.assertTrue(ataque["opcional"])
        nombrar = ataque["pasos"][0]["params"]
        self.assertEqual((nombrar["coste_extra"],
                          nombrar["coste_extra_ambito"],
                          nombrar["excluir_tipo"],
                          nombrar["duracion"]), (1, "ambos", "oro",
                                                 "proximo_turno_propio"))
        (cont,) = e["continuas"]
        self.assertEqual(cont["efectos"], [{"tipo": "mano_publica"}])

    # --- clausula 1: busca al entrar y al salir ------------------------
    def test_c1026_al_entrar_busca_una_carta_del_castillo(self):
        g = base(117001)
        mina = con_mina(g)
        g._registrar_y_disparar_etb(mina)
        self.assertTrue(g.elecciones)
        responder_dracula(g, elegir=[g.state.jugadores[P0].castillo[-1].uid])
        self.assertEqual(len(g.state.jugadores[P0].mano), 1)
        self.assertEqual(len(g.state.jugadores[P0].castillo), 5)

    def test_c1026_al_salir_busca_una_carta_del_castillo(self):
        g = base(117002)
        mina = con_mina(g)
        antes = len(g.state.jugadores[P0].mano)
        E.destruir(g, P0, carta=mina.uid, a="propio")
        self.assertEqual(mina.zona, Zone.CEMENTERIO)
        self.assertTrue(g.elecciones)
        responder_dracula(g)
        self.assertEqual(len(g.state.jugadores[P0].mano), antes + 1)

    def test_c1026_sin_candidatas_la_busqueda_no_rompe(self):
        g = base(117003, castillo=0)
        mina = con_mina(g)
        g._registrar_y_disparar_etb(mina)
        responder_dracula(g)
        self.assertEqual(g.state.jugadores[P0].mano, [])
        self.assertTrue(eventos_dracula(g, "buscar_resuelto"))

    def test_c1026_puede_no_tomar_carta(self):
        g = base(117004)
        mina = con_mina(g)
        g._registrar_y_disparar_etb(mina)
        responder_dracula(g, vaciar=True)
        self.assertEqual(g.state.jugadores[P0].mano, [])

    # --- clausula 2: observador del ataque con un solo Aliado ----------
    def test_c1026_con_un_solo_atacante_puede_nombrar(self):
        g = base(117010)
        con_mina(g)
        preparar_ataque(g, 1)
        self.assertTrue(g.elecciones)
        responder_dracula(g, opcion="MURCIÉLAGO")
        t = carta_renombrada(g, MURCIELAGO)
        self.assertEqual(g.coste_extra_por_nombre(t, "jugar"), 1)
        self.assertEqual(g.coste_extra_por_nombre(t, "habilidades"), 1)

    def test_c1026_con_dos_atacantes_no_se_ofrece(self):
        g = base(117011)
        con_mina(g)
        preparar_ataque(g, 2)
        self.assertEqual(g.elecciones, [])

    def test_c1026_no_se_ofrece_al_atacar_el_rival(self):
        g = base(117012)
        con_mina(g)                     # Mina la controla P0
        preparar_ataque(g, 1, atacante=P1)
        self.assertEqual(g.elecciones, [])

    def test_c1026_es_opcional(self):
        g = base(117013)
        con_mina(g)
        preparar_ataque(g, 1)
        responder_dracula(g, aceptar=False)
        self.assertEqual(g.elecciones, [])
        t = carta_renombrada(g, MURCIELAGO)
        self.assertEqual(g.coste_extra_por_nombre(t, "jugar"), 0)

    def test_c1026_no_puede_nombrar_un_oro(self):
        g = base(117014)
        con_mina(g)
        preparar_ataque(g, 1)
        e = g.elecciones[0]
        # Tras aceptar el disparo opcional, la eleccion es la lista de nombres.
        g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
        nombres = set(g.elecciones[0].opciones)
        oros = {d.nombre for d in g.db.by_type(CardType.ORO)}
        self.assertTrue(nombres)
        self.assertFalse(nombres & oros)

    def test_c1026_el_recargo_solo_alcanza_a_la_carta_nombrada(self):
        g = base(117015)
        con_mina(g)
        preparar_ataque(g, 1)
        responder_dracula(g, opcion="MURCIÉLAGO")
        nombrada = carta_renombrada(g, MURCIELAGO)
        otra = colocar_dracula(g, P0, TALISMAN, Zone.MANO)
        self.assertEqual(g.coste_extra_por_nombre(nombrada, "jugar"), 1)
        self.assertEqual(g.coste_extra_por_nombre(otra, "jugar"), 0)

    def test_c1026_el_recargo_se_paga_al_jugarla(self):
        g = base(117016)
        con_mina(g)
        preparar_ataque(g, 1)
        responder_dracula(g, opcion="MURCIÉLAGO")
        t = carta_renombrada(g, MURCIELAGO)
        impreso = g.db.get(t.def_id).coste_oro
        self.assertEqual(g.coste_efectivo(t), impreso + 1)

    def test_c1026_el_recargo_caduca_en_tu_proximo_turno(self):
        g = base(117017)
        con_mina(g)
        preparar_ataque(g, 1)
        responder_dracula(g, opcion="MURCIÉLAGO")
        t = carta_renombrada(g, MURCIELAGO)
        g.state.turno += 1               # turno del rival
        self.assertEqual(g.coste_extra_por_nombre(t, "jugar"), 1)
        g.state.turno += 1               # tu proximo turno
        self.assertEqual(g.coste_extra_por_nombre(t, "jugar"), 0)

    # --- clausula 4: mano descubierta ----------------------------------
    def test_c1026_el_oponente_juega_con_la_mano_descubierta(self):
        g = base(117020)
        con_mina(g)
        self.assertTrue(g.mano_publica_de(P1))
        self.assertFalse(g.mano_publica_de(P0))

    def test_c1026_al_salir_deja_de_estar_descubierta(self):
        g = base(117021)
        mina = con_mina(g)
        E.destruir(g, P0, carta=mina.uid, a="propio")
        responder_dracula(g)
        self.assertFalse(g.mano_publica_de(P1))


if __name__ == "__main__":
    unittest.main()
