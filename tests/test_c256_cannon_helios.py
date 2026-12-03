"""F4 lote O: #256/#294 Cañón Helios (Arma).

Texto impreso (DB): «El portador gana 2 de Fuerza y Furia. / Cuando entra en
juego, Roba dos cartas. / Cuando el portador ataca, puedes elegir un Aliado
oponente para que lo bloquee. / Puedes Desterrarlo para Anular un Talismán o
prevenir que un Aliado sea afectado por un efecto oponente.»

Decisiones conservadoras (AMB-189/191): la activada de respuesta se usa en el
Paso D (ECL-005, como el resto de anuladores) y su coste es Desterrar la propia
Arma; «prevenir que un Aliado sea afectado» se declara con la ranura
`accion_prevenible` de tipo Aliado (CP-078).

Un test por cláusula (``test_c256_*`` / ``test_c294_*``).
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from plantilla_cartas import (
    Action,
    CardType,
    PlantillaCartas,
    Zone,
    colocar,
    def_de,
    partida,
    relleno,
)
from test_armadura_celestial import (
    acciones_de,
    resolver,
    talisman_fixture,
)
from test_armadura_celestial import (
    montar as _montar_base,
)
from test_paso_d_disparadas import preparar
from test_talismanes_objetivos import def_limpia

from myl.engine import continuas as C
from myl.engine.keywords import KW_FURIA

P0, P1 = 0, 1
CANNON = 256
CANNON_REIMPRESION = 294


def montar(seed):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 4
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    relleno(g, P0, Zone.CASTILLO, 8)
    relleno(g, P1, Zone.CASTILLO, 8)
    return g


def con_portador(g, *, numero=CANNON, jugador=P0):
    portador = colocar(g, jugador, def_limpia(g, CardType.ALIADO).numero,
                       Zone.LINEA_DEFENSA)
    arma = colocar(g, jugador, numero, Zone.LINEA_DEFENSA)
    portador.armas.append(arma.uid)
    g.registrar_habilidades_de(arma)
    return portador, arma


def talisman_destructor(g, dueno, victima):
    """Talismán fixture que Destruye el Aliado ``victima`` (efecto oponente)."""
    from test_buscar_jugar_talismanes import declarar_resolucion, oros, poner

    d = def_limpia(g, CardType.TALISMAN)
    t = poner(g, d, dueno, Zone.MANO)
    declarar_resolucion(g, t, [
        {"v": "destruir", "params": {"carta": {"ref": "carta"}}},
    ], objetivos_declaracion=[{
        "clave": "carta", "clase": "carta", "zonas": ["en_juego"],
        "de": "cualquiera", "filtro": "aliado", "n": 1, "minimo": 1,
    }])
    oros(g, dueno, int(d.coste_oro or 0))
    return t


class CannonHelios256(PlantillaCartas):
    def test_c256_entrada_completa(self):
        e = self.assert_entrada(CANNON, completo_carta=True)
        self.assertEqual(e["texto"], def_de(CANNON).habilidad)
        self.assertEqual(len(e["programa"]), 2)
        self.assertEqual(e["continuas"][0]["ambito"], "portador")
        self.assertEqual(e["activadas"][0]["coste"],
                         {"tipo": "accion", "accion": "desterrar",
                          "fuente": True})

    def test_c256_aura_portador_mas2_fuerza_y_furia(self):
        g = montar(25601)
        portador, _arma = con_portador(g)
        base = g.db.get(portador.def_id).fuerza or 0
        self.assertEqual(g.fuerza_efectiva(portador), base + 2)
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_FURIA)
        # Sin portador el Arma no altera a otros Aliados.
        g2 = montar(25602)
        otro = colocar(g2, P0, def_limpia(g2, CardType.ALIADO).numero,
                       Zone.LINEA_DEFENSA)
        colocar(g2, P0, CANNON, Zone.LINEA_APOYO)
        self.assertEqual(g2.fuerza_efectiva(otro),
                         g2.db.get(otro.def_id).fuerza or 0)
        self.assertFalse(C.keywords_con_auras(g2, otro) & KW_FURIA)

    def test_c256_etb_roba_dos(self):
        g = montar(25603)
        portador = colocar(g, P0, def_limpia(g, CardType.ALIADO).numero,
                           Zone.LINEA_DEFENSA)
        antes = len(g.state.jugadores[P0].mano)
        arma = colocar(g, P0, CANNON, Zone.MANO)
        g.state.generar_oro_virtual(P0, def_de(CANNON).coste_oro or 0)
        g.aplicar(Action.jugar(arma.uid, portador.uid))
        while g.elecciones:
            if g.elecciones[0].tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            else:
                g.aplicar(Action.elegir_cartas(()))
        self.assertEqual(len(g.state.jugadores[P0].mano), antes + 2)

    def test_c256_al_atacar_elige_bloqueador_oponente(self):
        g = _montar_base(25604)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        portador, _arma = con_portador(g)
        bloqueador = colocar(g, P1, def_limpia(g, CardType.ALIADO,
                                               excluir=[portador.def_id]).numero,
                             Zone.LINEA_DEFENSA)
        g.state.registrar_historial(P0, "ataque", inst=portador)
        g.atacantes[:] = [portador.uid]
        g.state.mover(portador, Zone.LINEA_ATAQUE, razon="atacante")
        g.disparar_ataques_lote(g._con_armas([portador]))
        resolver(g, elegir=[bloqueador.uid])
        self.assertEqual(g.bloqueos.get(bloqueador.uid), portador.uid)

    def test_c256_respuesta_anula_un_talisman(self):
        g = preparar(25605, turno_de=P1)
        _portador, arma = con_portador(g)
        t = talisman_fixture(g, P1, 1)
        g.aplicar(Action.jugar(t.uid))
        acts = acciones_de(g, P0, arma.uid)
        self.assertEqual(len(acts), 1)
        self.assertEqual(acts[0].objetivo, 0)          # opción «anular»
        g.aplicar(acts[0])
        resolver(g, declarar=False)
        self.assertIs(arma.zona, Zone.DESTIERRO)
        self.assertEqual([e.tipo for e in g.state.log.events].count(
            "jugada_anulada"), 1)
        self.assertEqual([e for e in g.state.log.events if e.tipo == "robar"], [])

    def test_c256_respuesta_prevenir_que_un_aliado_sea_afectado(self):
        g = preparar(25606, turno_de=P1)
        portador, arma = con_portador(g)
        victima = colocar(g, P0, def_limpia(
            g, CardType.ALIADO, excluir=[portador.def_id]).numero,
            Zone.LINEA_DEFENSA)
        t = talisman_destructor(g, P1, victima)
        g.aplicar(Action.jugar(t.uid))
        g.aplicar(Action.elegir_cartas((victima.uid,)))
        acts = acciones_de(g, P0, arma.uid)
        prevenir = [a for a in acts if a.objetivo == 1]
        self.assertEqual(len(prevenir), 1)             # opción «prevenir»
        g.aplicar(prevenir[0])
        # El objeto protegido se elige en el Paso A de la respuesta, tras
        # cerrar la ventana abierta por la propia respuesta.
        for _ in range(10):
            if not g.elecciones:
                break
            e = g.elecciones[0]
            if e.tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            elif e.tipo.value == "cartas":
                g.aplicar(Action.elegir_cartas((victima.uid,)))
                break
            else:
                g.aplicar(Action.elegir_cartas(tuple(e.candidatos)[:e.maximo]))
        resolver(g, declarar=False)
        self.assertIs(victima.zona, Zone.LINEA_DEFENSA)
        self.assertIs(arma.zona, Zone.DESTIERRO)
        self.assertEqual(len([e for e in g.state.log.events
                              if e.tipo == "accion_prevenida"]), 1)

    def test_c256_la_respuesta_no_se_ofrece_desde_la_mano(self):
        g = preparar(25607, turno_de=P1)
        arma = colocar(g, P0, CANNON, Zone.MANO)
        g.registrar_habilidades_de(arma)
        t = talisman_fixture(g, P1, 1)
        g.aplicar(Action.jugar(t.uid))
        self.assertEqual(acciones_de(g, P0, arma.uid), [])


class CannonHelios294(PlantillaCartas):
    """#294 es reimpresión exacta de #256: mismas cláusulas conectadas."""

    def test_c294_entrada_completa(self):
        e = self.assert_entrada(CANNON_REIMPRESION, completo_carta=True)
        self.assertEqual(e["texto"], def_de(CANNON_REIMPRESION).habilidad)
        self.assertEqual(e["programa"], self.assert_entrada(
            CANNON, completo_carta=True)["programa"])
        self.assertEqual(e["continuas"], self.assert_entrada(
            CANNON, completo_carta=True)["continuas"])
        self.assertEqual(e["activadas"], self.assert_entrada(
            CANNON, completo_carta=True)["activadas"])

    def test_c294_aura_portador_mas2_fuerza_y_furia(self):
        g = montar(29401)
        portador, _arma = con_portador(g, numero=CANNON_REIMPRESION)
        base = g.db.get(portador.def_id).fuerza or 0
        self.assertEqual(g.fuerza_efectiva(portador), base + 2)
        self.assertTrue(C.keywords_con_auras(g, portador) & KW_FURIA)

    def test_c294_etb_roba_dos(self):
        g = montar(29402)
        portador = colocar(g, P0, def_limpia(g, CardType.ALIADO).numero,
                           Zone.LINEA_DEFENSA)
        antes = len(g.state.jugadores[P0].mano)
        arma = colocar(g, P0, CANNON_REIMPRESION, Zone.MANO)
        g.state.generar_oro_virtual(P0, def_de(CANNON_REIMPRESION).coste_oro or 0)
        g.aplicar(Action.jugar(arma.uid, portador.uid))
        while g.elecciones:
            if g.elecciones[0].tipo.value == "respuesta":
                g.aplicar(Action.no_responder())
            else:
                g.aplicar(Action.elegir_cartas(()))
        self.assertEqual(len(g.state.jugadores[P0].mano), antes + 2)

    def test_c294_respuesta_anula_un_talisman(self):
        g = preparar(29403, turno_de=P1)
        _portador, arma = con_portador(g, numero=CANNON_REIMPRESION)
        t = talisman_fixture(g, P1, 1)
        g.aplicar(Action.jugar(t.uid))
        acts = acciones_de(g, P0, arma.uid)
        self.assertEqual(len(acts), 1)
        g.aplicar(acts[0])
        resolver(g, declarar=False)
        self.assertIs(arma.zona, Zone.DESTIERRO)
        self.assertEqual([e.tipo for e in g.state.log.events].count(
            "jugada_anulada"), 1)

    def test_c294_al_atacar_elige_bloqueador_oponente(self):
        e = self.assert_entrada(CANNON_REIMPRESION, completo_carta=True)
        ataque = next(p for p in e["programa"] if p["evento"] == "ataque")
        self.assertEqual(ataque["pasos"][0]["v"], "elegir_bloqueador")


if __name__ == "__main__":
    unittest.main(verbosity=2)
