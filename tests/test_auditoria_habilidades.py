"""Auditoria de perdida de habilidades, protecciones, continuas y zonas.

Cartas ficticias SOLO dentro de estas pruebas: se inyectan declaraciones en
`continuas_declaradas`/`restricciones_declaradas` sobre instancias reales como
soporte. No se anade nada al catalogo.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    PlantillaCartas, Zone, colocar, partida,
)
from myl.engine import continuas as C, efectos as E  # noqa: E402


def silencio_oponentes(g, host):
    g.continuas_declaradas[host.def_id] = [C._Declaracion(
        clave=f"fict:silencia:{host.uid}",
        texto="Los Aliados oponentes pierden su habilidad",
        ambito="aliados_oponentes",
        efectos=[{"tipo": "silencia"}],
        condiciones=[],
    )]


def silencio_oponentes_todas_zonas(g, host, filtro=None):
    """Continua ficticia: silencia por TIPO en todas las Zonas, sin nombres."""
    g.continuas_declaradas[host.def_id] = [C._Declaracion(
        clave=f"fict:silencia_zonas:{host.uid}",
        texto="Los Aliados oponentes en todas las Zonas pierden su habilidad",
        ambito="aliados_oponentes",
        zonas_alcance=("todas",),
        filtro=dict(filtro or {"tipo": "aliado"}),
        efectos=[{"tipo": "silencia"}],
        condiciones=[],
    )]


def silencio_portador(g, arma):
    """Anade al Arma una continua ficticia: silencia al portador y le da +2.

    Se ANADE a las continuas impresas del Arma (no se sustituyen), de modo que
    la prueba tambien cubre que un efecto independiente sigue funcionando.
    """
    actuales = list(g.continuas_declaradas.get(arma.def_id, ()))
    actuales.append(C._Declaracion(
        clave=f"fict:portador_sin_habilidad:{arma.uid}",
        texto="El portador pierde su habilidad y gana 2 de Fuerza",
        ambito="portador",
        efectos=[{"tipo": "silencia"}, {"tipo": "fuerza", "valor": 2}],
        condiciones=[],
        requiere_tipo="arma",
    ))
    g.continuas_declaradas[arma.def_id] = actuales


class PerdidaDeHabilidades(PlantillaCartas):
    def _mesa(self, seed):
        g = partida(seed)
        aliado = colocar(g, 0, 158, Zone.LINEA_DEFENSA)
        abu = colocar(g, 0, 224, Zone.LINEA_APOYO)      # proteccion real
        host = colocar(g, 1, 300, Zone.LINEA_DEFENSA)   # fuente ficticia
        silencio_oponentes(g, host)
        return g, aliado, abu, host

    # 1. Proteccion en juego vs silencio instantaneo y continuo.
    def test_proteccion_en_juego_bloquea_los_dos_tipos_de_silencio(self):
        g, aliado, abu, host = self._mesa(9601)
        self.assertFalse(C.silenciada(g, aliado))
        # Un segundo Aliado, que entra despues, tambien queda protegido.
        aliado2 = colocar(g, 0, 158, Zone.LINEA_ATAQUE)
        self.assertFalse(C.silenciada(g, aliado2))
        E.perder_habilidad(g, 1, carta=aliado.uid, duracion="turno", fuente=host)
        self.assertFalse(C.silenciada(g, aliado))
        E.perder_habilidad(g, 1, carta=aliado2.uid, duracion="turno",
                           fuente=host)
        self.assertFalse(C.silenciada(g, aliado2))

    # 1b. Fuera del juego la proteccion general no alcanza.
    def test_proteccion_general_no_alcanza_zonas_fuera_del_juego(self):
        g, aliado, abu, host = self._mesa(9602)
        for zona in (Zone.CEMENTERIO, Zone.DESTIERRO, Zone.MANO,
                     Zone.CASTILLO):
            copia = colocar(g, 0, 158, zona)
            E.perder_habilidad(g, 1, carta=copia.uid, duracion="turno",
                               fuente=host)
            self.assertTrue(C.silenciada(g, copia), zona.name)

    # 2/3. Prioridad: la proteccion gana en cualquier orden y se reevalua.
    def test_prioridad_continua_no_depende_del_orden(self):
        # Silenciador ya en juego y proteccion despues.
        g = partida(9603)
        aliado = colocar(g, 0, 158, Zone.LINEA_DEFENSA)
        host = colocar(g, 1, 300, Zone.LINEA_DEFENSA)
        silencio_oponentes(g, host)
        self.assertTrue(C.silenciada(g, aliado))
        abu = colocar(g, 0, 224, Zone.LINEA_APOYO)
        self.assertFalse(C.silenciada(g, aliado))
        # La proteccion sale del juego: vuelve el silencio.
        g.state.mover(abu, Zone.CEMENTERIO, razon="test")
        self.assertTrue(C.silenciada(g, aliado))
        # Vuelve a entrar: protege otra vez.
        g.state.mover(abu, Zone.LINEA_APOYO, razon="test")
        self.assertFalse(C.silenciada(g, aliado))

    def test_la_proteccion_cae_si_su_fuente_pierde_la_habilidad(self):
        g, aliado, abu, host = self._mesa(9604)
        self.assertFalse(C.silenciada(g, aliado))
        E.perder_habilidad(g, 1, carta=abu.uid, duracion="turno", fuente=host)
        self.assertTrue(C.silenciada(g, aliado))
        # Una fuente silenciada ya no protege: el verbo vuelve a alcanzar al
        # Aliado en lugar de omitirlo.
        self.assertEqual(
            E.perder_habilidad(g, 1, carta=aliado.uid, duracion="turno",
                               fuente=host),
            [aliado.uid],
        )
        # Al recuperar la habilidad (expira el efecto), la proteccion vuelve.
        g.state.expirar_efectos_fin_turno()
        self.assertFalse(C.silenciada(g, aliado))

    # 4. Arma que silencia al portador.
    def test_arma_que_silencia_al_portador_es_bloqueada_y_sigue_portada(self):
        g, aliado, abu, host = self._mesa(9605)
        arma = colocar(g, 0, 187, Zone.LINEA_DEFENSA)   # Arma (host ficticio)
        arma.controller = 0
        aliado.armas.append(arma.uid)
        fuerza_antes = g.fuerza_efectiva(aliado)
        silencio_portador(g, arma)
        self.assertFalse(C.silenciada(g, aliado))
        self.assertIn(arma.uid, aliado.armas)
        # El efecto independiente (+2) del Arma sigue funcionando.
        self.assertEqual(g.fuerza_efectiva(aliado), fuerza_antes + 2)
        g.state.mover(abu, Zone.CEMENTERIO, razon="test")
        self.assertTrue(C.silenciada(g, aliado))
        self.assertIn(arma.uid, aliado.armas)
        # Sin Abu se pierde su +1, pero los DOS +2 del Arma (impreso y el
        # ficticio independiente) siguen aplicandose.
        self.assertEqual(g.fuerza_efectiva(aliado), fuerza_antes + 1)

    # 5. Cambio de zona e identidad: el silencio de una copia no sigue.
    def test_cambio_de_zona_no_arrastra_el_silencio(self):
        g, aliado, abu, host = self._mesa(9606)
        en_cem = colocar(g, 0, 158, Zone.CEMENTERIO)
        E.perder_habilidad(g, 1, carta=en_cem.uid, duracion="turno",
                           fuente=host)
        self.assertTrue(C.silenciada(g, en_cem))
        g.state.mover(en_cem, Zone.LINEA_DEFENSA, razon="test")
        self.assertFalse(C.silenciada(g, en_cem))

    # 6B/C. Entrar o convertirse sin habilidad no es "perder": la proteccion
    # no lo impide.
    def test_convertir_sin_habilidad_no_lo_bloquea_la_proteccion(self):
        g, aliado, abu, host = self._mesa(9607)
        E.convertir(g, 0, carta=aliado.uid, a="aliado", sin_habilidad=True)
        definicion = g.state.definicion_efectiva(aliado)
        self.assertFalse(bool(definicion.habilidad))
        # MD-PA F07: la conversion ?sin habilidad? deja la carta sin caja
        # propia; ``silenciada`` refleja esa caracteristica aunque la
        # proteccion haya omitido el efecto de perdida.
        self.assertTrue(C.silenciada(g, aliado))

    # 6B. ENTRAR sin habilidad no queda bloqueado por la proteccion (A != B).
    def test_entrada_expresa_sin_habilidad_no_la_bloquea_la_proteccion(self):
        g = partida(9609)
        abu = colocar(g, 0, 224, Zone.LINEA_APOYO)     # proteccion real activa
        entrante = colocar(g, 0, 158, Zone.MANO)
        E.poner_en_juego(
            g, 0, carta=entrante.uid, desde="mano",
            conversion={"a": "aliado", "sin_habilidad": True},
        )
        self.assertTrue(entrante.zona.en_juego)
        self.assertTrue(C.protegida(g, entrante))      # la proteccion si existe
        self.assertTrue(C.silenciada(g, entrante))     # sin caja propia; no es perdida (A)
        self.assertFalse(bool(g.state.definicion_efectiva(entrante).habilidad))
        # La entrada sin habilidad (B) es independiente: retirar la proteccion
        # no le devuelve la habilidad.
        g.state.mover(abu, Zone.CEMENTERIO, razon="test")
        self.assertFalse(C.protegida(g, entrante))
        self.assertFalse(bool(g.state.definicion_efectiva(entrante).habilidad))

    # 2C. El parser de JSON (`continuas.zonas`) alimenta el mismo mecanismo.
    def test_parser_de_continuas_lee_zonas_y_ambito_por_tipo(self):
        from myl.engine.game import _declaraciones_continuas

        decls = _declaraciones_continuas({"continuas": [{
            "clave": "fict:parser_zonas",
            "texto": "Los Aliados oponentes en todas las Zonas pierden su habilidad",
            "ambito": "cartas_oponentes",
            "zonas": ["Todas"],
            "filtro": {"tipo": "aliado"},
            "efectos": [{"tipo": "silencia"}],
            "condiciones": [],
        }]})
        self.assertEqual(decls[0].zonas_alcance, ("todas",))
        g = partida(9615)
        host = colocar(g, 0, 300, Zone.LINEA_DEFENSA)
        g.continuas_declaradas[host.def_id] = decls
        self.assertTrue(C.silenciada(g, colocar(g, 1, 158, Zone.CEMENTERIO)))
        self.assertFalse(C.silenciada(g, colocar(g, 1, 212, Zone.RESERVA_ORO)))

    # 2B/2C. Una lista de zonas concreta se respeta: solo el Cementerio.
    def test_parser_de_continuas_respeta_una_zona_concreta(self):
        from myl.engine.game import _declaraciones_continuas

        decls = _declaraciones_continuas({"continuas": [{
            "clave": "fict:parser_cementerio",
            "texto": "Los Aliados oponentes en el Cementerio pierden su habilidad",
            "ambito": "cartas_oponentes",
            "zonas": ["Cementerio"],
            "filtro": {"tipo": "aliado"},
            "efectos": [{"tipo": "silencia"}],
            "condiciones": [],
        }]})
        self.assertEqual(decls[0].zonas_alcance, (Zone.CEMENTERIO,))
        g = partida(9616)
        host = colocar(g, 0, 300, Zone.LINEA_DEFENSA)
        g.continuas_declaradas[host.def_id] = decls
        self.assertTrue(C.silenciada(g, colocar(g, 1, 158, Zone.CEMENTERIO)))
        self.assertFalse(C.silenciada(g, colocar(g, 1, 158, Zone.MANO)))
        self.assertFalse(C.silenciada(g, colocar(g, 1, 158, Zone.DESTIERRO)))

    # 2C. Silencio continuo por TIPO en TODAS las zonas, sin nombrar cartas.
    def test_silencio_continuo_por_tipo_alcanza_todas_las_zonas(self):
        g = partida(9610)
        host = colocar(g, 0, 300, Zone.LINEA_DEFENSA)  # fuente ficticia
        silencio_oponentes_todas_zonas(g, host)
        silenciadas = {
            zona: colocar(g, 1, 158, zona)
            for zona in (Zone.LINEA_DEFENSA, Zone.CEMENTERIO, Zone.DESTIERRO,
                         Zone.MANO, Zone.CASTILLO)
        }
        for zona, carta in silenciadas.items():
            self.assertTrue(C.silenciada(g, carta), zona.name)
        # Cambiar de zona no la libra: la continua rige en todas las zonas.
        g.state.mover(silenciadas[Zone.CEMENTERIO], Zone.LINEA_ATAQUE,
                      razon="test")
        self.assertTrue(C.silenciada(g, silenciadas[Zone.CEMENTERIO]))
        # El filtro es por tipo: no alcanza Oros ni Totems ni Aliados propios.
        self.assertFalse(C.silenciada(g, colocar(g, 1, 212, Zone.RESERVA_ORO)))
        self.assertFalse(C.silenciada(g, colocar(g, 1, 64, Zone.LINEA_APOYO)))
        self.assertFalse(C.silenciada(g, colocar(g, 0, 158, Zone.LINEA_DEFENSA)))

    # 2C + 1. La proteccion general sigue siendo solo para Aliados EN JUEGO.
    def test_silencio_multizona_respeta_la_proteccion_solo_en_juego(self):
        g = partida(9611)
        host = colocar(g, 0, 300, Zone.LINEA_DEFENSA)
        silencio_oponentes_todas_zonas(g, host)
        colocar(g, 1, 224, Zone.LINEA_APOYO)           # Abu Simbel
        en_juego = colocar(g, 1, 158, Zone.LINEA_DEFENSA)
        en_cem = colocar(g, 1, 158, Zone.CEMENTERIO)
        self.assertFalse(C.silenciada(g, en_juego))
        self.assertTrue(C.silenciada(g, en_cem))

    # 1 + 2C. La autoproteccion "en cualquier Zona" si vale fuera del juego.
    def test_autoproteccion_multizona_se_respeta_fuera_del_juego(self):
        g = partida(9612)
        host = colocar(g, 0, 300, Zone.LINEA_DEFENSA)
        silencio_oponentes_todas_zonas(g, host)
        for zona in (Zone.LINEA_DEFENSA, Zone.CEMENTERIO, Zone.MANO):
            abraham = colocar(g, 1, 89, zona)          # "en ninguna Zona"
            self.assertFalse(C.silenciada(g, abraham), zona.name)
        # Un Aliado oponente normal en esa misma zona si pierde la habilidad.
        self.assertTrue(C.silenciada(g, colocar(g, 1, 158, Zone.CEMENTERIO)))

    # 2C. El filtro es el tipo declarado, no una lista de nombres: el mismo
    # mecanismo silencia Totems si el texto dice Totems.
    def test_silencio_multizona_filtra_por_el_tipo_declarado(self):
        g = partida(9613)
        host = colocar(g, 0, 300, Zone.LINEA_DEFENSA)
        g.continuas_declaradas[host.def_id] = [C._Declaracion(
            clave=f"fict:totems_zonas:{host.uid}",
            texto="Los Totems oponentes en todas las Zonas pierden su habilidad",
            ambito="cartas_oponentes", zonas_alcance=("todas",),
            filtro={"tipo": "totem"}, efectos=[{"tipo": "silencia"}],
            condiciones=[],
        )]
        for zona in (Zone.LINEA_APOYO, Zone.CEMENTERIO, Zone.MANO):
            self.assertTrue(C.silenciada(g, colocar(g, 1, 110, zona)), zona.name)
        self.assertFalse(C.silenciada(g, colocar(g, 1, 158, Zone.LINEA_DEFENSA)))

    # 3/9. La continua multizona se reevalua al salir o perder la habilidad la
    # fuente, sin reiniciar turno ni refrescar nada a mano.
    def test_silencio_multizona_se_reevalua_con_la_fuente(self):
        g = partida(9614)
        host = colocar(g, 0, 300, Zone.LINEA_DEFENSA)
        silencio_oponentes_todas_zonas(g, host)
        en_cem = colocar(g, 1, 158, Zone.CEMENTERIO)
        self.assertTrue(C.silenciada(g, en_cem))
        E.perder_habilidad(g, 1, carta=host.uid, duracion="turno")
        self.assertTrue(C.silenciada(g, host))
        self.assertFalse(C.silenciada(g, en_cem))
        # Si la fuente sale del juego tampoco silencia (se reevalua sola).
        g.state.mover(host, Zone.CEMENTERIO, razon="test")
        self.assertFalse(C.silenciada(g, en_cem))

    # 8. Perder habilidad (A) y no poder utilizarla (B) son distintos.
    def test_restriccion_de_uso_no_es_perdida_de_habilidad(self):
        g, aliado, abu, host = self._mesa(9608)
        libro = colocar(g, 0, 45, Zone.RESERVA_ORO)     # veto de uso
        en_cem = colocar(g, 0, 89, Zone.CEMENTERIO)     # Abraham: se protege
        # Conserva la habilidad (A no ocurre), pero el veto B sigue vigente.
        self.assertTrue(C.protegida(g, en_cem))
        self.assertFalse(C.silenciada(g, en_cem))
        self.assertIsNotNone(g.prohibicion_activar_desde_zona(
            0, Zone.CEMENTERIO))
        self.assertFalse(C.silenciada(g, en_cem))
        # Al cesar B, la habilidad sigue presente y vuelve a estar disponible.
        g.state.mover(libro, Zone.CEMENTERIO, razon="test")
        self.assertIsNone(g.prohibicion_activar_desde_zona(0, Zone.CEMENTERIO))
        self.assertFalse(C.silenciada(g, en_cem))


if __name__ == "__main__":
    unittest.main()
