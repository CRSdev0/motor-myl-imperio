"""Contratos conductuales ONY (propuesta para tests/, sin dependencias externas).

Oraculos: texto de cada impresion, DAR A/B/D/E, glosario Hasta y Generar,
FAQ Imperio. Paneles de procedencia: AUTODESTv2, RITREG, FLECHEROv4,
TAL0X-c11, PUERTAS-CHESHIRE, POE-COMP y POESEMv3. No snapshots dorados:
se ejercitan acciones del motor. Las cartas de laboratorio prohibidas no
se certifican para construccion de mazos Imperio. No ejecutar fuera de Job.
"""
from __future__ import annotations

import unittest

from myl.engine import Action, ActionType as A, CardType, TP, Zone as Z
from myl.engine import continuas as C, efectos as E
from myl.engine.keywords import KW_FURIA
from plantilla_onyria import colocar_onyria as N
from plantilla_dracula import colocar_dracula as D
from tests.plantilla_titanes import colocar_titanes as TT
from plantilla_cartas import colocar as V
import test_meta_siete_reparaciones as U
# Infraestructura nativa previa de LIB: elecciones publicas de la API,
# guardas de rechazo sin mutacion y fixture mixto, no resultados LIB.
import test_auditoria_libertadores_contratos as H


def escena(j, oro=0, otro=0):
    return H.escena(j, oro=oro, otro=otro)


def poner(j, n, z, plantilla=N):
    return U.carta(plantilla, j, n, z)


def oros(j, n):
    return [poner(j, 3306, Z.RESERVA_ORO) for _ in range(n)]


def entrar(g, t, gratis=False):
    aa = H.acciones(g, t, A.JUGAR_CARTA)
    a = next((x for x in aa if x.sin_coste == gratis), None)
    assert a is not None, ("no se ofrece", t.uid, H.pend(g), gratis)
    g.aplicar(a)
    H.auto(g)


def d(g, t, j):
    H.route(g, before=lambda q: H.dj(q, t, j))
    assert H.dj(g, t, j), ("no se alcanzo D", t.uid, H.pend(g))
    return H.resp(g)


def opcion(g, name):
    a = Action.elegir_opcion(name)
    assert a in g.acciones_legales(g.quien_decide()), (name, H.pend(g))
    g.aplicar(a)
    H.auto(g)


def pagados(g, j):
    return len(g.state.jugadores[j].oro_pagado)


def tope(g, j, cartas):
    deck = g.state.jugadores[j].castillo
    for c in reversed(cartas):
        deck.remove(c)
        deck.appendleft(c)


def anulada(g, c):
    return any(e.tipo == "anulacion_aplicada" and e.datos.get("carta") == c.uid
               for e in g.log.events)


AUTODEST = (3068, 3108, 3109, 3110, 3149, 3207, 3208, 3209, 3248,
            3284, 3314, 3327, 3329, 3331, 3334, 3338, 3340, 3343, 3346)


