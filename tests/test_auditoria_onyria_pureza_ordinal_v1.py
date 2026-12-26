"""Native regression for scoped activation context rejection before ordinal.
Fixtures mirror C21/C26. The preflight must not reject the original legal
activation or alter RNG, state, log, ordinal, even on obsolete mode index.
No external audit files required.
"""
import unittest
from myl.engine import ActionType as A, GameError, Zone as Z, TP
from tools import laboratorio_ia_estricto as E
from plantilla_onyria import colocar_onyria as N
from test_auditoria_onyria_costes_publicos_v1 import scene,put,acts

def setup(j,n):
    g=scene(j,oro=4,otro=4)
    for x in (j,1-j):
        a=put(x,3123,Z.LINEA_DEFENSA);put(x,3018,Z.LINEA_DEFENSA)
        w=put(x,3012,Z.LINEA_DEFENSA);a.armas.append(w.uid)
        put(x,3116,Z.LINEA_APOYO);put(x,3306,Z.RESERVA_ORO)
        for i in (3018,3012,3306):put(x,i,Z.MANO)
        for i in (3123,3029,3012):put(x,i,Z.CEMENTERIO)
        for i in (3123,3012):put(x,i,Z.DESTIERRO)
        put(x,3123,Z.CASTILLO)
    c=put(j,n,Z.MANO)
    g.state.mover(c,Z.LINEA_DEFENSA,razon="fixture_superficie")
    c.turno_entrada_juego=g.state.turno-1;g.registrar_habilidades_de(c)
    return g,c
def sig(g):
    return (E.huella(g),g.rng.getstate(),E._contar_estado(g),len(g.log.events),
            g._criterio_secuencia_accion,g._criterio_accion_actual,g._criterio_jugador_accion_actual)
def action(g,c,index):
    return next(a for a in acts(g,c,A.ACTIVAR_HABILIDAD) if (a.objetivo or 0)==index)

class PurezaOrdinalOnyria(unittest.TestCase):
    def reject(self,g,a):
        before=sig(g)
        self.assertNotIn(a,g.acciones_legales(g.quien_decide()))
        self.assertEqual(before,sig(g))
        with self.assertRaises(GameError):g.aplicar(a)
        self.assertEqual(before,sig(g))
    def test_cthulhu_indices_expiran(self):
        for j in (0,1):
            for n in (3009,3169):
                for i in (1,2,3):
                    with self.subTest(j=j,impresion=n,indice=i):
                        g,c=setup(j,n);a=action(g,c,i)
                        g.state.mover(c,Z.CEMENTERIO,razon="fixture_pureza_superficie_fuente_invalida")
                        self.assertGreaterEqual(i,len(g._activadas_de(c)))
                        self.reject(g,a)
                        g,c=setup(j,n);a=action(g,c,i);g.aplicar(a)
    def test_monstruo_contexto_simple(self):
        for j in (0,1):
            for n in (3001,3161):
                for kind in ("zona","actor","timing","positivo"):
                    with self.subTest(j=j,impresion=n,contexto=kind):
                        g,c=setup(j,n);a=action(g,c,0)
                        if kind=="positivo":
                            g.aplicar(a);continue
                        if kind=="zona":
                            g.state.mover(c,Z.CEMENTERIO,razon="fixture_pureza_superficie_fuente_invalida")
                        elif kind=="actor":
                            st=g.state;st.turno_de=1-j;st.activo=1-j;st.inactivo=j
                            st.prioridad=1-j;st.tp=TP.VIGILIA_LIBRE;st.ventana_fase=None
                        else:
                            g.state.tp=TP.DECLARAR_ATAQUE;g.state.ventana_fase=None
                        self.reject(g,a)