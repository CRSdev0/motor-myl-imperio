"""Lote 108 de la edicion Dracula: #1068 MINA MURRAY.

Clausulas:
1. No puedes controlar mas copias (limite de ENTRADA).
2. Al entrar o salir, un Aliado o Totem de cualquier controlador gana Indestructible o
   Indesterrable mientras siga en juego.
3. El dano directo de tus Totems aumenta en 2 (aura continua).
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_dracula import (  # noqa: E402
    Action, PlantillaDracula, TP, Zone, activaciones_dracula,
    activar_dracula, colocar_dracula, def_de_dracula, eventos_dracula,
    jugar_dracula, partida_dracula, relleno_dracula, responder_dracula,
)
from myl.engine import continuas as C  # noqa: E402
from myl.engine import efectos as E  # noqa: E402
from myl.engine.keywords import KW_INDESTERRABLE, KW_INDESTRUCTIBLE  # noqa: E402

P0, P1 = 0, 1
MINA = 1068
TOTEM = 1105
ALIADO = 1152


def montar(seed):
    g = partida_dracula(seed)
    mina = colocar_dracula(g, P0, MINA, Zone.MANO)
    g.registrar_habilidades_de(mina)
    relleno_dracula(g, P0, Zone.CASTILLO, 6)
    relleno_dracula(g, P1, Zone.CASTILLO, 6)
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g, mina


def jugar_mina(g, mina, modo="indestructible", objetivo=None):
    jugar_dracula(g, mina)
    if objetivo is not None:
        responder_dracula(g, opcion=modo, elegir=[objetivo.uid])
    else:
        responder_dracula(g, opcion=modo)


class MinaMurray1068(PlantillaDracula):
    def test_c1068_entrada_del_catalogo(self):
        e = self.assert_entrada(MINA, completo_carta=True)
        self.assertEqual(e["limites"], [{"tipo": "controlar_copias"}])
        etb, salida = e["programa"]
        self.assertEqual((etb["evento"], salida["evento"]), ("etb", "salida"))
        for paso in (etb, salida):
            self.assertEqual([m["id"] for m in paso["modos_declaracion"]],
                             ["indestructible", "indesterrable"])
            for modo in paso["modos_declaracion"]:
                (ranura,) = modo["objetivos_declaracion"]
                self.assertEqual(ranura["de"], "cualquiera")
                self.assertEqual(ranura["zonas"], ["en_juego"])
                self.assertEqual((ranura["minimo"],ranura["n"]),(1,1))
                self.assertEqual(modo["pasos"][0]["params"]["carta"], {"ref":ranura["clave"]})
                self.assertEqual(modo["pasos"][0]["params"]["keyword"], modo["id"])
                self.assertEqual(ranura["filtro"], "aliado_o_totem")
                self.assertEqual(modo["pasos"][0]["v"], "conceder_keyword")
                self.assertEqual(
                    modo["pasos"][0]["params"]["duracion"], "permanente")
        (cont,) = e["continuas"]
        self.assertEqual(cont["ambito"], "cartas_propias")
        self.assertEqual(cont["filtro"], {"tipo": "totem"})
        self.assertEqual(cont["efectos"],
                         [{"tipo": "bonus_dano_directo", "valor": 2}])

    def test_c1068_limite_copias(self):
        g = partida_dracula(1081001)
        colocar_dracula(g, P0, MINA, Zone.LINEA_DEFENSA)
        segunda = colocar_dracula(g, P0, MINA, Zone.MANO)
        g.state.oro_de_prueba(P0)
        g.state.turno_de = g.state.activo = P0
        g.state.inactivo = P1
        g.state.tp = TP.VIGILIA_LIBRE
        self.assertFalse(g.puede_entrar_en_juego(segunda, P0, via="jugar")[0])
        self.assertNotIn(Action.jugar(segunda.uid), g.acciones_legales(P0))

    def test_c1068_etb_indestructible_a_un_totem(self):
        g, mina = montar(1081002)
        totem = colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        jugar_mina(g, mina, "indestructible", totem)
        self.assertTrue(
            C.keywords_con_auras(g, totem) & KW_INDESTRUCTIBLE)

    def test_c1068_etb_indesterrable_a_un_aliado(self):
        g, mina = montar(1081003)
        aliado = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_mina(g, mina, "indesterrable", aliado)
        self.assertTrue(
            C.keywords_con_auras(g, aliado) & KW_INDESTERRABLE)

    def test_c1068_keyword_cesa_al_cambiar_de_zona(self):
        g, mina = montar(1081004)
        totem = colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        jugar_mina(g, mina, "indestructible", totem)
        self.assertTrue(
            C.keywords_con_auras(g, totem) & KW_INDESTRUCTIBLE)
        E.barajar(g, P0, carta=totem.uid)
        self.assertFalse(
            C.keywords_con_auras(g, totem) & KW_INDESTRUCTIBLE)

    def test_c1068_salida_concede_la_keyword(self):
        g, mina = montar(1081005)
        aliado = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        jugar_mina(g, mina, "indestructible", aliado)
        E.destruir(g, P1, carta=mina.uid)
        responder_dracula(g, opcion="indesterrable", elegir=[aliado.uid])
        self.assertTrue(
            C.keywords_con_auras(g, aliado) & KW_INDESTERRABLE)

    def test_c1068_aura_aumenta_el_dano_de_tus_totems(self):
        g, mina = montar(1081006)
        totem = colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        jugar_mina(g, mina, "indestructible", totem)
        self.assertEqual(g.bonus_dano_fuente(totem), 2)

    def test_c1068_aura_no_alcanza_a_aliados_ni_rivales(self):
        g, mina = montar(1081007)
        totem = colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        aliado = colocar_dracula(g, P0, ALIADO, Zone.LINEA_DEFENSA)
        rival = colocar_dracula(g, P1, TOTEM, Zone.LINEA_APOYO)
        jugar_mina(g, mina, "indestructible", totem)
        self.assertEqual(g.bonus_dano_fuente(totem), 2)
        self.assertEqual(g.bonus_dano_fuente(aliado), 0)
        self.assertEqual(g.bonus_dano_fuente(rival), 0)

    def test_c1068_aura_cesa_al_salir_mina(self):
        g, mina = montar(1081008)
        totem = colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        jugar_mina(g, mina, "indestructible", totem)
        self.assertEqual(g.bonus_dano_fuente(totem), 2)
        E.destruir(g, P1, carta=mina.uid)
        responder_dracula(g)
        self.assertEqual(g.bonus_dano_fuente(totem), 0)

    def test_c1068_el_botar_de_un_totem_hace_tres(self):
        g, mina = montar(1081009)
        d = def_de_dracula(TOTEM)
        g.habilidades[d.id] = {"activadas": [{
            "clave": "t:botar", "texto": "prueba",
            "una_vez_por_turno": True,
            "programa": [{"v": "botar", "params": {"n": 1, "a": "rival"}}],
        }]}
        totem = colocar_dracula(g, P0, TOTEM, Zone.LINEA_APOYO)
        g.registrar_habilidades_de(totem)
        relleno_dracula(g, P1, Zone.CASTILLO, 10)
        antes = len(g.state.jugadores[P1].castillo)
        jugar_mina(g, mina, "indestructible", totem)
        activar_dracula(g, totem)
        self.assertEqual(len(g.state.jugadores[P1].castillo), antes - 3)

    def _keyword_objetivo_ambos_lados(self, j, evento, lado, tipo, modo):
        from myl.engine import GameError
        from myl.engine.marcos import MarcoJugada,MarcoHabilidad,MarcoEvento
        r=1-j;g=partida_dracula(1082001+j+10*(evento=="salida")
                                +20*(lado=="rival")+40*(tipo=="totem")+80*(modo=="indesterrable"))
        for k in (j,r):
            relleno_dracula(g,k,Zone.CASTILLO,6,excluir=(MINA,TOTEM,ALIADO,1019))
        g.state.turno_de=g.state.activo=j;g.state.inactivo=r;g.state.tp=TP.VIGILIA_LIBRE
        mina=colocar_dracula(g,j,MINA,Zone.MANO if evento=="etb" else Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(mina)
        candidatos={(k,"aliado"):colocar_dracula(g,k,ALIADO,Zone.LINEA_DEFENSA) for k in (j,r)}
        candidatos.update({(k,"totem"):colocar_dracula(g,k,TOTEM,Zone.LINEA_APOYO) for k in (j,r)})
        oro=colocar_dracula(g,j,1019,Zone.RESERVA_ORO)
        oro_r=colocar_dracula(g,r,1019,Zone.RESERVA_ORO)
        oculta=colocar_dracula(g,r,ALIADO,Zone.MANO)
        target=candidatos[(r if lado=="rival" else j,tipo)]
        kw=KW_INDESTRUCTIBLE if modo=="indestructible" else KW_INDESTERRABLE
        base={x.uid:bool(C.keywords_con_auras(g,x)&kw) for x in candidatos.values()}
        self.assertFalse(base[target.uid])
        g.modo_ventana_respuesta="siempre"
        if evento=="etb":jugar_dracula(g,mina)
        else:E.destruir(g,r,carta=mina.uid)
        # The physical exit is an actual FX destroy, not injected trigger;
        # initial played-card/prevention windows may precede its own A.
        for _ in range(12):
            if not g.elecciones or g.elecciones[0].tipo.value!="respuesta":break
            prev=g._marco_por_id(g.elecciones[0].marco)
            self.assertTrue(isinstance(prev,MarcoEvento) or isinstance(prev,MarcoJugada) and prev.uid==mina.uid)
            g.aplicar(Action.no_responder())
        self.assertIs(mina.zona,Zone.LINEA_DEFENSA if evento=="etb" else Zone.CEMENTERIO)
        zona_oro_pagado_en_A=oro.zona
        self.assertIs(zona_oro_pagado_en_A,Zone.ORO_PAGADO if evento=="etb" else Zone.RESERVA_ORO)
        e=g.elecciones[0]
        self.assertEqual((e.tipo.value,e.parametro,e.jugador),("opcion","modo",j))
        self.assertEqual(set(e.opciones),{"indestructible","indesterrable"})
        g.aplicar(Action.elegir_opcion(modo))
        e=g.elecciones[0]
        self.assertEqual((e.tipo.value,e.jugador,e.minimo,e.maximo),("cartas",j,1,1))
        self.assertFalse(e.privada)
        self.assertTrue({x.uid for x in candidatos.values()}<=set(e.candidatos))
        self.assertFalse({oro.uid,oro_r.uid,oculta.uid}&set(e.candidatos))
        # Verify exact denied selection is pure, not just absent from menu.
        def firma():
            return (g.state.turno,g.state.tp,g.rng.getstate(),len(g.log.events),
                    tuple((c.uid,c.identidad_copia,c.controller,z.value) for p in g.state.jugadores for z in Zone for c in p.zona(z)),
                    tuple((x.clave,x.jugador,tuple(x.candidatos),tuple(x.eleccion_uids)) for x in g.elecciones))
        for u in (oro.uid,oro_r.uid,oculta.uid):
            antes=firma()
            with self.assertRaises(GameError):g.aplicar(Action.elegir_cartas((u,)))
            self.assertEqual(firma(),antes)
        self.assertFalse(C.keywords_con_auras(g,target)&kw)
        a=Action.elegir_cartas((target.uid,));g.aplicar(a)
        if g.elecciones and g.elecciones[0] is e:
            self.assertEqual(set(e.eleccion_uids),{target.uid});g.aplicar(a)
        self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
        m=g._marco_por_id(g.elecciones[0].marco)
        self.assertIsInstance(m,MarcoHabilidad)
        self.assertEqual((m.fuente,m.controlador,m.clave),(mina.uid,j,evento+":mina_aliado_o_totem_keyword"))
        self.assertFalse(m.en_e)
        (p,)=g._pasos_previstos(m)
        self.assertEqual((p["v"],p["params"]["keyword"]),("conceder_keyword",modo))
        ref=p["params"]["carta"]
        self.assertEqual(ref["ref"],"objetivo")
        # Exact token consumed at E: no inference from numeric frame ID.
        capturas=g._objetivos_decl[ref["_decl"]]["objetivo"]
        self.assertEqual(len(capturas),1)
        self.assertEqual((capturas[0]["uid"],capturas[0]["identidad_copia"]),(target.uid,g.state.identidad_copia(target)))
        self.assertFalse(C.keywords_con_auras(g,target)&kw)
        responder_dracula(g)
        self.assertTrue(C.keywords_con_auras(g,target)&kw)
        for x in candidatos.values():
            if x is not target:self.assertEqual(bool(C.keywords_con_auras(g,x)&kw),base[x.uid])
        self.assertIs(oro.zona,zona_oro_pagado_en_A)
        self.assertIs(oro_r.zona,Zone.RESERVA_ORO)
        self.assertIs(oculta.zona,Zone.MANO)

    def test_c1068_etb_ambos_controladores_modos_y_tipos_A_D_E(self):
        for j in (P0,P1):
            # Prior P0 tests only own; this additionally checks offered scope,
            # timed choice and rejected Oro/Mano. Cross both modes/types.
            for lado,tipo,modo in (("rival","aliado","indestructible"),
                    ("rival","totem","indesterrable"),("propio","totem","indestructible"),
                    ("propio","aliado","indesterrable")):
                with self.subTest(j=j,lado=lado,tipo=tipo,modo=modo):
                    self._keyword_objetivo_ambos_lados(j,"etb",lado,tipo,modo)

    def test_c1068_salida_ambos_controladores_modos_y_tipos_A_D_E(self):
        for j in (P0,P1):
            for lado,tipo,modo in (("rival","totem","indestructible"),
                    ("rival","aliado","indesterrable"),("propio","aliado","indestructible"),
                    ("propio","totem","indesterrable")):
                with self.subTest(j=j,lado=lado,tipo=tipo,modo=modo):
                    self._keyword_objetivo_ambos_lados(j,"salida",lado,tipo,modo)


if __name__ == "__main__":
    unittest.main()
