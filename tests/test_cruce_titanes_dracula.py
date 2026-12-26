"""Regresiones sintéticas de reglas entre Titanes y Drácula, usando cartas reales."""
from __future__ import annotations

import unittest

from myl.engine import Action, ActionType as A, TP, Zone as Z
from myl.engine import continuas as C
from myl.engine.marcos import MarcoHabilidad, MarcoJugada
from tests import test_meta_siete_reparaciones as U
from tests.plantilla_cartas import colocar as V
from tests.plantilla_dracula import colocar_dracula as D
from tests.plantilla_titanes import colocar_titanes as T
from tools import laboratorio_ia_estricto as E
from tools.sesion_agente_estricto import SesionEstricta


def montar(j, oro=7, otro=7):
    g = U.setup(j)
    g.modo_ventana_respuesta = "siempre"
    U.oro(j, oro)
    U.oro(1-j, otro)
    for p in (0, 1):
        for _ in range(8):
            U.carta(V, p, 65, Z.CASTILLO)
    return g


def opciones(g, tipo, uid=None):
    return [a for a in g.acciones_legales(g.quien_decide())
            if a.tipo is tipo and (uid is None or a.uid == uid)]


def hacer(g, a):
    g.aplicar(a)
    E._auto(g)


def marco(g):
    if g.elecciones and g.elecciones[0].tipo.value == "respuesta":
        return g._marco_por_id(g.elecciones[0].marco)
    return None


def hasta(g, guard=None, preferidas=(), modos=()):
    for _ in range(60):
        if guard and guard(g):
            return
        if not g.elecciones:
            if guard:
                raise AssertionError("No se alcanzó la ventana")
            return
        p = g.elecciones[0]
        tipo = p.tipo.value
        if tipo == "respuesta":
            a = Action.no_responder()
        elif tipo == "orden":
            a = opciones(g, A.ELEGIR_ORDEN)[0]
        elif tipo == "opcion":
            ops = opciones(g, A.ELEGIR_OPCION)
            a = next((a for m in modos for a in ops if a.eleccion == m), ops[0])
        else:
            assert tipo == "cartas", (p.clave, tipo)
            ops = opciones(g, A.ELEGIR_CARTAS)
            if p.parametro in {"declaracion_disparadores","declaracion_salida"}:
                a = max(ops, key=lambda a: len(a.uids))
            else:
                a = max(ops, key=lambda a: (sum(u in preferidas for u in a.uids), -len(a.uids)))
        hacer(g, a)
    raise AssertionError("Se agotó la secuencia acotada")


def menu(g, j):
    s = SesionEstricta(g, j)
    o = s.observar()
    if g.quien_decide() != j:
        return s, o, {}
    d = s._decision()
    return s, o, {d.opciones[r["id"]]: r for r in o.get("opciones", [])}


