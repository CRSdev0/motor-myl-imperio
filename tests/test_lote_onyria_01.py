"""Lote 01 de Onyria (F0): reimpresiones exactas, 8 disenos.

* 3322 Invocar Anfibios (Vigilantes #195)
* 3306 Hem Hem Real (Vigilantes #223)
* 3294 Santa Diestra (Vigilantes #211)
* 3301 Guitarra Morisca (Vigilantes #218)
* 3278 Nanna (Dracula #1172)
* 3309 Hidromiel (Vigilantes #226)
* 3383 Dragon Dorado (Libertadores #2246)
* 3297 Carro de Sol (Vigilantes #214)

Los programas se reutilizan de la entrada ya probada de la edicion de origen;
aqui se comprueba que la copia carga y resuelve sus clausulas con el catalogo
de Onyria.
"""
from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from myl.engine import Action, Zone  # noqa: E402
from myl.engine.cards import keywords_efectivas  # noqa: E402
from myl.engine.keywords import (  # noqa: E402
    KW_FURIA, KW_INDESTRUCTIBLE,
)
from myl.engine.timing import TP  # noqa: E402
from plantilla_onyria import (  # noqa: E402
    activar_onyria, colocar_onyria, def_de_onyria, entrada_de_onyria,
    eventos_onyria, partida_onyria, poner_oro_onyria, responder_onyria,
)

P0, P1 = 0, 1
ALIADO = 3265  # Aliado Dragon 2/2 inerte de relleno


def _oro(g, jugador, n):
    for _ in range(n):
        g.state.oro_de_prueba(jugador)


def _activo(g, jugador):
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


