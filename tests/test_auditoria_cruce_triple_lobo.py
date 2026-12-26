"""Regresión nativa Drácula #1020 × Libertadores #2156 × Titanes #4110.
La mayor fuerza se obtiene de las cartas impresas, sin modificadores de fixture.
No requiere scripts externos, variables, snapshots ni acceso al usuario.
"""
import unittest
from myl.engine import Action, ActionType as A, Zone as Z
from tests.plantilla_titanes import colocar_titanes as TT
from plantilla_dracula import colocar_dracula as D
from plantilla_libertadores import colocar_libertadores as L
from test_auditoria_libertadores_contratos import (
    escena, poner, empieza, route, dj, resp, invalida, sel,
)

class TestLoboCruceTriple(unittest.TestCase):
    def test_c1020_vuelo_raiquen_peaje_por_blanco_y_destierro(self):
        # DRAC 001-109 U: +1 Oro por afectar al Aliado de mayor Fuerza.
        # LTD147-157 V: destierra Aliado C<=2 con Furia/Exhumar/Indestructible.
        # Mocha F5 C2 Exhumar > Lobo F4 C3 > Kai F2 C1 Indestructible.
        for j in (0,1):
            for extra in (False,True):
                with self.subTest(j=j,oro=1+int(extra)):
                    r=1-j;g=escena(j,oro=1+int(extra),otro=4)
                    lobo=poner(r,1020,Z.LINEA_DEFENSA,D)
                    alto=poner(r,2001,Z.LINEA_DEFENSA,L)
                    bajo=poner(r,4110,Z.LINEA_DEFENSA,TT)
                    sin_keyword=poner(r,2059,Z.LINEA_DEFENSA,L)
                    f=poner(j,2156,Z.MANO,L)
                    self.assertEqual(g.db.get(f.def_id).coste_oro,1)
                    self.assertGreater(g.fuerza_efectiva(alto),g.fuerza_efectiva(lobo))
                    self.assertGreater(g.fuerza_efectiva(lobo),g.fuerza_efectiva(bajo))
                    self.assertGreater(g.fuerza_efectiva(alto),g.fuerza_efectiva(sin_keyword))
                    self.assertTrue(g.es_indestructible(bajo))
                    p=g.state.jugadores[j];antes=len(p.oro_pagado)
                    # Este Talismán usa ranura A, no el argumento legado
                    # Action.jugar(..., objetivo=...). Consultamos exactamente
                    # los predicados puros usados por _declarar_objetivos_talisman
                    # antes de cualquier mutación: misma ranura y pago.
                    resolution=g._validar_resolucion_talisman(f,j,Z.MANO,autorizado_por_efecto=False)
                    ranura=resolution["objetivos_declaracion"][0]
                    def foto():
                        return (tuple(tuple((c.uid,c.identidad_copia,c.zona,c.controller)
                            for c in p.todas()) for p in g.state.jugadores),
                            tuple((p.n_oro_disponible,p.oro_virtual) for p in g.state.jugadores),
                            repr([x.to_dict() for x in g.log.events]),g.rng.getstate(),
                            g.state.tp,g.quien_decide(),len(g.elecciones))
                    h=foto()
                    candidatos={c.uid for c in g._candidatas_ranura_talisman(j,ranura,fuente=f)}
                    self.assertIn(alto.uid,candidatos)
                    self.assertIn(bajo.uid,candidatos)
                    self.assertNotIn(sin_keyword.uid,candidatos)
                    self.assertNotIn(lobo.uid,candidatos)
                    self.assertEqual(g._objetivo_simple_talisman_pagable(j,f,resolution,alto.uid,None),extra)
                    self.assertTrue(g._objetivo_simple_talisman_pagable(j,f,resolution,bajo.uid,None))
                    self.assertEqual(h,foto())
                    objetivo=alto if extra else bajo
                    otro=bajo if extra else alto
                    empieza(g,f)
                    self.assertTrue(g.elecciones)
                    e=g.elecciones[0]
                    if extra:
                        self.assertEqual(e.tipo.value,"cartas")
                        self.assertEqual(set(e.candidatos),{alto.uid,bajo.uid})
                        self.assertEqual(len(p.oro_pagado),antes)
                        sel(g,(objetivo,))
                    else:
                        # La única candidata pagable se declara automáticamente.
                        # Comprobamos que D recibe precisamente esa captura.
                        self.assertTrue(dj(g,f,r))
                    route(g,before=lambda gg:dj(gg,f,r))
                    self.assertTrue(dj(g,f,r));m=resp(g)
                    self.assertEqual(m.coste_pagado,1+int(extra))
                    self.assertEqual(len(p.oro_pagado)-antes,1+int(extra))
                    self.assertEqual({x["uid"] for x in m.objetivos},{objetivo.uid})
                    self.assertNotIn(otro.uid,{x["uid"] for x in m.objetivos})
                    self.assertTrue(objetivo.zona.en_juego)
                    route(g)
                    self.assertIs(objetivo.zona,Z.DESTIERRO)
                    self.assertIs(f.zona,Z.CEMENTERIO)
                    self.assertTrue(otro.zona.en_juego)
                    self.assertTrue(lobo.zona.en_juego)
                    self.assertTrue(sin_keyword.zona.en_juego)
                    self.assertEqual(len(p.oro_pagado)-antes,1+int(extra))

if __name__=="__main__":
    unittest.main()
