import unittest
from myl.agentes.perfil_mesa_laboratorio import anotar_mesa_por_asiento
from myl.engine.vista_jugador import proyectar_asiento
from myl.engine.efectos import convertir, conceder_estado
from myl.engine import Zone as Z
from tests.test_titanes_pulso_mixto import escena,poner


def carta(g,c,j,lab=True):
 v=proyectar_asiento(g,j)
 if lab:anotar_mesa_por_asiento(g,v)
 r=v.por_uid.get(c.uid)
 return next((k for z in v.documento["jugadores"] for k in z["mesa_y_zonas"]
              if k["ref"]==r),{})


class EstadosPublicosLab(unittest.TestCase):
 def test_estados_publicos_en_ambos_lados_sin_mostrar_fecha_ni_fuente(self):
    g=escena(0)
    z=poner(g,0,4067,Z.LINEA_DEFENSA)
    i=poner(g,1,2096,Z.LINEA_DEFENSA)
    self.assertNotIn("estados_publicos_vigentes",carta(g,z,0))
    self.assertNotIn("estados_publicos_vigentes",carta(g,i,0))
    convertir(g,1,carta=z.uid,a="mismo_tipo",sin_habilidad=True)
    conceder_estado(g,0,estado="no_bloquea",carta=i.uid)
    for j in (0,1):
        self.assertEqual(carta(g,z,j)["estados_publicos_vigentes"],["sin_habilidad_por_conversion"])
        self.assertEqual(carta(g,i,j)["estados_publicos_vigentes"],["no_puede_bloquear_por_estado"])
        self.assertNotIn("estados_publicos_vigentes",carta(g,z,j,False))
        self.assertNotIn("estados_publicos_vigentes",carta(g,i,j,False))
    g.state.mover(i,Z.CEMENTERIO,razon="sale_fixture")
    g.state.mover(i,Z.LINEA_DEFENSA,razon="nueva_copia_fixture")
    self.assertNotIn("estados_publicos_vigentes",carta(g,i,0))