class LoteOnyria01(unittest.TestCase):
    # ------------------------------------------------------------ 3322
    def test_c3322_cancela_habilidad_de_otra_carta(self):
        # El coste Mostrar es condición A; Mano vacía es admisible.
        # La mano de la otra persona no se muestra.
        from myl.engine.marcos import MarcoJugada
        for jugador in (P0, P1):
            for llena in (False, True):
                with self.subTest(jugador=jugador, llena=llena):
                    rival = 1 - jugador
                    g = partida_onyria(1)
                    g.modo_ventana_respuesta = "siempre"
                    hem = colocar_onyria(g, rival, 3306, Zone.RESERVA_ORO)
                    objetivo = colocar_onyria(g, rival, ALIADO, Zone.LINEA_DEFENSA)
                    anfibios = colocar_onyria(g, jugador, 3322, Zone.MANO)
                    propia = colocar_onyria(g, jugador, ALIADO, Zone.MANO) if llena else None
                    ajena = colocar_onyria(g, rival, ALIADO, Zone.MANO)
                    _oro(g, jugador, 1)
                    _activo(g, rival)
                    acts = [a for a in g.acciones_legales(rival) if a.uid == hem.uid]
                    self.assertTrue(acts)
                    g.aplicar(acts[0])
                    respuestas = [a for a in g.acciones_legales(jugador)
                                  if a.uid == anfibios.uid]
                    self.assertTrue(respuestas)
                    g.aplicar(respuestas[0])
                    # Antes de resolver o cancelar la jugada, la Mano ya se
                    # mostró una vez y sólo si había cartas aparte de la fuente.
                    self.assertTrue(g.elecciones)
                    e = g.elecciones[0]
                    self.assertEqual(e.tipo.value, "respuesta")
                    marco = g._marco_por_id(e.marco)
                    self.assertIsInstance(marco, MarcoJugada)
                    self.assertEqual(marco.uid, anfibios.uid)
                    mostradas = [e.datos["uid"] for e in eventos_onyria(g, "mostrar_carta")
                                 if e.datos.get("motivo") == "anfibios_mano"]
                    self.assertEqual(mostradas, [propia.uid] if propia else [])
                    self.assertNotIn(ajena.uid, mostradas)
                    self.assertFalse(eventos_onyria(g, "habilidad_cancelada"))
                    responder_onyria(g)
                    self.assertIs(anfibios.zona, Zone.CEMENTERIO)
                    self.assertEqual(len(eventos_onyria(g, "habilidad_cancelada")), 1)
                    self.assertEqual([e.datos["uid"] for e in eventos_onyria(g, "mostrar_carta")
                                      if e.datos.get("motivo") == "anfibios_mano"], mostradas)
                    self.assertFalse(eventos_onyria(g, "mostrar_resuelto"))

    def test_c3322_estructura_cancela_zonas_cualquiera(self):
        r = entrada_de_onyria(3322)["resolucion_talisman"]
        self.assertEqual(r["respuesta"], {"categoria": "cancelar"})
        self.assertEqual(r["objetivos_declaracion"][0]["clase"],
                         "habilidad_en_curso")
        self.assertEqual(r["objetivos_declaracion"][0]["zonas_fuente"],
                         "cualquiera")
        # Mostrar no es parte del programa E; el test anterior verifica A.
        self.assertEqual([p["v"] for p in r["programa"]], ["cancelar"])

    # ------------------------------------------------------------ 3306
    def test_c3306_un_aliado_no_hace_dano_de_combate(self):
        g = partida_onyria(1)
        hem = colocar_onyria(g, P0, 3306, Zone.RESERVA_ORO)
        aliado = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        activar_onyria(g, hem, 0, aliado.uid)
        self.assertTrue(any(
            e.clave == "dano_combate" and e.datos.get("modo") == "anula"
            for e in aliado.efectos_temporales))

    def test_c3306_subir_para_robar_dos_y_dar_dos(self):
        g = partida_onyria(1)
        hem = colocar_onyria(g, P0, 3306, Zone.RESERVA_ORO)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        for _ in range(3):
            colocar_onyria(g, P0, ALIADO, Zone.CASTILLO)
        base = g.fuerza_efectiva(aliado)
        activar_onyria(g, hem, 1, aliado.uid)
        self.assertIs(hem.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.MANO)), 3)
        self.assertEqual(g.fuerza_efectiva(aliado), base + 2)

    # ------------------------------------------------------------ 3294
    def test_c3294_anula_jugada_sin_pagar_su_coste(self):
        e = entrada_de_onyria(3294)
        act = e["activadas"][0]
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "desterrar",
                          "fuente": True})
        self.assertEqual(act["respuesta"],
                         {"categoria": "anular", "sin_pagar_coste": True})
        self.assertEqual(act["programa"], [{"v": "anular"}])

    def test_c3294_sin_jugada_gratuita_no_se_ofrece(self):
        g = partida_onyria(1)
        santa = colocar_onyria(g, P0, 3294, Zone.RESERVA_ORO)
        acts = [a for a in g.acciones_legales(P0) if a.uid == santa.uid]
        self.assertEqual(acts, [])

    # ------------------------------------------------------------ 3301
    def test_c3301_destruir_para_suprimir_todo_el_dano(self):
        g = partida_onyria(1)
        guitarra = colocar_onyria(g, P0, 3301, Zone.RESERVA_ORO)
        activar_onyria(g, guitarra, 0)
        self.assertIs(guitarra.zona, Zone.CEMENTERIO)
        self.assertTrue(g.state.jugadores[P0].supresiones_dano)

    def test_c3301_desterrar_del_cementerio_baraja_tres(self):
        g = partida_onyria(1)
        guitarra = colocar_onyria(g, P0, 3301, Zone.CEMENTERIO)
        cartas = [colocar_onyria(g, P0, ALIADO, Zone.CEMENTERIO)
                  for _ in range(4)]
        activar_onyria(g, guitarra, 1, *[c.uid for c in cartas[:3]])
        self.assertIs(guitarra.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CEMENTERIO)), 1)
        self.assertEqual(len(g.state.jugadores[P0].zona(Zone.CASTILLO)), 3)

    # ------------------------------------------------------------ 3278
    def test_c3278_unica_y_desterrarse_para_anular_talisman(self):
        e = entrada_de_onyria(3278)
        self.assertTrue(def_de_onyria(3278).es_unica)
        act = e["activadas"][0]
        self.assertEqual(act["coste"],
                         {"tipo": "accion", "accion": "desterrar",
                          "fuente": True})
        self.assertEqual(act["respuesta"],
                         {"categoria": "anular", "filtro": "talisman"})
        self.assertEqual(act["objetivos_declaracion"][0]["clase"],
                         "jugada_en_curso")
        self.assertEqual(act["objetivos_declaracion"][0]["de"], "rival")
        self.assertEqual(act["objetivos_declaracion"][0]["filtro"],
                         "talisman")

    # ------------------------------------------------------------ 3309
    def test_c3309_etb_baraja_tres_de_un_cementerio_y_roba_dos(self):
        # Seleccionar el cementerio y hasta tres cartas ANTES de D.
        from myl.engine.marcos import MarcoHabilidad
        for jugador in (P0, P1):
            for elegir_rival in (False, True):
                with self.subTest(jugador=jugador, rival=elegir_rival):
                    rival = 1 - jugador
                    g = partida_onyria(1)
                    g.modo_ventana_respuesta = "siempre"
                    hidromiel = colocar_onyria(g, jugador, 3309, Zone.MANO)
                    cem = {j: [colocar_onyria(g, j, ALIADO, Zone.CEMENTERIO)
                               for _ in range(4)] for j in (jugador, rival)}
                    for j in (jugador, rival):
                        for _ in range(4):
                            colocar_onyria(g, j, ALIADO, Zone.CASTILLO)
                    escogido = rival if elegir_rival else jugador
                    modo = "cementerio_rival" if elegir_rival else "cementerio_propio"
                    objetivos = tuple(c.uid for c in cem[escogido][:3])
                    poner_oro_onyria(g, hidromiel)
                    encontrado = False
                    for _ in range(40):
                        self.assertTrue(g.elecciones)
                        e = g.elecciones[0]
                        if e.tipo.value == "respuesta":
                            marco = g._marco_por_id(e.marco)
                            if isinstance(marco, MarcoHabilidad) and marco.fuente == hidromiel.uid:
                                self.assertEqual({q["uid"] for q in marco.objetivos}, set(objetivos))
                                self.assertTrue(all(c.zona is Zone.CEMENTERIO for c in cem[escogido]))
                                self.assertEqual(len(g.state.jugadores[jugador].mano), 0)
                                encontrado = True
                                break
                            g.aplicar(Action.no_responder())
                        elif e.tipo.value == "opcion":
                            self.assertIn(modo, e.opciones)
                            g.aplicar(Action.elegir_opcion(modo))
                        elif e.parametro in ("declaracion_disparadores", "declaracion_salida"):
                            g.aplicar(Action.elegir_cartas(tuple(e.candidatos)))
                        elif e.tipo.value == "cartas":
                            self.assertTrue(set(objetivos) <= set(e.candidatos))
                            self.assertFalse(set(c.uid for c in cem[1-escogido]) & set(e.candidatos))
                            g.aplicar(Action.elegir_cartas(objetivos))
                        else:
                            self.fail(f"selector inesperado {e.tipo}")
                    self.assertTrue(encontrado, "no llegó a D de Hidromiel")
                    responder_onyria(g)
                    self.assertIs(hidromiel.zona, Zone.RESERVA_ORO)
                    self.assertEqual(len(g.state.jugadores[escogido].cementerio), 1)
                    self.assertEqual(len(g.state.jugadores[1-escogido].cementerio), 4)
                    self.assertEqual(len(g.state.jugadores[jugador].mano), 2)
                    self.assertTrue(all(c.zona in (Zone.CASTILLO, Zone.MANO) for c in cem[escogido][:3]))
                    self.assertIs(cem[escogido][3].zona, Zone.CEMENTERIO)

    def test_c3309_estructura_etb(self):
        entrada = entrada_de_onyria(3309)["programa"][0]
        modos = entrada["modos_declaracion"]
        self.assertEqual([m["id"] for m in modos], ["cementerio_propio", "cementerio_rival"])
        for m in modos:
            ranura, = m["objetivos_declaracion"]
            self.assertEqual(ranura["zonas"], ["cementerio"])
            self.assertEqual(ranura["de"], m["id"].removeprefix("cementerio_"))
            self.assertEqual((ranura["n"], ranura["minimo"]), (3, 0))
            self.assertEqual(ranura["movimiento_cementerio"], "barajar")
            self.assertEqual(m["pasos"][0], {"v": "barajar", "params": {"carta": {"ref": ranura["clave"]}}})
            self.assertEqual(m["pasos"][1], {"v": "robar", "params": {"n": 2}})

    # ------------------------------------------------------------ 3383
    def test_c3383_unica_destierro_y_baraja_tantas_como_coste(self):
        e = entrada_de_onyria(3383)
        self.assertTrue(def_de_onyria(3383).es_unica)
        self.assertEqual(e["destino_final"], "destierro")
        self.assertEqual(e["resolucion_talisman"]["respuesta"],
                         {"categoria": "anular"})
        r = e["resolucion_talisman"]
        self.assertTrue(r["destierro_al_declarar"])
        self.assertEqual(r["objetivos_declaracion"][0]["clase"], "jugada_en_curso")
        anula, baraja = r["programa"]
        self.assertEqual(anula["v"], "anular")
        self.assertEqual(anula["params"]["carta"], {"ref": "carta"})
        self.assertEqual(baraja["v"], "barajar")
        self.assertEqual(baraja["params"]["n"],
                         {"tipo": "coste_carta_anulada", "objetivo": "carta"})
        self.assertEqual(baraja["ligado_a_anulacion"], "carta")
        self.assertEqual((baraja["params"]["objetivo"], baraja["params"]["de"]),
                         ("mano", "propio"))

    def test_c3383_anula_antes_de_barajar_coste_real_ambos_asientos(self):
        # Texto nominal: Anula una carta; luego Baraja tantas cartas propias
        # como coste de la anulada. El pago/cantidad NO depende del coste de Dragón.
        self.assertEqual(def_de_onyria(ALIADO).coste_oro, 2)
        for jugador in (P0, P1):
            for modo in ("anular", "declinar", "inmune"):
                with self.subTest(jugador=jugador, modo=modo):
                    g=partida_onyria(1); _activo(g,jugador)
                    g.modo_ventana_respuesta="siempre"
                    rival=1-jugador
                    n=3028 if modo=="inmune" else ALIADO
                    t=colocar_onyria(g,jugador,n,Zone.MANO)
                    d=colocar_onyria(g,rival,3383,Zone.MANO)
                    hs=[colocar_onyria(g,rival,ALIADO,Zone.MANO) for _ in range(3)]
                    for k in (jugador,rival):
                        for _ in range(12):
                            colocar_onyria(g,k,3306,Zone.CASTILLO)
                        for _ in range(6):
                            colocar_onyria(g,k,3306,Zone.RESERVA_ORO)
                    # Inmune Cuervo: la propia jugada sigue legal, pero no su respuesta.
                    g.aplicar(Action.jugar(t.uid))
                    m=g.en_curso[-1]
                    self.assertEqual(getattr(m,"uid",None),t.uid)
                    legal=[a for a in g.acciones_legales(rival)
                           if a.tipo.name=="JUGAR_CARTA" and a.uid==d.uid]
                    if modo=="inmune":
                        self.assertFalse(legal)
                        self.assertIs(d.zona,Zone.MANO)
                        self.assertTrue(all(c.zona is Zone.MANO for c in hs))
                        continue
                    self.assertTrue(legal)
                    if modo=="declinar":
                        g.aplicar(Action.no_responder())
                        responder_onyria(g)
                        self.assertIs(t.zona,Zone.LINEA_DEFENSA)
                        self.assertIs(d.zona,Zone.MANO)
                        self.assertTrue(all(c.zona is Zone.MANO for c in hs))
                        continue
                    g.aplicar(legal[0])
                    self.assertIs(d.zona,Zone.DESTIERRO)
                    self.assertTrue(all(c.zona is Zone.MANO for c in hs))
                    while g.elecciones and g.elecciones[0].tipo.name=="RESPUESTA":
                        g.aplicar(Action.no_responder())
                    self.assertTrue(m.anulada)
                    self.assertTrue(g.elecciones)
                    e=g.elecciones[0]
                    self.assertEqual((e.jugador,e.minimo,e.maximo),(rival,2,2))
                    responder_onyria(g,elegir=[hs[0].uid,hs[1].uid])
                    self.assertIs(t.zona,Zone.CEMENTERIO)
                    self.assertIs(hs[0].zona,Zone.CASTILLO)
                    self.assertIs(hs[1].zona,Zone.CASTILLO)
                    self.assertIs(hs[2].zona,Zone.MANO)

    # ------------------------------------------------------------ 3297
    def test_c3297_aliado_coste_2_gana_furia(self):
        g = partida_onyria(1)
        carro = colocar_onyria(g, P0, 3297, Zone.RESERVA_ORO)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        activar_onyria(g, carro, 0, aliado.uid)
        self.assertTrue(keywords_efectivas(aliado) & KW_FURIA)

    def test_c3297_aliado_coste_2_gana_indestructible(self):
        g = partida_onyria(1)
        carro = colocar_onyria(g, P0, 3297, Zone.RESERVA_ORO)
        aliado = colocar_onyria(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        activar_onyria(g, carro, 1, aliado.uid)
        self.assertTrue(keywords_efectivas(aliado) & KW_INDESTRUCTIBLE)
        self.assertFalse(keywords_efectivas(aliado) & KW_FURIA)

    def test_c3297_desterrarlo_para_desterrar_coste_2(self):
        g = partida_onyria(1)
        carro = colocar_onyria(g, P0, 3297, Zone.RESERVA_ORO)
        objetivo = colocar_onyria(g, P1, ALIADO, Zone.LINEA_DEFENSA)
        activar_onyria(g, carro, 3, objetivo.uid)
        self.assertIs(carro.zona, Zone.DESTIERRO)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)


if __name__ == "__main__":
    unittest.main()