class TestAuditoriaOnyriaContrato(unittest.TestCase):
    def _auto_dest(self, j, n, cancelar):
        """19 impresiones exactas, testear zona observable en D, no JSON."""
        r = 1-j
        g = escena(j, 12, 10)
        t = poner(j, n, Z.MANO)
        counter = poner(r, 1166, Z.MANO, D)
        a = poner(j, 3041, Z.LINEA_DEFENSA)
        b = poner(j, 3055, Z.LINEA_DEFENSA)
        x = poner(r, 3041, Z.LINEA_DEFENSA)
        y = poner(r, 3055, Z.LINEA_DEFENSA)
        cem = poner(j, 3052, Z.CEMENTERIO)
        copy = poner(r, 3041, Z.CASTILLO)
        buscar = poner(j, 3042, Z.CASTILLO)
        mano = poner(r, 3041, Z.MANO)
        prefer = tuple(c.uid for c in (a,b,x,y,cem,copy,buscar,mano))
        entrar(g,t)
        H.route(g,prefs=prefer,modes=("normal","aliado","propio","castillo_propio"),
                before=lambda q:H.dj(q,t,r))
        self.assertTrue(H.dj(g,t,r))
        m=H.resp(g)
        self.assertIs(t.zona,Z.DESTIERRO)
        self.assertTrue(t.jugandose)
        pago=m.coste_pagado
        self.assertGreater(pago,0)
        self.assertEqual(pagados(g,j),pago)
        self.assertEqual(bool(H.acciones(g,counter,A.JUGAR_CARTA)),n!=3284)
        if cancelar and n!=3284:
            entrar(g,counter)
            H.route(g,prefs=(t.uid,),modes=("anular",))
        elif not cancelar:
            H.route(g,prefs=prefer,modes=("normal","aliado","propio","castillo_propio"))
        else:
            H.route(g,prefs=prefer)
        self.assertIs(t.zona,Z.DESTIERRO)
        self.assertEqual(anulada(g,t),cancelar and n!=3284)
        if cancelar and n!=3284:
            self.assertEqual(pagados(g,j),pago)
            self.assertTrue(a.zona.en_juego)
            self.assertTrue(x.zona.en_juego)

    def test_19_impresiones_destierro_antes_de_D_y_resolucion(self):
        # Las reimpresiones enumeradas no heredan el contrato por nombre.
        for j in (0,1):
            for n in AUTODEST:
                with self.subTest(j=j,numero=n):
                    self._auto_dest(j,n,False)

    def test_anular_no_revierte_destierro_ni_pago_en_A_B(self):
        # Mismo corpus nominal, respuesta rival real; Escorpion inmutable.
        for j in (0,1):
            for n in AUTODEST:
                with self.subTest(j=j,numero=n):
                    self._auto_dest(j,n,True)

    def test_ritual_capturas_mixtas_y_un_robo_registrado(self):
        # Distinto del nativo lote19: baraja del CEM rival, destierra propio;
        # presupuesto compartido, control bilateral, no reelige en E.
        for j in (0,1):
            with self.subTest(j=j):
                r=1-j;g=escena(j,4,4)
                t=poner(j,3280,Z.MANO)
                b=poner(r,3223,Z.CEMENTERIO)
                x=poner(j,3223,Z.CEMENTERIO)
                sobra=poner(r,3223,Z.CEMENTERIO)
                entrar(g,t)
                e=g.elecciones[0]
                self.assertTrue(e.clave.endswith(":ritual_barajar"))
                self.assertFalse(e.privada)
                self.assertEqual((e.minimo,e.maximo),(0,2))
                H.sel(g,[b])
                e=g.elecciones[0]
                self.assertTrue(e.clave.endswith(":ritual_desterrar"))
                self.assertEqual((e.minimo,e.maximo),(0,1))
                self.assertFalse(e.privada)
                self.assertNotIn(b.uid,e.candidatos)
                H.sel(g,[x])
                m=d(g,t,r)
                self.assertEqual({(v["ref"],v["uid"]) for v in m.objetivos},
                                 {("ritual_barajar",b.uid),("ritual_desterrar",x.uid)})
                self.assertEqual(m.coste_pagado,1)
                self.assertTrue(all(c.zona is Z.CEMENTERIO for c in (b,x,sobra)))
                mark=len(g.log.events)
                while g.elecciones:
                    self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
                    g.aplicar(Action.no_responder())
                ev=g.log.events[mark:]
                def movimientos(c,z):
                    return [i for i,a in enumerate(ev) if a.tipo=="mover"
                            and a.datos.get("carta")==c.uid
                            and a.datos.get("de")==Z.CEMENTERIO.value
                            and a.datos.get("a")==z.value]
                br=movimientos(b,Z.CASTILLO);dr=movimientos(x,Z.DESTIERRO)
                draws=[(i,a) for i,a in enumerate(ev) if a.tipo=="robar" and a.jugador==j]
                self.assertEqual((len(br),len(dr),len(draws)),(1,1,1))
                i,a=draws[0]
                self.assertLess(br[0],i);self.assertLess(dr[0],i)
                self.assertEqual(a.datos["n"],1)
                self.assertEqual(len(a.datos["cartas"]),1)
                self.assertEqual([c.uid for c in g.state.jugadores[j].mano],a.datos["cartas"])
                self.assertIs(b.zona,Z.CASTILLO) # barajada al Castillo del dueno rival
                self.assertIs(x.zona,Z.DESTIERRO)
                self.assertIs(sobra.zona,Z.CEMENTERIO)
                self.assertIs(t.zona,Z.CEMENTERIO)

    def test_flechero_caduca_credito_en_cierre_real_y_nombre_solo_turno_rival(self):
        # LAB; a diferencia del nativo, recorre ventanas hasta siguiente turno
        # con acciones legales (no llama _avanzar_turno directamente).
        for j in (0,1):
            with self.subTest(j=j):
                r=1-j;g=escena(j,3,3)
                t=poner(j,3347,Z.MANO)
                conocida=poner(r,3029,Z.MANO)
                poner(r,3052,Z.LINEA_DEFENSA)
                poner(j,3052,Z.LINEA_DEFENSA)
                entrar(g,t)
                opcion(g,"nombrar")
                # Named identity is chosen in E after passing the real D window.
                H.route(g,before=lambda q: Action.elegir_opcion("Nautilus") in q.acciones_legales(q.quien_decide()))
                opcion(g,"Nautilus")
                H.route(g)
                self.assertEqual(g.state.jugadores[j].oro_virtual,1)
                self.assertEqual(g.jugada_prohibida_por_nombre(r,conocida),(False,None))
                turno=g.state.turno
                U.roll_until(lambda:g.state.turno_de==r and g.state.turno>turno)
                self.assertEqual(g.state.jugadores[j].oro_virtual,0)
                self.assertEqual(g.jugada_prohibida_por_nombre(r,conocida),(True,None))
                turno=g.state.turno
                U.roll_until(lambda:g.state.turno_de==j and g.state.turno>turno)
                self.assertEqual(g.state.jugadores[j].oro_virtual,0)
                self.assertEqual(g.jugada_prohibida_por_nombre(r,conocida),(False,None))

    def test_puertas_fuera_D_no_ofrece_ni_acepta_alternativa(self):
        for j in (0,1):
            for gold in (0,1):
                with self.subTest(j=j,oro=gold):
                    g=escena(j,0,4);r=1-j
                    t=poner(j,3343,Z.MANO)
                    oros(j,gold)
                    aa=H.acciones(g,t,A.JUGAR_CARTA)
                    self.assertFalse(any(a.sin_coste for a in aa))
                    self.assertEqual(any(not a.sin_coste for a in aa),bool(gold))
                    self.assertTrue(H.invalida(g,Action.jugar(t.uid,sin_coste=True)))
                    if gold:
                        entrar(g,t)
                        m=d(g,t,r)
                        self.assertEqual(m.coste_pagado,1)
                        self.assertIs(t.zona,Z.DESTIERRO)
                        H.route(g)
                        self.assertTrue(g.state.jugadores[j].escudos_dano)
                    else:
                        self.assertTrue(H.invalida(g,Action.jugar(t.uid)))

    def test_puertas_respuesta_de_dano_directo_gratis(self):
        for j in (0,1):
            with self.subTest(j=j):
                r=1-j;g=escena(r,8,0)
                t=poner(j,3343,Z.MANO)
                src=poner(r,4117,Z.MANO,TT)
                entrar(g,src)
                d(g,src,j)
                entrar(g,t,gratis=True)
                H.route(g,modes=("respuesta_dano_directo",))
                self.assertEqual(pagados(g,j),0)
                self.assertIs(t.zona,Z.DESTIERRO)

    def test_puertas_autorizacion_externa_cheshire_sin_coste(self):
        for j in (0,1):
            for z in (Z.MANO,Z.CEMENTERIO):
                with self.subTest(j=j,origen=z):
                    r=1-j;g=escena(j,0,4)
                    oros(j,2)
                    ch=poner(j,3054,Z.MANO)
                    t=poner(j,3343,z)
                    entrar(g,ch)
                    H.route(g,prefs=(t.uid,),
                            modes=("mano" if z is Z.MANO else "cementerio","si","normal"),
                            before=lambda q:H.dj(q,t,r))
                    self.assertTrue(H.dj(g,t,r))
                    m=H.resp(g)
                    self.assertTrue(m.sin_pagar_coste)
                    self.assertEqual(m.coste_pagado,0)
                    self.assertEqual(pagados(g,j),2)
                    self.assertFalse(g.state.jugadores[j].reserva_oro)
                    self.assertIs(t.zona,Z.DESTIERRO)
                    H.route(g)
                    self.assertTrue(ch.zona.en_juego)
                    self.assertIs(t.zona,Z.DESTIERRO)
                    self.assertTrue(g.state.jugadores[j].escudos_dano)
                    self.assertEqual(pagados(g,j),2)

    def test_conan_requiere_aliado_elegible_no_cuenta_mano_rival(self):
        for j in (0,1):
            for zone in (None,Z.MANO,Z.CEMENTERIO):
                with self.subTest(j=j,origen=zone):
                    r=1-j;g=escena(j)
                    oros(j,8);oros(r,8)
                    t=poner(j,3332,Z.MANO)
                    otro=poner(r,3200,Z.MANO)
                    if zone is None:
                        self.assertFalse(H.acciones(g,t,A.JUGAR_CARTA))
                        self.assertTrue(H.invalida(g,Action.jugar(t.uid)))
                    else:
                        x=poner(j,3200,zone)
                        entrar(g,t)
                        H.route(g,prefs=(x.uid,),modes=("mano" if zone is Z.MANO else "cementerio",))
                        self.assertTrue(x.zona.en_juego)
                        self.assertEqual(x.controller,j)
                        self.assertIs(t.zona,Z.CEMENTERIO)
                    self.assertIs(otro.zona,Z.MANO)

    def test_comite_cuenta_aliados_de_ambos_asientos_y_no_juega_cero(self):
        for j in (0,1):
            for uno in (False,True):
                with self.subTest(j=j,uno=uno):
                    r=1-j;g=escena(j)
                    oros(j,8);oros(r,8)
                    t=poner(j,3339,Z.MANO)
                    if not uno:
                        self.assertFalse(H.acciones(g,t,A.JUGAR_CARTA))
                        self.assertTrue(H.invalida(g,Action.jugar(t.uid)))
                    else:
                        poner(r,3200,Z.LINEA_DEFENSA)
                        x=poner(j,3306,Z.CASTILLO)
                        tope(g,j,[x])
                        entrar(g,t)
                        H.route(g)
                        self.assertTrue(x.zona.en_juego)
                        self.assertEqual(x.controller,j)
                        self.assertIs(g.state.tipo_efectivo(x),CardType.ALIADO)
                        self.assertEqual(g.fuerza_efectiva(x),2)
                        self.assertTrue(C.keywords_con_auras(g,x)&KW_FURIA)
                        self.assertIs(t.zona,Z.CEMENTERIO)

    def test_jurado_modos_validos_solo_si_hay_ajeno_o_totem(self):
        for j in (0,1):
            for modo in ("sin","totem","ajeno"):
                with self.subTest(j=j,modo=modo):
                    r=1-j;g=escena(j);oros(j,8);oros(r,8)
                    t=poner(j,3341,Z.MANO)
                    if modo=="sin":
                        self.assertFalse(H.acciones(g,t,A.JUGAR_CARTA))
                        self.assertTrue(H.invalida(g,Action.jugar(t.uid)))
                        continue
                    if modo=="totem":
                        x=poner(r,3013,Z.LINEA_APOYO)
                    else:
                        x=poner(r,3200,Z.LINEA_DEFENSA)
                        g._ganar_control(x,j)
                        H.route(g)
                        self.assertEqual(x.controller,j)
                    antes=len(g.state.jugadores[j].castillo)
                    entrar(g,t)
                    H.route(g,prefs=(x.uid,),modes=("desterrar_totem" if modo=="totem" else "barajar_ajenos",))
                    self.assertEqual(x.owner,r)
                    self.assertIs(x.zona,Z.DESTIERRO if modo=="totem" else Z.CASTILLO)
                    self.assertEqual(antes-len(g.state.jugadores[j].castillo),0 if modo=="totem" else 2)

    def test_hasta_cero_legitimo_no_se_bloquea_por_parche_de_umbral(self):
        # Controles independientes de no generalizar TAL0.
        for j in (0,1):
            for n in (3281,3346):
                with self.subTest(j=j,numero=n):
                    r=1-j;g=escena(j)
                    xs=oros(j,8)+oros(r,8)
                    t=poner(j,n,Z.MANO)
                    entrar(g,t)
                    m=d(g,t,r)
                    self.assertFalse(m.objetivos)
                    H.route(g)
                    self.assertTrue(all(c.zona in (Z.RESERVA_ORO,Z.ORO_PAGADO) for c in xs))
                    self.assertIs(t.zona,Z.DESTIERRO if n==3346 else Z.CEMENTERIO)

    def test_poe_pago_virtual_elegible_fijado_en_A_B_no_reembolsado(self):
        # Distinto de lote19 (pago fisico): 2 creditos Talismanes elegibles
        # y 2 Aliados no elegibles; 2 voluntarios, B1 sigue 0.
        for j in (0,1):
            for cancelar in (False,True):
                with self.subTest(j=j,cancelar=cancelar):
                    r=1-j;g=escena(j,0,6)
                    t=poner(j,3330,Z.MANO)
                    an=poner(r,1166,Z.MANO,D)
                    E.generar_oro(g,j,n=2,filtro="Talismanes")
                    E.generar_oro(g,j,n=2,filtro="Aliados")
                    top=[poner(r,n,Z.CASTILLO) for n in (3322,3013,3041,3306,3042,3306,3055)]
                    tope(g,r,top)
                    entrar(g,t)
                    self.assertEqual(tuple(g.elecciones[0].opciones),("0","1","2"))
                    self.assertTrue(H.invalida(g,Action.elegir_opcion("3")))
                    opcion(g,"2")
                    m=d(g,t,r)
                    self.assertEqual(m.coste_b1,0)
                    self.assertEqual(m.coste_pagado,2)
                    self.assertEqual(g.state.jugadores[j].oro_virtual,2)
                    self.assertEqual(pagados(g,j),0)
                    self.assertTrue(all(c.zona is Z.CASTILLO for c in top))
                    self.assertTrue(H.acciones(g,an,A.JUGAR_CARTA))
                    if cancelar:
                        entrar(g,an)
                        H.route(g,prefs=(t.uid,),modes=("anular",))
                    else:
                        H.route(g)
                    self.assertEqual(anulada(g,t),cancelar)
                    self.assertEqual(g.state.jugadores[j].oro_virtual,2)
                    self.assertEqual(sum(c.zona is Z.DESTIERRO for c in top),0 if cancelar else 4)
                    self.assertEqual(len(g.state.jugadores[j].mano),0 if cancelar else 2)


if __name__=="__main__":
    unittest.main()