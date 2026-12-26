"""Contratos del laboratorio doble; las simulaciones aquí no son agentes IA."""
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

from myl.agentes.contrato import SesionAgente,codificar
from myl.engine import Zone as Z
from tests.test_titanes_pulso_mixto import escena,poner
from tests.test_contrato_agentes import llamada,instantanea,preparar_ataque
from tools import laboratorio_ia_doble as L


class LaboratorioDoble(unittest.TestCase):
    def juego(self):
        g=escena(0);g.modo_ventana_respuesta="siempre"
        c=poner(g,0,4046,Z.MANO)
        b=poner(g,1,4052,Z.MANO)
        poner(g,0,227,Z.RESERVA_ORO)
        for p in (0,1):
            for n in (4009,4066,4075,4286):poner(g,p,n,Z.CASTILLO)
        return g,c,b

    def test_opt_in_ofrece_jugada_desde_mano_y_no_cambia_la_sesion_previa(self):
        g,c,b=self.juego()
        a=SesionAgente(g,0,sombra=False)
        self.assertEqual(a.observar()["tipo"],"espera")
        s=SesionAgente(g,0,sombra=False,laboratorio_doble=True)
        o=s.observar()
        self.assertEqual(o["alcance"],"laboratorio_doble_superficie_parcial")
        act=next(x for x in o["opciones"] if x["tipo"]=="jugar_carta")
        visible=L.vista_para_actor(o,1,"juego")
        self.assertNotIn("mano",visible["jugadores_visibles"][1])
        self.assertNotIn("castillo",visible["jugadores_visibles"][0])
        self.assertNotIn("partida",visible)
        self.assertNotIn("revision",visible)
        self.assertEqual(llamada(s,"elegir",o,id=act["id"])["tipo"],"aplicada")
        self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
        self.assertIs(c.zona,Z.MANO)   # en curso, públicamente declarada
        self.assertIs(b.zona,Z.MANO)

    def test_paso_d_puede_declinar_ante_ataque_bandido_y_conserva_pago(self):
        from myl.engine import Action, ActionType as A
        g=escena(0);g.modo_ventana_respuesta="siempre"
        foco=poner(g,0,2114,Z.MANO)
        colapso=poner(g,1,4052,Z.MANO)
        oro=poner(g,1,227,Z.RESERVA_ORO)
        poner(g,1,2019,Z.MANO)
        for n in (2114,4066,4075,4286):poner(g,0,n,Z.CASTILLO)
        g.aplicar(next(a for a in g.acciones_legales() if a.uid==foco.uid and a.tipo is A.JUGAR_CARTA))
        if g.elecciones[0].tipo.value=="opcion":
            g.aplicar(next(a for a in g.acciones_legales() if a.eleccion=="buscar_bandido"))
        self.assertEqual(g.quien_decide(),1)
        self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
        self.assertIn(Action.no_responder(),g.acciones_legales())
        s=SesionAgente(g,1,sombra=False,laboratorio_doble=True)
        o=s.observar()
        self.assertEqual(o["responde_a"]["nombre"],"Ataque Bandido")
        self.assertEqual(L._familia(g,o),"respuesta")
        self.assertIn("jugar_carta",{a["tipo"] for a in o["opciones"]})
        paso=next(a for a in o["opciones"] if a["tipo"]=="no_responder")
        self.assertEqual(llamada(s,"elegir",o,id=paso["id"])["tipo"],"aplicada")
        self.assertIs(colapso.zona,Z.MANO)
        self.assertIs(oro.zona,Z.RESERVA_ORO)

    def test_compuesto_valido_ejecuta_su_id_y_no_la_alternativa_individual(self):
        g,cartas,_=preparar_ataque(0)
        s=SesionAgente(g,0,sombra=False,laboratorio_doble=True)
        o=s.observar()
        paquete=L.vista_para_actor(o,1,"ataque")
        self.assertTrue(paquete["muestra_no_exhaustiva"])
        uno=paquete["opciones"][0]
        refs=[paquete["etapa"]["posibles"][0],paquete["etapa"]["posibles"][-1]]
        ans={"id":uno["id"],"motivo":"composición test","alerta":None,
             "construir":{"tipo":"declarar_ataque","cartas":refs}}
        op,modo,recibo=L._resolver_eleccion_actor(s,o,paquete,ans,"ataque")
        self.assertEqual(modo,"exacta")
        self.assertEqual(recibo["tipo"],"aplicada")
        self.assertNotEqual(op["id"],uno["id"])
        self.assertEqual(set(g.atacantes),{cartas[0].uid,cartas[-1].uid})

    def test_nomenu_privado_no_se_serializa(self):
        g,c,b=self.juego()
        y=SesionAgente(g,0,sombra=False,laboratorio_doble=True).observar()
        v=L.vista_para_actor(y,3,"juego")
        x=codificar(v)
        self.assertNotIn("Colapso Global",x)
        self.assertTrue(all(k not in x for k in ("uid","semilla_host","clave","replay","codigo_sql")))
        g.state.jugadores[0].castillo.reverse()
        g.state.jugadores[1].castillo.reverse()
        b.def_id=g.state.jugadores[1].castillo[0].def_id
        y2=SesionAgente(g,0,sombra=False,laboratorio_doble=True).observar()
        w=L.vista_para_actor(y2,3,"juego")
        def desid(d):
            return {k:([{i:j for i,j in e.items() if i!="id"} for e in dato]
                      if k=="opciones" else dato) for k,dato in d.items()}
        self.assertEqual(desid(v),desid(w))

    def test_rechazos_de_puente_para_solicitud_y_asiento(self):
        with TemporaryDirectory() as temp:
            d=Path(temp)
            q={"solicitud":1,"asiento":0,"vista":"no se toca Game"}
            path=d/"respuesta-1.json"
            r={"id":"a","motivo":"prueba","alerta":None}
            path.write_text(codificar({"solicitud":1,"asiento":1,"respuesta":r}),encoding="utf8")
            self.assertEqual(L._solicitar(d,q,3),(None,"invalida"))
            path.write_text(codificar({"solicitud":0,"asiento":0,"respuesta":r}),encoding="utf8")
            self.assertEqual(L._solicitar(d,q,3),(None,"invalida"))
            path.write_text(codificar({"solicitud":1,"asiento":0,"respuesta":r}),encoding="utf8")
            self.assertEqual(L._solicitar(d,q,3),(r,None))

    def test_cli_no_abre_archivos_sin_el_modo_explicito(self):
        with redirect_stderr(StringIO()) as out:
            with self.assertRaises(SystemExit) as e:
                L.main(["no-existe.json","otro.json","--semilla","1",
                        "--carpeta-privada-nueva","no-crear-duelo"])
        self.assertEqual(e.exception.code,2)
        self.assertIn("--modo",out.getvalue())


if __name__=="__main__":
    unittest.main(verbosity=2)
