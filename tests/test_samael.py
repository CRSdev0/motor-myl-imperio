"""#092 Samael: contrato público en A/D/E y efectos desde el juego real."""
from __future__ import annotations

from plantilla_cartas import Action, PlantillaCartas, Zone, colocar, partida, relleno
from myl.engine import GameError
from myl.engine.cards import tiene_exhumar
from tools import laboratorio_ia_estricto as E
from tools.sesion_agente_estricto import SesionEstricta

SAMAEL=92
BARATO=-1
CARO=33
ORO=227


def montar(seed=8200,j=0):
    g=partida(seed)
    for n in (0,1):
        relleno(g,n,Zone.CASTILLO,20,permitir_conectadas=True)
    g.state.turno_de=g.state.activo=j
    g.state.inactivo=1-j
    return g


def elegir(g,uids):
    p=g.elecciones[0];sel=tuple(uids)
    g.aplicar(Action.elegir_cartas(sel));E._auto(g)
    if sel and g.elecciones and g.elecciones[0] is p:
        g.aplicar(Action.elegir_cartas(sel));E._auto(g)


def snapshot(g):
    return E.huella(g),g.rng.getstate(),E._contar_estado(g)


def pase(g):
    g.aplicar(Action.no_responder());E._auto(g)


class Samael092(PlantillaCartas):
    def inicia(self,g,j):
        g.modo_ventana_respuesta="siempre"
        s=colocar(g,j,SAMAEL,Zone.MANO);g.state.oro_de_prueba(j)
        g.aplicar(Action.jugar(s.uid));E._auto(g)
        for actor in (1-j,j):
            self.assertEqual(g.quien_decide(),actor)
            self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
            pase(g)
        p=g.elecciones[0]
        self.assertEqual(p.tipo.value,"opcion","el ETB permitió responder antes del modo")
        self.assertEqual(g.quien_decide(),j)
        self.assertEqual(set(p.opciones), {f"cem_{a}_cast_{b}" for a in ("propio","rival") for b in ("propio","rival")})
        return s

    def modo(self,g,cementerio="propio",castillo="propio"):
        g.aplicar(Action.elegir_opcion(f"cem_{cementerio}_cast_{castillo}"));E._auto(g)

    def declara(self,g,mesa=(),cem=()):
        for suf,uids in ((":samael_mesa",mesa),(":samael_cem_",cem)):
            p=g.elecciones[0]
            if suf in p.clave:
                self.assertEqual(p.minimo,0)
                self.assertEqual(p.maximo,1 if suf==":samael_mesa" else 2)
                elegir(g,uids)
            else:
                self.assertFalse(uids,"desapareció una elección esperada")

    def responde(self,g,j,blancos,cementerio,castillo,entre=None):
        for pos,quien in enumerate((1-j,j)):
            self.assertEqual(g.elecciones[0].tipo.value,"respuesta")
            self.assertEqual(g.quien_decide(),quien)
            o=SesionEstricta(g,quien).observar()
            d=o["responde_a"];self.assertEqual(d["modo"],"samael_desterrar_lote")
            self.assertEqual(d["cementerio_asiento"],cementerio)
            self.assertEqual(d["castillo_asiento"],castillo)
            self.assertEqual(d["cantidad_fondo"],2)
            self.assertEqual(len(d["objetivos_publicos"]),blancos-pos if entre else blancos)
            self.assertNotIn("mano",o["vista"]["jugadores"][1-quien])
            self.assertNotIn("castillo",o["vista"]["jugadores"][castillo])
            pase(g)
            if pos==0 and entre:entre()

    def test_c092_entrada_del_catalogo(self):
        e=self.assert_entrada(SAMAEL,completo_carta=True)
        mod=e["modificadores_coste"][0]
        self.assertEqual((mod["aplica"],mod["efecto"],mod["n"],mod["objetivo"]),
                         ("en_juego","reducir",1,{"quien":"oponentes"}))
        g=montar();self.inicia(g,0)

    def test_c092_tiene_exhumar(self):
        self.assertTrue(tiene_exhumar(colocar(montar(),0,SAMAEL,Zone.MANO)))

    def test_c092_exhumar_permite_jugarlo_del_cementerio(self):
        g=montar();c=colocar(g,0,SAMAEL,Zone.CEMENTERIO);g.state.oro_de_prueba(0)
        self.assertTrue(any(a.via_exhumar for a in g.acciones_legales(0) if a.tipo.name=="JUGAR_CARTA" and a.uid==c.uid))

    def test_c092_etb_destierra_hasta_una_carta_de_coste_1(self):
        g=montar(8203)
        barato=colocar(g,1,BARATO,Zone.LINEA_DEFENSA);caro=colocar(g,1,CARO,Zone.LINEA_DEFENSA)
        oro=colocar(g,1,ORO,Zone.RESERVA_ORO)
        self.inicia(g,0);self.modo(g)
        p=g.elecciones[0]
        self.assertIn(barato.uid,p.candidatos)
        self.assertNotIn(caro.uid,p.candidatos)
        self.assertNotIn(oro.uid,p.candidatos)
        self.declara(g,(barato.uid,))
        self.assertIs(barato.zona,Zone.LINEA_DEFENSA)
        self.responde(g,0,1,0,0)
        self.assertIs(barato.zona,Zone.DESTIERRO)
        self.assertIs(caro.zona,Zone.LINEA_DEFENSA)

    def test_c092_etb_destierra_hasta_dos_de_un_cementerio(self):
        g=montar(8204)
        c=[colocar(g,0,BARATO,Zone.CEMENTERIO) for _ in range(3)]
        ajena=colocar(g,1,BARATO,Zone.CEMENTERIO)
        self.inicia(g,0);self.modo(g)
        if g.elecciones[0].clave.endswith(":samael_mesa"):elegir(g,())
        p=g.elecciones[0]
        self.assertEqual((p.minimo,p.maximo),(0,2))
        self.assertNotIn(ajena.uid,p.candidatos)
        antes=snapshot(g)
        with self.assertRaises(GameError):g.aplicar(Action.elegir_cartas((c[0].uid,ajena.uid)))
        self.assertEqual(snapshot(g),antes)
        self.declara(g,cem=(c[0].uid,c[1].uid))
        self.assertTrue(all(x.zona is Zone.CEMENTERIO for x in c))
        self.responde(g,0,2,0,0)
        self.assertTrue(all(x.zona is Zone.DESTIERRO for x in c[:2]))
        self.assertIs(c[2].zona,Zone.CEMENTERIO)

    def fondo(self,j,quien,seed,solo_una=False):
        g=montar(seed,j)
        p=g.state.jugadores[quien]
        if solo_una:
            while len(p.castillo)>1:g.state.mover(p.castillo[0],Zone.DESTIERRO,razon="fixture_c092")
        b0=len(p.castillo);b1=len(g.state.jugadores[1-quien].castillo)
        elegidas=list(p.castillo)[-2:]
        self.inicia(g,j);self.modo(g,"propio","propio" if quien==j else "rival")
        self.declara(g)
        self.assertEqual(len(p.castillo),b0)
        self.responde(g,j,0,j,quien)
        self.assertEqual(len(p.castillo),b0-len(elegidas))
        self.assertEqual(len(g.state.jugadores[1-quien].castillo),b1)
        self.assertTrue(all(x.zona is Zone.DESTIERRO for x in elegidas))

    def test_c092_etb_destierra_las_dos_del_fondo_del_castillo_propio(self):
        self.fondo(0,0,8205)

    def test_c092_etb_puede_elegir_el_castillo_oponente(self):
        self.fondo(1,0,8207)

    def test_c092_etb_con_una_sola_carta_en_el_fondo_no_falla(self):
        self.fondo(0,0,8208,True)

    def test_c092_una_copia_nueva_no_sustituye_al_blanco_declarado(self):
        g=montar(8209,1)
        b=colocar(g,0,BARATO,Zone.LINEA_DEFENSA)
        self.inicia(g,1);self.modo(g)
        self.declara(g,mesa=(b.uid,))
        def vuelta():
            g.state.mover(b,Zone.CEMENTERIO,razon="fixture_c092")
            g.state.mover(b,Zone.LINEA_DEFENSA,razon="fixture_c092")
        self.responde(g,1,1,1,1,entre=vuelta)
        self.assertIs(b.zona,Zone.LINEA_DEFENSA)

    def test_c092_las_cartas_oponentes_cuestan_un_oro_menos(self):
        g=montar(8206);colocar(g,0,SAMAEL,Zone.LINEA_DEFENSA)
        c=colocar(g,1,CARO,Zone.LINEA_DEFENSA);p=colocar(g,0,CARO,Zone.LINEA_DEFENSA)
        base=g.db.get(c.def_id).coste_oro
        self.assertEqual(g.coste_en_juego(c),base-1)
        self.assertEqual(g.coste_en_juego(p),base)