class CruceTitanesDracula(unittest.TestCase):
    def test_c4240_suspende_aura_y_restriccion_del_cementerio_actual(self):
        from tests.plantilla_libertadores import colocar_libertadores as L

        for j in (0, 1):
            with self.subTest(j=j):
                g = montar(j)
                k = 1-j
                g.state.turno = 6
                ambos = [U.carta(D, i, 1094, Z.LINEA_DEFENSA) for i in (j, k)]
                fuerza = [g.fuerza_efectiva(c) for c in ambos]
                gusano = U.carta(D, j, 1121, Z.DESTIERRO)
                hain = U.carta(L, k, 2209, Z.DESTIERRO)
                for c in (gusano, hain):
                    g.state.mover(c, Z.CEMENTERIO, razon="fixture_c4240_captura_cementerio")
                    g.registrar_habilidades_de(c)
                materia = U.carta(T, j, 4240, Z.MANO)
                self.assertEqual([g.fuerza_efectiva(c) for c in ambos],
                                 [max(0, n-1) for n in fuerza])
                for i in (j, k):
                    self.assertTrue(C.restricciones_sobre_jugador(g, i, "buscar_en_castillos"))
                hacer(g, opciones(g, A.JUGAR_CARTA, materia.uid)[0])
                hasta(g)
                self.assertIs(materia.zona, Z.CEMENTERIO)
                self.assertEqual(len(g.state.jugadores[j].mano), 1)
                self.assertTrue(C.silenciada(g, gusano))
                self.assertTrue(C.silenciada(g, hain))
                self.assertEqual([g.fuerza_efectiva(c) for c in ambos], fuerza)
                for i in (j, k):
                    self.assertFalse(C.restricciones_sobre_jugador(g, i, "buscar_en_castillos"))
                # Checkpoint de vigencia sin depender de otras acciones del turno.
                g.state.turno += 1
                self.assertFalse(C.silenciada(g, gusano))
                self.assertEqual([g.fuerza_efectiva(c) for c in ambos],
                                 [max(0, n-1) for n in fuerza])
                for i in (j, k):
                    self.assertTrue(C.restricciones_sobre_jugador(g, i, "buscar_en_castillos"))

    def test_c1008_y_c1027_juegan_totem_cementerio_no_anulable(self):
        for j in (0, 1):
            for numero in (1008, 1027):
                with self.subTest(j=j, numero=numero):
                    g = montar(j)
                    van = U.carta(D, j, numero, Z.MANO)
                    totem = U.carta(T, j, 4093, Z.CEMENTERIO)
                    sheut = U.carta(T, 1-j, 4253, Z.MANO)
                    hacer(g, opciones(g, A.JUGAR_CARTA, van.uid)[0])
                    hasta(g, lambda g: isinstance(marco(g), MarcoJugada)
                          and marco(g).uid == totem.uid and g.quien_decide() == 1-j,
                          (totem.uid,), ("cementerio",))
                    m = marco(g)
                    self.assertEqual(m.coste_pagado, 0)
                    self.assertFalse(g.puede_anular_marco(m, sheut)[0])
                    self.assertEqual(opciones(g, A.JUGAR_CARTA, sheut.uid), [])
                    hasta(g)
                    self.assertTrue(totem.zona.en_juego)
                    self.assertIs(sheut.zona, Z.MANO)

    def test_c1006_y_c1025_mostrar_para_jugar_no_abre_colapso(self):
        for j in (0, 1):
            for numero in (1006, 1025):
                with self.subTest(j=j, numero=numero):
                    g = montar(j)
                    vlad = U.carta(D, j, numero, Z.MANO)
                    dai = U.carta(T, j, 4038, Z.CASTILLO)
                    pc = g.state.jugadores[j].castillo
                    pc.remove(dai)
                    pc.appendleft(dai)
                    col = U.carta(T, 1-j, 4052, Z.MANO)
                    hacer(g, opciones(g, A.JUGAR_CARTA, vlad.uid)[0])
                    hasta(g, lambda g: isinstance(marco(g), MarcoHabilidad)
                          and marco(g).fuente == vlad.uid and g.quien_decide() == 1-j,
                          (dai.uid,))
                    self.assertEqual(opciones(g, A.JUGAR_CARTA, col.uid), [])
                    hasta(g, preferidas=(dai.uid,))
                    self.assertTrue(dai.zona.en_juego)
                    self.assertEqual(g.busquedas_de_jugador(j), 0)

    def test_c1014_no_protege_totem_ni_talisman_con_exhumar(self):
        for j in (0, 1):
            g = montar(j)
            sar = U.carta(D, 1-j, 1014, Z.RESERVA_ORO)
            lucy = U.carta(D, 1-j, 1073, Z.CEMENTERIO)
            king = U.carta(D, 1-j, 1084, Z.CEMENTERIO)
            acabar = U.carta(T, 1-j, 4031, Z.CEMENTERIO)
            perla = U.carta(T, j, 4054, Z.RESERVA_ORO)
            self.assertTrue(sar.zona.en_juego)
            self.assertFalse(g.puede_desterrar(lucy, fuente=perla, controlador=j))
            self.assertTrue(g.puede_desterrar(king, fuente=perla, controlador=j))
            self.assertTrue(g.puede_desterrar(acabar, fuente=perla, controlador=j))

    def test_c1034_gana_restriccion_sin_convertir_en_ambos_asientos(self):
        for j in (0, 1):
            g = montar(j)
            sar = U.carta(D, j, 1034, Z.RESERVA_ORO)
            U.carta(D, j, 1042, Z.LINEA_DEFENSA)  # Solomonari
            a = U.carta(T, j, 4260, Z.LINEA_DEFENSA)
            antes = [x["clave"] for x in g._activadas_de(a)]
            copia = g.state.identidad_copia(a)
            act = next(x for x in opciones(g, A.ACTIVAR_HABILIDAD, sar.uid)
                       if g._activadas_de(sar)[x.objetivo].get("opcion") == "no_barajado")
            self.assertIn(act, menu(g, j)[2])
            hacer(g, act)
            hasta(g, preferidas=(a.uid,))
            self.assertTrue(C.restricciones_sobre(g, a, "ser_barajado"))
            self.assertIsNone(a.conversion)
            self.assertEqual(copia, g.state.identidad_copia(a))
            self.assertEqual(antes, [x["clave"] for x in g._activadas_de(a)])

    def test_c1121_transformacion_previene_ambos_extremos_del_castillo(self):
        for j in (0, 1):
            for extremo in ("tope", "fondo"):
                with self.subTest(j=j, extremo=extremo):
                    g = montar(j)
                    gusano = U.carta(D, j, 1121, Z.MANO)
                    trans = U.carta(T, 1-j, 4027, Z.MANO)
                    target = U.carta(T, 1-j, 4066, Z.CASTILLO)
                    p = g.state.jugadores[1-j]
                    hacer(g, opciones(g, A.JUGAR_CARTA, gusano.uid)[0])
                    hacer(g, Action.elegir_opcion(extremo))
                    if g.quien_decide() == j:
                        hacer(g, Action.no_responder())
                    antes = set(c.uid for c in p.castillo)
                    hacer(g, opciones(g, A.JUGAR_CARTA, trans.uid)[0])
                    hasta(g, preferidas=(target.uid,), modos=("jugador",))
                    self.assertIs(trans.zona, Z.DESTIERRO)
                    self.assertTrue(antes-set(c.uid for c in p.castillo) <= {target.uid})
                    self.assertFalse(antes & {c.uid for c in p.destierro})

    def test_c1029_modo_y_busqueda_privados_hasta_su_ventana(self):
        for j in (0, 1):
            g = montar(j)
            hijos = U.carta(D, j, 1029, Z.MANO)
            oro = U.carta(D, 1-j, 1034, Z.DESTIERRO)
            U.carta(T, 1-j, 4244, Z.CASTILLO)
            hacer(g, opciones(g, A.JUGAR_CARTA, hijos.uid)[0])
            self.assertIsNotNone(marco(g))
            self.assertIsNone(menu(g, 1-j)[1]["responde_a"].get("modo"))
            hasta(g, lambda g: bool(g.elecciones and g.elecciones[0].clave.startswith("buscar:")))
            s, obs, tickets = menu(g, j)
            self.assertEqual(set(tickets), set(opciones(g, A.ELEGIR_CARTAS)))
            self.assertFalse(menu(g, 1-j)[1].get("eleccion", {}).get("candidatas"))
            viejo = next(iter(tickets.values()))["id"]
            hasta(g, lambda g: bool(g.elecciones and
                g.elecciones[0].clave == "hijos_bonus_al_resolver"))
            m = Action.elegir_opcion("oro_y_robar")
            s_act, o_act, menu_act = menu(g, j)
            self.assertEqual({a.eleccion for a in menu_act}, {"solo_buscar", "oro_y_robar", "jugar"})
            self.assertFalse(menu(g,1-j)[2])
            self.assertEqual(E._rpc(s_act, o_act, "elegir", id=menu_act[m]["id"])["tipo"], "aplicada")
            hasta(g, preferidas=(oro.uid,))
            self.assertIs(oro.zona, Z.ORO_PAGADO)
            self.assertFalse(menu(g, j)[1].get("eleccion", {}).get("candidatas"))
            huella = (E.huella(g), g.rng.getstate(), len(g.log.events))
            self.assertNotEqual(E._rpc(s, obs, "elegir", id=viejo)["tipo"], "aplicada")
            self.assertEqual((E.huella(g), g.rng.getstate(), len(g.log.events)), huella)



    def test_c1071_juega_la_copia_buscada_sin_sustituirla(self):
        for j in (0, 1):
            g = montar(j)
            fuente = U.carta(D, j, 1071, Z.MANO)
            otra = U.carta(D, j, 1071, Z.MANO)
            exacta = U.carta(D, j, 1071, Z.CASTILLO)
            hacer(g, opciones(g, A.JUGAR_CARTA, fuente.uid)[0])
            hasta(g, lambda g: isinstance(marco(g), MarcoJugada)
                  and marco(g).uid == exacta.uid, (exacta.uid,), ("rival",))
            self.assertEqual(marco(g).coste_pagado, 0)
            self.assertIs(otra.zona, Z.MANO)
            hasta(g)
            self.assertTrue(exacta.zona.en_juego)
            self.assertIs(otra.zona, Z.MANO)

    def test_c1071_no_juega_una_captura_que_salio_y_volvio_a_mano(self):
        from myl.engine import efectos
        g = montar(0)
        fuente = U.carta(D, 0, 1071, Z.LINEA_DEFENSA)
        otra = U.carta(D, 0, 1071, Z.MANO)
        exacta = U.carta(D, 0, 1071, Z.CASTILLO)
        k = "novias_buscada"
        g._registros_pasos[(fuente.uid,k)] = {"abierto":True, "movs":[]}
        g.state.mover(exacta,Z.MANO,razon="fixture_busqueda")
        reg = g._registros_pasos[(fuente.uid,k)]
        reg["abierto"] = False
        self.assertEqual(reg["movs"][0]["identidad_copia"],exacta.identidad_copia)
        g.state.mover(exacta,Z.CEMENTERIO,razon="fixture_sale")
        g.state.mover(exacta,Z.MANO,razon="fixture_reingresa")
        self.assertFalse(efectos.jugar(
            g,0,fuente=fuente,carta={"paso":k,"de_zona":"castillo","a_zona":"mano"},sin_coste=True
        )["movida"])
        self.assertIs(exacta.zona,Z.MANO)
        self.assertIs(otra.zona,Z.MANO)
        self.assertFalse(g.elecciones)

    def test_c1016_y_c1166_destierro_del_talisman_antes_de_responder(self):
        from myl.engine import efectos
        for j in (0, 1):
            g = montar(j)
            lucy = U.carta(D,j,1016,Z.MANO)
            malo = U.carta(D,1-j,1166,Z.MANO)
            test = U.carta(T,j,4066,Z.LINEA_DEFENSA)
            pago_no_relacionado = U.carta(T,j,4050,Z.MANO)
            efectos.ganar_control(g,1-j,carta=test.uid,a="jugador")
            hacer(g,opciones(g,A.JUGAR_CARTA,lucy.uid)[0])
            hacer(g,Action.elegir_opcion("control"))
            if g.elecciones[0].tipo.value=="cartas":
                hacer(g,Action.elegir_cartas((test.uid,)))
            self.assertEqual(marco(g).uid,lucy.uid)
            self.assertIs(lucy.zona,Z.DESTIERRO)
            self.assertIsNotNone(marco(g).coste_pagado)
            if g.quien_decide()==j:
                hacer(g,Action.no_responder())
            hacer(g,opciones(g,A.JUGAR_CARTA,malo.uid)[0])
            if g.elecciones[0].tipo.value=="cartas":
                hacer(g,Action.elegir_cartas((lucy.uid,)))
            self.assertEqual(marco(g).uid,malo.uid)
            self.assertIs(malo.zona,Z.DESTIERRO)
            hasta(g)
            self.assertIs(lucy.zona,Z.DESTIERRO)
            self.assertIs(malo.zona,Z.DESTIERRO)
            self.assertEqual(test.controller,1-j)
            self.assertIs(pago_no_relacionado.zona,Z.MANO)

    def test_c1233_c4048_previene_salida_y_conserva_el_silencio(self):
        from tests.test_chestnut_barrido import _Dados
        from tests.test_lote_dracula_104 import ofertas
        for j in (0,1):
            g=montar(j)
            s=U.carta(D,1-j,1233,Z.LINEA_APOYO)
            a=U.carta(T,1-j,4244,Z.LINEA_DEFENSA)
            b=U.carta(T,1-j,4139,Z.LINEA_DEFENSA)
            x=U.carta(T,j,4048,Z.MANO)
            g.rng._r=_Dados(g.rng._r,[4])
            hacer(g,opciones(g,A.JUGAR_CARTA,x.uid)[0])
            act=next(x for x in ofertas(g,s,jugador=1-j) if f" #{a.uid} (" in x.eleccion)
            self.assertEqual(g.rng._r.valores,[4])
            hacer(g,act)
            if Action.elegir_opcion("terminar_declaraciones") in opciones(g,A.ELEGIR_OPCION):
                hacer(g,Action.elegir_opcion("terminar_declaraciones"))
            hasta(g)
            self.assertTrue(a.zona.en_juego)
            self.assertTrue(C.silenciada(g,a))
            self.assertIs(b.zona,Z.CASTILLO)

    def test_c1012_terminal_impide_rival_pero_no_mirar_propio(self):
        for j in (0,1):
            g=montar(j)
            loc=U.carta(D,j,1012,Z.MANO)
            U.carta(T,1-j,4096,Z.RESERVA_ORO)
            tran=U.carta(T,1-j,4027,Z.MANO)
            cartas=list(g.state.jugadores[1-j].castillo)[:3]
            hacer(g,opciones(g,A.JUGAR_CARTA,loc.uid)[0])
            ops=opciones(g,A.ELEGIR_OPCION)
            self.assertNotIn(Action.elegir_opcion("castillo_rival"),ops)
            if ops:
                hacer(g,Action.elegir_opcion("castillo_propio"))
            if g.quien_decide()==j:
                hacer(g,Action.no_responder())
            self.assertEqual(opciones(g,A.JUGAR_CARTA,tran.uid),[])
            hasta(g,modos=("destierro",))
            self.assertTrue(all(c.zona is Z.CASTILLO for c in cartas))

    def test_terminal_pan_tercera_busqueda_no_se_ejecuta_tras_reanudar(self):
        for j in (0, 1):
            g=montar(j,oro=12)
            U.carta(T,1-j,4096,Z.RESERVA_ORO)
            mina=U.carta(D,j,1007,Z.MANO)
            x=U.carta(T,j,4056,Z.CASTILLO)
            pan=U.carta(D,j,1212,Z.RESERVA_ORO)
            totem=U.carta(T,j,4127,Z.CASTILLO)
            pulso=U.carta(T,j,4046,Z.MANO)
            buscables=tuple(U.carta(T,j,n,Z.CASTILLO) for n in (4066,4244,4038))
            hacer(g,opciones(g,A.JUGAR_CARTA,mina.uid)[0])
            hasta(g,preferidas=(x.uid,))
            self.assertEqual(g.busquedas_de_jugador(j),1)
            hacer(g,opciones(g,A.ACTIVAR_HABILIDAD,pan.uid)[0])
            hasta(g,lambda h:isinstance(marco(h),MarcoJugada)
                  and marco(h).uid==totem.uid and h.quien_decide()==1-j,(totem.uid,))
            hasta(g,preferidas=(totem.uid,))
            self.assertEqual(g.busquedas_de_jugador(j),2)
            self.assertTrue(totem.zona.en_juego)
            self.assertIs(pan.zona,Z.ORO_PAGADO)
            momento=len(g.log.events)
            hacer(g,opciones(g,A.JUGAR_CARTA,pulso.uid)[0])
            hasta(g,preferidas=tuple(x.uid for x in buscables))
            self.assertEqual(g.busquedas_de_jugador(j),2)
            log=g.log.events[momento:]
            self.assertTrue(any(e.tipo=="buscar_bloqueado" and e.datos.get("motivo")=="limite_turno" for e in log))
            self.assertTrue(any(e.tipo=="robar" and e.jugador==j for e in log))

    def test_conde_declara_castillo_y_permite_responder_sin_perder_furia(self):
        from myl.engine.keywords import KW_FURIA
        for j in (0, 1):
            for n in (1009,1028):
                g=montar(j)
                conde=U.carta(D,j,n,Z.LINEA_DEFENSA)
                a=U.carta(T,j,4066,Z.LINEA_DEFENSA)
                tr=U.carta(T,1-j,4027,Z.MANO)
                buffer=tuple(U.carta(T,1-j,k,Z.CASTILLO) for k in (4244,4046))
                mod=next(x for x in opciones(g,A.ACTIVAR_HABILIDAD,conde.uid)
                    if g._activadas_de(conde)[x.objetivo].get("opcion")=="furia_rival")
                self.assertIn(mod,menu(g,j)[2])
                hacer(g,mod)
                if g.elecciones[0].tipo.value=="cartas":
                    hacer(g,Action.elegir_cartas((a.uid,)))
                if g.quien_decide()==j:
                    hacer(g,Action.no_responder())
                self.assertEqual(menu(g,1-j)[1]["responde_a"]["modo"],"conde_furia_rival")
                self.assertTrue(menu(g,1-j)[1]["responde_a"]["objetivos_publicos"])
                hacer(g,opciones(g,A.JUGAR_CARTA,tr.uid)[0])
                hasta(g,modos=("jugador",))
                self.assertTrue(C.keywords_con_auras(g,a)&KW_FURIA)
                self.assertTrue(all(x.zona is not Z.DESTIERRO for x in buffer))



    def test_lobo_no_bloquea_blanco_barato_si_falta_oro_para_el_mayor(self):
        from myl.engine import efectos as Fx
        for j in (0, 1):
            for lobo_num in (1001, 1020):
                for hay_peaje in (False, True):
                    with self.subTest(j=j, lobo=lobo_num, oro=1 + int(hay_peaje)):
                        g = montar(j, oro=1 + int(hay_peaje))
                        U.carta(D, 1-j, lobo_num, Z.LINEA_DEFENSA)
                        alto = U.carta(T, 1-j, 4244, Z.LINEA_DEFENSA)
                        bajo = U.carta(T, 1-j, 4139, Z.LINEA_DEFENSA)
                        t = U.carta(T, j, 4031, Z.MANO)
                        Fx.modificar_fuerza(g, 1-j, carta=alto.uid, n=8, duracion="permanente")
                        hacer(g, opciones(g, A.JUGAR_CARTA, t.uid)[0])
                        self.assertEqual(alto.uid in g.elecciones[0].candidatos, hay_peaje)
                        self.assertIn(bajo.uid, g.elecciones[0].candidatos)
                        esperado = alto if hay_peaje else bajo
                        otro = bajo if hay_peaje else alto
                        hacer(g, Action.elegir_cartas((esperado.uid,)))
                        self.assertIsInstance(marco(g), MarcoJugada)
                        self.assertEqual(marco(g).coste_pagado, 1 + int(hay_peaje))
                        Fx.modificar_fuerza(g, 1-j, carta=otro.uid, n=25, duracion="permanente")
                        hasta(g)
                        self.assertTrue(esperado.conversion)
                        self.assertFalse(otro.conversion)

    def test_novias_de_apuntar_al_castillo_rival_a_prevenir_el_destierro(self):
        for j in (0, 1):
            for propio in (False, True):
                with self.subTest(j=j, propio=propio):
                    g = montar(j)
                    nov = U.carta(D, j, 1071, Z.LINEA_DEFENSA)
                    tr = U.carta(T, 1-j, 4027, Z.MANO)
                    g.state.tp = TP.DECLARAR_ATAQUE
                    hacer(g, Action.atacar((nov.uid,)))
                    hasta(g, lambda h: bool(h.elecciones
                          and set(h.elecciones[0].opciones)=={"propio","rival"}))
                    a = Action.elegir_opcion("propio" if propio else "rival")
                    self.assertIn(a, menu(g, j)[2])
                    hacer(g, a)
                    hasta(g, lambda h: isinstance(marco(h),MarcoHabilidad)
                          and marco(h).fuente==nov.uid and h.quien_decide()==1-j)
                    _, vista_d, ops = menu(g, 1-j)
                    self.assertEqual(vista_d["responde_a"]["asiento_castillo"], j if propio else 1-j)
                    acts = opciones(g, A.JUGAR_CARTA, tr.uid)
                    self.assertEqual(len(acts), int(not propio))
                    if acts:
                        self.assertIn(acts[0], ops)
                        hacer(g, acts[0])
                        hasta(g, modos=("jugador",))
                        self.assertIs(tr.zona,Z.DESTIERRO)



    def test_romualdito_paga_conversion_aunque_signo_cancele_la_prevencion(self):
        for j in (0, 1):
            for imp in (4057, 4290, 4298):
                with self.subTest(j=j, signo=imp):
                    g=montar(j)
                    ac=U.carta(T,j,4031,Z.MANO)
                    rom=U.carta(D,1-j,1187,Z.RESERVA_ORO)
                    objetivo=U.carta(D,1-j,1073,Z.LINEA_DEFENSA)
                    signo=U.carta(T,j,imp,Z.RESERVA_ORO)
                    hacer(g,opciones(g,A.JUGAR_CARTA,ac.uid)[0])
                    if g.elecciones[0].tipo.value=="cartas":
                        hacer(g,Action.elegir_cartas((objetivo.uid,)))
                    hasta(g,lambda h:isinstance(marco(h),MarcoJugada)
                          and marco(h).uid==ac.uid and h.quien_decide()==1-j)
                    hacer(g,opciones(g,A.ACTIVAR_HABILIDAD,rom.uid)[0])
                    if g.elecciones[0].tipo.value=="cartas":
                        hacer(g,Action.elegir_cartas((objetivo.uid,)))
                    hasta(g,lambda h:isinstance(marco(h),MarcoHabilidad)
                          and marco(h).fuente==rom.uid and h.quien_decide()==j)
                    self.assertTrue(rom.conversion)
                    elegir=opciones(g,A.ACTIVAR_HABILIDAD,signo.uid)[0]
                    self.assertIn(elegir,menu(g,j)[2])
                    hacer(g,elegir)
                    hasta(g,preferidas=(rom.uid,))
                    self.assertTrue(rom.conversion)
                    self.assertTrue(signo.conversion)
                    self.assertTrue(objetivo.conversion)

if __name__ == "__main__":
    unittest.main()
