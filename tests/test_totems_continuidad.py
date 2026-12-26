"""El transporte real no delega al piloto elecciones iniciadas por el agente."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch

from myl.bot.politica_piloto import elegir_accion_piloto
from myl.engine import Action, ActionType as A, Zone as Z
from myl.engine.cards import conversion_de
from tests.test_titanes_pulso_mixto import escena, poner
from tests.test_competitiva_reglas import castillos, pasar
from tools import laboratorio_ia_doble as L


def num(c, n):
    return str(c.get("numero","")).lstrip("0")==str(n)


def opcion_jugar(p,n):
    refs={c["ref"] for j in p["jugadores_visibles"] if j["asiento"]==p["asiento"]
          for c in j.get("mano",[]) if num(c,n)}
    return next(a for a in p["opciones"] if a.get("tipo")=="jugar_carta" and a.get("carta") in refs)


def opcion_blanco(p,n,asiento):
    refs={c["ref"] for j in p["jugadores_visibles"] if j["asiento"]==asiento
          for c in j["mesa"] if num(c,n)}
    return next(a for a in p["opciones"] if len(a.get("cartas",[]))==1 and a["cartas"][0] in refs)


def real(sp,p,op):
    r={"solicitud":p["solicitud"],"asiento":p["asiento"],
           "respuesta":{"id":op["id"],"alerta":None,"motivo":"prueba de contrato"}}
    L._escribir(sp/f'respuesta-{p["solicitud"]}.json',r,unico=True)
    return L._solicitar(sp,p,3)


def mesa(j,n):
    g=escena(j);g.modo_ventana_respuesta="siempre";castillos(g)
    p=poner(g,j,n,Z.MANO)
    rival=poner(g,1-j,252,Z.LINEA_APOYO)
    propio=poner(g,j,4072,Z.LINEA_DEFENSA)
    g.state.oro_de_prueba(j)
    return g,p,rival,propio


class ContinuidadTotems(TestCase):

    def arbitro(self,g,actor,*,modo="ok",pasos=5):
        historia=[]
        def obtener(sp,p,t):
            if not historia:
                o=opcion_jugar(p,actor)
            else:
                if modo=="timeout":
                    L._escribir(sp/"solicitud.json",p)
                    historia.append(p)
                    return None,"timeout"
                if modo=="invalida":
                    historia.append(p)
                    return real(sp,p,{"id":"opcion-no-emitida"})
                o=opcion_blanco(p,252,1-p["asiento"])
            historia.append(p)
            return real(sp,p,o)
        with TemporaryDirectory() as temp:
            b=Path(temp)
            with patch.object(L,"Game",return_value=g):
                s=L.partido(None,None,532476,b,b/"host.jsonl",b/"publico.jsonl",b/"resumen.json",
                        max_pasos=pasos,timeout=3,max_por_asiento=1,obtener=obtener)
            diario=[L.decodificar(k) for k in (b/"host.jsonl").read_text(encoding="utf-8").splitlines()]
            final=L.decodificar((b/"solicitud.json").read_text(encoding="utf-8"))
        return s,historia,diario,final

    def test_pocion_ambas_impresiones_ambos_asientos_termina_por_token_bajo_cupo(self):
        for j in (0,1):
            for n in (3030,3174):
                with self.subTest(j=j,n=n):
                    g,p,r,a=mesa(j,n)
                    s,h,d,_=self.arbitro(g,n,pasos=4)
                    self.assertEqual(len(h),2)
                    self.assertTrue(h[1]["continuacion"]["reserva"])
                    self.assertEqual([x["origen"] for x in d[:2]],["actor_real"]*2)
                    self.assertEqual(s["controles_asiento"][j]["solicitudes_reserva"],1)
                    self.assertIs(r.zona,Z.CASTILLO)
                    self.assertIs(a.zona,Z.LINEA_DEFENSA)
                    self.assertIs(p.zona,Z.DESTIERRO)

    def test_acabar_ambos_asientos_blanco_elegido_por_actor_no_piloto(self):
        for j in (0,1):
            g,p,r,a=mesa(j,1224)
            s,h,d,_=self.arbitro(g,1224,pasos=4)
            self.assertEqual(len(h),2)
            self.assertTrue(d[1]["reserva_continuacion"])
            self.assertIsNotNone(conversion_de(r))
            self.assertIsNone(conversion_de(a))
            self.assertEqual(len(g.state.jugadores[j].oro_pagado),1)

    def test_timeout_o_id_invalido_pausa_sin_destino_o_pago_espurio(self):
        for j in (0,1):
            for modo,razon in (("timeout","timeout"),("invalida","invalida")):
                with self.subTest(j=j,modo=modo):
                    g,p,r,a=mesa(j,3030)
                    s,h,d,f=self.arbitro(g,3030,modo=modo)
                    self.assertEqual(len(d),1)
                    self.assertEqual(s["estado"],"interrumpida")
                    self.assertEqual(s["pausa_continuacion"]["motivo"],razon)
                    self.assertEqual(f["pausa_continuacion"],{"paso":2,"asiento":j,"motivo":razon})
                    self.assertIs(p.zona,Z.MANO)
                    self.assertFalse(g.state.jugadores[j].oro_pagado)
                    self.assertIs(r.zona,Z.LINEA_APOYO)
                    self.assertIs(a.zona,Z.LINEA_DEFENSA)
                    self.assertTrue(g.elecciones)

    def test_falta_de_cobertura_no_se_disfraza_de_fallback_de_objetivo(self):
        g,p,r,a=mesa(0,3030)
        original=L._familia
        def familia(gg,o):
            return None if gg.elecciones else original(gg,o)
        with patch.object(L,"_familia",side_effect=familia):
            s,h,d,_=self.arbitro(g,3030)
        self.assertEqual(len(h),1)
        self.assertEqual(len(d),1)
        self.assertEqual(s["pausa_continuacion"]["motivo"],"cobertura")
        self.assertIs(p.zona,Z.MANO)
        self.assertIs(r.zona,Z.LINEA_APOYO)

    def test_cupo_de_reserva_tambien_acotado(self):
        from tools import continuidad_agente_lab as C
        g,p,r,a=mesa(1,3030)
        with patch.object(C,"RESERVA_POR_TRAMO",0):
            s,h,d,_=self.arbitro(g,3030)
        self.assertEqual(len(d),1)
        self.assertEqual(s["pausa_continuacion"]["motivo"],"reserva_agotada")
        self.assertIs(p.zona,Z.MANO)

    def test_reanuda_varias_pausas_en_mismo_paso_sin_reusar_ticket(self):
        tickets=[]
        with TemporaryDirectory() as temp:
            anterior=None
            for i in range(3):
                d=Path(temp)/str(i);d.mkdir()
                sp=d/"puente";sp.mkdir()
                g,p,r,a=mesa(0,3030)
                def relevo(s,pack,t):
                    tickets.append(pack["solicitud"])
                    if len(tickets)==1:
                        return real(s,pack,opcion_jugar(pack,3030))
                    if i<2:
                        return None,"timeout"
                    return real(s,pack,opcion_blanco(pack,252,1))
                with patch.object(L,"Game",return_value=g):
                    res=L.partido(None,None,281772,sp,d/"acciones-host.jsonl",d/"traza-compartible.jsonl",
                        d/"resumen-host.json",max_pasos=4,timeout=3,max_por_asiento=1,
                        obtener=relevo,reanudar=anterior)
                if i<2:
                    self.assertEqual(res["estado"],"interrumpida")
                    self.assertIs(r.zona,Z.LINEA_APOYO)
                    self.assertIs(p.zona,Z.MANO)
                anterior=d
            self.assertEqual(tickets,[1,2,3,4])
            self.assertIs(r.zona,Z.CASTILLO)
            self.assertEqual(res["controles_asiento"][0]["actor_real"],2)
            self.assertEqual(res["controles_asiento"][0]["solicitudes_reserva"],3)
            self.assertEqual(res["controles_asiento"][0]["pausa_continuacion"],2)
            self.assertEqual(len(res["pausas_continuacion_reanudadas"]),2)

    def test_tamales_pausa_preserva_marcas_sin_mover_cartas(self):
        from myl.engine import TP
        from myl.engine.efectos import aplicar_programa
        for j in (0,1):
            g=escena(j);castillos(g)
            g.modo_ventana_respuesta="siempre"
            g.state.tp=TP.FASE_FINAL_LIBRE
            t=poner(g,j,1229,Z.ORO_PAGADO)
            cartas=[poner(g,j,3043,Z.CEMENTERIO),poner(g,j,2079,Z.CEMENTERIO),
                    poner(g,1-j,1070,Z.CEMENTERIO),poner(g,1-j,1084,Z.CEMENTERIO)]
            prog=g.habilidades[t.def_id]["programa"][0]["pasos"]
            aplicar_programa(g,prog,j,fuente=t)
            marcas=[]
            def relevo(s,pack,timeout):
                if not marcas:
                    r=next(x for x in pack["opciones"] if len(x.get("cartas",()))==1)
                    marcas.append(r["cartas"][0])
                    return real(s,pack,r)
                self.assertTrue(pack["continuacion"]["reserva"])
                self.assertEqual(pack["eleccion"]["seleccionadas"],marcas)
                return None,"timeout"
            with TemporaryDirectory() as temp:
                d=Path(temp)
                with patch.object(L,"Game",return_value=g):
                    res=L.partido(None,None,281773,d,d/"a.jsonl",d/"b.jsonl",
                         d/"r.json",max_pasos=3,timeout=3,max_por_asiento=1,obtener=relevo)
                self.assertEqual(res["pausa_continuacion"]["motivo"],"timeout")
                self.assertTrue(all(c.zona is Z.CEMENTERIO for c in cartas))
                self.assertEqual(len(g.elecciones[0].eleccion_uids),1)
                self.assertEqual(res["controles_asiento"][j]["actor_real"],1)

    def test_no_hereda_eleccion_preexistente_de_otra_resolucion(self):
        from types import SimpleNamespace as NS
        from tools.continuidad_agente_lab import Continuidad
        def pendiente():
            return NS(jugador=0,marco=None,tipo=NS(value="cartas"),clave="misma")
        x,y,z=pendiente(),pendiente(),pendiente()
        g=NS(elecciones=[x,y],en_curso=[])
        c=Continuidad()
        anterior=c.previo(g)
        c.despues(g,0,"elegir_cartas","actor_real",anterior)
        self.assertTrue(c.protege(g,0))
        g.elecciones=[z,y]
        c.despues(g,0,"elegir_cartas","forzada_motor",anterior)
        self.assertTrue(c.protege(g,0))
        siguiente=c.previo(g)
        g.elecciones=[y]
        c.despues(g,0,"elegir_cartas","forzada_motor",siguiente)
        self.assertFalse(c.protege(g,0))

    def test_politica_lanza_respeta_accion_manual_y_cancelacion_rival(self):
        class ElegirUltimo:
            def choice(self,lista):
                return lista[-1]
        for j in (0,1):
            for propio in (True,False):
                with self.subTest(j=j,propio=propio):
                    g=escena(j);g.modo_ventana_respuesta="siempre";castillos(g)
                    dan=poner(g,j,70,Z.LINEA_DEFENSA)
                    k=j if propio else 1-j
                    porta=dan if propio else poner(g,k,4072,Z.LINEA_DEFENSA)
                    arma=poner(g,k,235,Z.LINEA_APOYO)
                    porta.armas.append(arma.uid)
                    d=next(x for x in g.acciones_legales() if x.tipo is A.ACTIVAR_HABILIDAD and x.uid==dan.uid)
                    g.aplicar(d)
                    if g.elecciones and g.elecciones[0].tipo.value!="respuesta":
                        a=next(x for x in g.acciones_legales() if x.uids==(porta.uid,))
                        g.aplicar(a)
                    pasar(g,lambda:g.quien_decide()==k and any(x.uid==arma.uid for x in g.acciones_legales()))
                    menu=g.acciones_legales()
                    v=next(x for x in menu if x.tipo is A.ACTIVAR_HABILIDAD and x.uid==arma.uid)
                    self.assertEqual(elegir_accion_piloto(g,sorted(menu,key=lambda x:x is v),ElegirUltimo()),
                            Action.no_responder() if propio else v)
                    # La alternativa que se desaconseja sigue siendo ejecutable manualmente.
                    g.aplicar(v)
                    self.assertIsNot(arma.zona,Z.LINEA_APOYO)


if __name__=="__main__":
    main(verbosity=2)
