
import json
import unittest
from myl.agentes.contrato import SesionAgente, codificar
from myl.engine import Action,ActionType as A,Zone as Z,GameError
from tests.test_titanes_pulso_mixto import escena,poner,aplicar,ofertas

def situacion(a,imp,objetivo=4046):
    g=escena(a); b=1-a
    g.modo_ventana_respuesta="siempre"
    t=poner(g,a,objetivo,Z.MANO)
    d=poner(g,b,imp,Z.MANO)
    no_publicada=poner(g,a,4067,Z.MANO)
    reciclables=[poner(g,b,2018,Z.MANO),poner(g,b,4071,Z.MANO)]
    for j in (a,b):
        for _ in range(12): poner(g,j,2018,Z.CASTILLO)
        for _ in range(5): g.state.oro_de_prueba(j)
    aplicar(g,ofertas(g,t)[0])
    return g,a,b,t,d,no_publicada,reciclables

class DragonDoradoLuego(unittest.TestCase):
    def test_anula_antes_de_barajar_una_y_sin_fuga(self):
        for a,imp in [(0,3383),(1,2246),(0,4058),(1,4058)]:
            with self.subTest(a=a,imp=imp):
                g,a,b,t,d,oculta,reciclables=situacion(a,imp)
                ses=SesionAgente(g,b,sombra=False,laboratorio_doble=True)
                rival=SesionAgente(g,a,sombra=False,laboratorio_doble=True)
                mano=len(g.state.jugadores[b].mano)
                oros=len(g.state.jugadores[b].oro_pagado)
                rng=g.rng.getstate()
                doc=ses.observar()
                self.assertEqual(g.rng.getstate(),rng)
                self.assertNotIn(g.db.get(oculta.def_id).nombre,codificar(doc))
                opciones=[o for o in doc["opciones"] if o.get("modo")=="anular_carta_luego_barajar"]
                self.assertEqual(len(opciones),1)
                self.assertEqual(str(opciones[0]["objetivo_publico"]["numero"]),"4046")
                self.assertTrue(any(q["tipo"]=="no_responder" for q in doc["opciones"]))
                self.assertEqual(rival.observar()["tipo"],"espera")
                m=g.en_curso[-1]
                req=dict(v=1,tipo="elegir",id=opciones[0]["id"],
                         **{k:doc[k] for k in ("partida","asiento","revision","decision")})
                self.assertEqual(json.loads(ses.jsonl(codificar(req)))["tipo"],"aplicada")
                while g.elecciones and g.elecciones[0].tipo.value=="respuesta":
                    aplicar(g,Action.no_responder())
                self.assertTrue(m.anulada)
                p=g.elecciones[0]
                self.assertEqual((p.jugador,p.minimo,p.maximo),(b,1,1))
                self.assertEqual(rival.observar()["tipo"],"espera")
                aplicar(g,Action.elegir_cartas((reciclables[0].uid,)))
                while g.elecciones and g.elecciones[0].tipo.value=="respuesta":
                    aplicar(g,Action.no_responder())
                self.assertIs(t.zona,Z.CEMENTERIO)
                self.assertIs(d.zona,Z.DESTIERRO)
                self.assertIs(reciclables[0].zona,Z.CASTILLO)
                self.assertIs(reciclables[1].zona,Z.MANO)
                self.assertEqual(len(g.state.jugadores[b].mano),mano-2)
                self.assertEqual(len(g.state.jugadores[b].oro_pagado),oros)

    def test_inmune_o_pasar_no_consume(self):
        for imp in (3383,2246,4058):
            g,a,b,t,d,oculta,reciclables=situacion(0,imp,3028)
            self.assertFalse(ofertas(g,d))
            doc=SesionAgente(g,b,sombra=False,laboratorio_doble=True).observar()
            self.assertFalse(any(o.get("modo")=="anular_carta_luego_barajar" for o in doc["opciones"]))
            with self.assertRaises(GameError):g.aplicar(Action.jugar(d.uid))
            self.assertTrue(all(x.zona is Z.MANO for x in (d,*reciclables)))
            g,a,b,t,d,oculta,reciclables=situacion(1,imp)
            aplicar(g,Action.no_responder())
            self.assertTrue(all(x.zona is Z.MANO for x in (d,*reciclables)))
