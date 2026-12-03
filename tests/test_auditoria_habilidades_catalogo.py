"""Cobertura carta por carta de proteccion y perdida de habilidades.

Este archivo NO duplica las pruebas de comportamiento de cada carta: las
conecta en una matriz explicita y falla si el catalogo incorpora una carta con
estas clausulas sin una prueba dirigida. Tambien ejecuta de forma propia:

* la proteccion real de las 8 cartas que protegen la habilidad;
* la perdida real de #002 y su reimpresion #030 (el resto de perdidas ya tiene
  prueba dirigida en su suite de carta y se referencia en la matriz);
* el contraste A/B de #127.

Las cartas ficticias de los escenarios viven solo en el test; no se anade nada
al catalogo.
"""
from __future__ import annotations

import importlib
import os
import sys
import unittest
import unicodedata
from dataclasses import dataclass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    PlantillaCartas, Zone, colocar, partida, relleno,
)
from myl.engine import continuas as C, efectos as E  # noqa: E402
from myl.engine.game import _cargar_programas  # noqa: E402
from myl.engine.timing import TP  # noqa: E402


def _norm(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto or "")
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return " ".join(texto.lower().split())


FRASES = {
    "protege": (
        "no puede perder su habilidad", "no pueden perder su habilidad",
        "no puede perder la habilidad", "no pueden perder la habilidad",
    ),
    "pierde": (
        "pierde su habilidad", "pierden su habilidad",
        "pierde la habilidad", "pierden la habilidad",
    ),
    "sin_habilidad": (
        "sin habilidad", "sin habilidades", "no tiene habilidad",
        "no tienen habilidad", "no tiene habilidades",
    ),
    "no_usa": (
        "no puede utilizar habilidad", "no pueden utilizar habilidad",
        "no puedes utilizar habilidad", "no puedes usar habilidad",
        "no puede usar habilidad", "no pueden usar habilidad",
        "no puede activar habilidad", "no pueden activar habilidad",
    ),
}


@dataclass(frozen=True)
class Cobertura:
    grupos: tuple[str, ...]
    primitivos: tuple[str, ...]
    pruebas: tuple[tuple[str, str, str], ...]
    pendiente: bool = False


# (modulo, clase, metodo). Cada entrada es una prueba dirigida que ya existe
# en el repositorio o que se define en este mismo archivo.
INVENTARIO: dict[int, Cobertura] = {
    # -- Proteccion contra perder la habilidad -------------------------
    46: Cobertura(("protege",), ("protege",), (
        ("test_libro_revelaciones", "LibroReserva",
         "test_c046_no_pierde_habilidad_en_la_reserva"),)),
    64: Cobertura(("protege",), ("protege",), (
        ("test_el_abismo", "ElAbismo064",
         "test_c064_los_totems_no_pierden_habilidad"),)),
    89: Cobertura(("protege",), ("protege",), (
        ("test_auditoria_habilidades", "PerdidaDeHabilidades",
         "test_autoproteccion_multizona_se_respeta_fuera_del_juego"),)),
    103: Cobertura(("protege", "sin_habilidad"),
                   ("protege", "consume_sin_habilidad"), (
        ("test_contcem", "CartasContcem",
         "test_c103_cementerio_impide_perder_la_habilidad"),
        ("test_contcem", "CartasContcem",
         "test_c103_baraja_hasta_una_sin_habilidad_no_oro"),)),
    117: Cobertura(("protege",), ("protege",), (
        ("test_control_ganar", "Bestia117",
         "test_c117_en_cementerio_protege_solo_de_talismanes_oponentes"),)),
    187: Cobertura(("protege",), ("protege",), (
        ("test_control_ganar", "Hacha187",
         "test_c187_no_puede_perder_su_habilidad"),)),
    224: Cobertura(("protege",), ("protege",), (
        ("test_control_ganar", "AbuSimbel224",
         "test_c224_sus_aliados_no_pueden_perder_la_habilidad"),)),
    262: Cobertura(("protege",), ("protege",), (
        ("test_c262_terminal_p12", "TerminalP12",
         "test_c262_no_pierde_habilidad_por_efecto_oponente"),)),
    # -- Perdida de habilidad -----------------------------------------
    2: Cobertura(("pierde",), ("pierde",), (
        ("test_control_ganar", "Gabriel002",
         "test_c002_gana_control_y_lo_baraja_al_comienzo_del_proximo_turno"),
        ("test_auditoria_habilidades_catalogo", "CatalogoHabilidades",
         "test_c002_y_c030_el_diferido_silencia_antes_de_barajar"),)),
    30: Cobertura(("pierde",), ("pierde",), (
        ("test_auditoria_habilidades_catalogo", "CatalogoHabilidades",
         "test_c002_y_c030_el_diferido_silencia_antes_de_barajar"),)),
    63: Cobertura(("pierde", "sin_habilidad"), ("pierde", "produce_sin_habilidad"), (
        ("test_cartas_F3_silenciar", "Trompeta063",
         "test_c063_continua_el_portador_pierde_su_habilidad"),)),
    134: Cobertura(("pierde",), ("pierde",), (
        ("test_cartas_F3_silenciar", "Azrael134",
         "test_c134_etb_aliado_oponente_pierde_habilidad_y_no_sale_hasta_tu_proximo_turno"),)),
    138: Cobertura(("pierde",), ("pierde",), (
        ("test_cartas_F3_silenciar", "IntervencionDivina138",
         "test_c138_modo_una_carta_de_coste_2_o_menos_pierde_su_habilidad_por_el_turno"),)),
    181: Cobertura(("pierde", "sin_habilidad"), ("pierde", "produce_sin_habilidad"), (
        ("test_cartas_F3_convertir", "Sibila181",
         "test_c181_activada_elegir_tipo_las_cartas_de_ese_tipo_pierden_su_habilidad"),
        ("test_cartas_F3_convertir", "Sibila181",
         "test_c181_etb_convierte_un_oro_oponente_en_un_oro_sin_habilidad"),)),
    191: Cobertura(("pierde",), ("pierde",), (
        ("test_cartas_F3_silenciar", "Malleus191",
         "test_c191_continua_silencia_a_las_nombradas_solo_en_la_reserva"),)),
    202: Cobertura(("pierde",), ("pierde",), (
        ("test_cartas_F3_silenciar", "Xanadu202",
         "test_c202_continua_aliados_de_fuerza_cero_pierden_su_habilidad"),)),
    232: Cobertura(("pierde", "sin_habilidad"), ("pierde", "produce_sin_habilidad"), (
        ("test_cartas_oleada3_ctortal", "ManoDeDestruccion232",
         "test_c232_modo_una_carta_de_coste_4_o_menos_pierde_su_habilidad_y_es_desterrada"),
        ("test_cartas_oleada3_ctortal", "ManoDeDestruccion232",
         "test_c232_modo_convierte_un_oro_oponente_en_un_oro_sin_habilidad"),)),
    242: Cobertura(("pierde",), ("pierde",), (
        ("test_cartas_oleada3_ctortal", "HijoMortal242",
         "test_c242_una_carta_en_juego_pierde_su_habilidad_hasta_tu_proximo_turno"),)),
    269: Cobertura(("pierde",), ("pierde",), (
        ("test_jinete_muerte", "JineteDeLaMuerte269",
         "test_c269_el_barrido_silencia_antes_de_destruir"),)),
    300: Cobertura(("pierde",), ("pierde",), (
        ("test_cartas_oleada3_trigmov", "Lucifer300",
         "test_c300_un_oro_bajo_tu_control_silencia_una_carta"),)),
    302: Cobertura(("pierde",), ("pierde",), (
        ("test_cartas_batchL", "TentacionesDivinas302",
         "test_c302_modo_oro_o_coste_2_pierde_habilidad_hasta_tu_proximo_turno"),)),
    # -- Restriccion de uso (B), no perdida (A) ------------------------
    127: Cobertura(("no_usa",), ("restringe_uso",), (
        ("test_bandido_egipcio", "BandidoEgipcio127",
         "test_c127_prohibe_activar_los_oros_de_ambos_controladores"),)),
    # -- Conversion / entrada «sin habilidad» (B/C) --------------------
    24: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_estirpe_maldita", "EstirpeMaldita",
         "test_c024_entra_como_aliado_fuerza_2_sin_habilidad_conserva_coste"),)),
    42: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_c042_septimo_sello", "SeptimoSello042",
         "test_c042_convierte_un_oro_en_oro_sin_habilidad"),)),
    60: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_estirpe_maldita", "EstirpeMaldita",
         "test_c060_reimpresion_por_cada_y_roba_dos"),
        ("test_estirpe_maldita", "EstirpeMaldita",
         "test_c024_entra_como_aliado_fuerza_2_sin_habilidad_conserva_coste"),)),
    67: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_behemot", "BehemotColosal067",
         "test_c067_activada_pone_un_aliado_del_cementerio_como_bestia"),)),
    90: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_cartas_F3_convertir", "JuanDePatmos090",
         "test_c090_etb_convierte_un_oro_en_un_oro_sin_habilidad"),)),
    97: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_pacto_sangriento", "PactoSangriento",
         "test_c097_convierte_hasta_igualar_y_gana_control"),)),
    115: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_cartas_ecl011", "LibroObras115",
         "test_c115_activa_convierte_el_libro_y_sube_un_oro_oponente"),)),
    122: Cobertura(("sin_habilidad",), ("consume_sin_habilidad",), (
        ("test_valac", "Valac122",
         "test_c122_reduce_por_cada_oro_sin_habilidad_con_minimo_1"),)),
    166: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_canto_serafin", "CantoDeLosSerafin166",
         "test_c166_el_aliado_anulado_entra_bajo_tu_control_sin_habilidad"),)),
    180: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_cartas_F3_convertir", "Shango180",
         "test_c180_activada_convierte_un_aliado_en_un_totem_sin_habilidad"),)),
    193: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_cartas_F3_silenciar", "Expulsar193",
         "test_c193_el_proximo_aliado_o_totem_oponente_entra_sin_habilidad"),)),
    239: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_cartas_A1", "DonDeBelial239",
         "test_c239_activada_paga_la_fuente_sube_otro_oro_y_pone_uno_de_la_mano"),
        ("test_cartas_A1", "DonDeBelial239",
         "test_c239_la_conversion_C_no_la_bloquea_la_proteccion_A"),
        ("test_cartas_A1", "DonDeBelial239",
         "test_c239_si_el_subir_se_previene_no_pone_oro_de_la_mano"),)),
    260: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_cartas_batchL", "SupremaciaKaiju260",
         "test_c260_el_proximo_oro_oponente_entra_sin_habilidad"),)),
    263: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_serafurgia", "Serafurgia263",
         "test_c263_destierra_un_oro_y_convierte_la_carta_oponente"),)),
    275: Cobertura(("sin_habilidad",), ("consume_sin_habilidad",), (
        ("test_cartas_batchL", "AniquilarTitanes275",
         "test_c275_baraja_una_carta_sin_habilidad_que_no_sea_oro"),)),
    277: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_acabar_la_esperanza", "AcabarLaEsperanza",
         "test_c277_convierte_un_oro_en_un_oro_sin_habilidad_y_muestra_oros"),)),
    278: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_cartas_F3_prevenir_8c2", "Duelo",
         "test_c278_busca_en_tu_castillo_y_la_pone_como_oro_sin_habilidad"),)),
    284: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_estrella_kirin", "EstrellaDeKirin284",
         "test_c284_activada_paga_la_fuente_y_convierte_un_aliado_de_coste_2"),)),
    289: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_cartas_F3_convertir_resolver", "LosOlvidados289",
         "test_c289_al_resolverse_se_convierte_en_totem_sin_habilidad_en_mi_linea_de_apoyo"),)),
    293: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_acabar_la_esperanza", "AcabarLaEsperanza",
         "test_c293_entrada_del_catalogo_reimpresion"),
        ("test_acabar_la_esperanza", "AcabarLaEsperanza",
         "test_c277_convierte_un_oro_en_un_oro_sin_habilidad_y_muestra_oros"),)),
    295: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_cartas_F3_prevenir_8c2", "Duelo",
         "test_c278_busca_en_tu_castillo_y_la_pone_como_oro_sin_habilidad"),
        ("test_ecl025", "P2LimitePorNombre",
         "test_278_y_295_comparten_el_uso"),)),
    301: Cobertura(("sin_habilidad",), ("produce_sin_habilidad",), (
        ("test_escritura_sagrada", "EscrituraSagrada301",
         "test_c301_puede_convertirlo_en_oro_sin_habilidad_para_prevenir"),)),
}


def _walk(obj):
    if isinstance(obj, dict):
        yield obj
        for valor in obj.values():
            yield from _walk(valor)
    elif isinstance(obj, (list, tuple)):
        for valor in obj:
            yield from _walk(valor)


def _tiene_primitivo(entrada: dict, primitivo: str) -> bool:
    for d in _walk(entrada):
        if primitivo == "protege":
            if d.get("tipo") == "no_pierde_habilidad" \
                    or d.get("prohibe") == "perder_habilidad":
                return True
        elif primitivo == "pierde":
            if d.get("v") == "perder_habilidad" or d.get("tipo") == "silencia":
                return True
        elif primitivo == "produce_sin_habilidad":
            if d.get("sin_habilidad") is True \
                    or d.get("v") == "entrada_sin_habilidad":
                return True
        elif primitivo == "consume_sin_habilidad":
            filtro = d.get("filtro")
            if isinstance(filtro, str) and "sin_habilidad" in filtro:
                return True
            if isinstance(filtro, (list, tuple)) and any(
                    "sin_habilidad" in str(x) for x in filtro):
                return True
        elif primitivo == "restringe_uso":
            if d.get("prohibe") == "activar":
                return True
    return False


class CatalogoHabilidades(PlantillaCartas):
    @classmethod
    def setUpClass(cls):
        cls.programas = _cargar_programas(cls._db_global())

    @staticmethod
    def _db_global():
        from plantilla_cartas import DB

        return DB

    def _entrada(self, numero: int) -> dict:
        from plantilla_cartas import DB

        d = next(definicion for definicion in DB.all()
                 if int(definicion.numero) == numero)
        return self.programas.get(d.id) or {}

    # 1. Inventario: no hay cartas relevantes fuera de la matriz.
    def test_inventario_del_catalogo_sin_huecos(self):
        from plantilla_cartas import DB

        halladas: dict[int, set[str]] = {}
        for d in DB.all():
            texto = _norm(d.habilidad)
            grupos = {g for g, frases in FRASES.items()
                      if any(f in texto for f in frases)}
            if grupos:
                halladas[int(d.numero)] = grupos
        self.assertEqual(set(halladas), set(INVENTARIO))
        for numero, grupos in halladas.items():
            self.assertTrue(
                grupos <= set(INVENTARIO[numero].grupos),
                f"#{numero:03d}: grupos {grupos} no declarados en la matriz",
            )

    # 2. Cada carta apunta a una prueba dirigida que existe y que L3 ejecuta.
    def test_cada_carta_apunta_a_pruebas_existentes(self):
        from run_all import SUITES

        registradas = {archivo for _nombre, archivo, _limite in SUITES}
        for numero, cobertura in INVENTARIO.items():
            self.assertTrue(cobertura.pruebas, f"#{numero:03d} sin prueba")
            for modulo, clase, metodo in cobertura.pruebas:
                with self.subTest(carta=numero, prueba=f"{modulo}.{clase}.{metodo}"):
                    mod = importlib.import_module(modulo)
                    cls = getattr(mod, clase)
                    self.assertTrue(callable(getattr(cls, metodo)))
                    self.assertIn(
                        f"{modulo}.py", registradas,
                        f"la suite {modulo} no esta registrada en run_all",
                    )

    # 3. El programa/declaraciones de la carta contiene el primitivo esperado.
    def test_cada_carta_declara_el_primitivo_esperado(self):
        for numero, cobertura in INVENTARIO.items():
            if cobertura.pendiente:
                continue
            entrada = self._entrada(numero)
            for primitivo in cobertura.primitivos:
                with self.subTest(carta=numero, primitivo=primitivo):
                    self.assertTrue(
                        _tiene_primitivo(entrada, primitivo),
                        f"#{numero:03d} no declara {primitivo}",
                    )

    # 4. Comportamiento real de las 8 protecciones.
    def _bloquea(self, g, objetivo, fuente=None, jugador_fuente=1):
        antes = C.silenciada(g, objetivo)
        resultado = E.perder_habilidad(
            g, jugador_fuente, carta=objetivo.uid, duracion="turno",
            fuente=fuente,
        )
        self.assertFalse(antes, f"ya estaba silenciada: {objetivo.uid}")
        self.assertEqual(resultado, [], "la proteccion no omitio el efecto")
        self.assertFalse(C.silenciada(g, objetivo))

    def test_proteccion_046_libro_en_reserva(self):
        g = partida(9801)
        libro = colocar(g, 0, 46, Zone.RESERVA_ORO)
        fuente = colocar(g, 1, 77, Zone.LINEA_DEFENSA)
        self._bloquea(g, libro, fuente)

    def test_proteccion_064_abismo_totems(self):
        g = partida(9802)
        colocar(g, 0, 64, Zone.LINEA_APOYO)
        totem = colocar(g, 0, 110, Zone.LINEA_APOYO)
        fuente = colocar(g, 1, 77, Zone.LINEA_DEFENSA)
        self._bloquea(g, totem, fuente)

    def test_proteccion_089_abraham_en_cualquier_zona(self):
        g = partida(9803)
        abraham = colocar(g, 0, 89, Zone.CEMENTERIO)
        fuente = colocar(g, 1, 77, Zone.LINEA_DEFENSA)
        self._bloquea(g, abraham, fuente, jugador_fuente=1)

    def test_proteccion_103_ascenso_desde_cementerio(self):
        g = partida(9804)
        colocar(g, 0, 103, Zone.CEMENTERIO)
        aliado = colocar(g, 0, 77, Zone.LINEA_DEFENSA)
        fuente = colocar(g, 1, 77, Zone.LINEA_DEFENSA)
        self._bloquea(g, aliado, fuente)

    def test_proteccion_117_bestia_solo_talismanes(self):
        g = partida(9805)
        colocar(g, 0, 117, Zone.CEMENTERIO)
        aliado = colocar(g, 0, 77, Zone.LINEA_DEFENSA)
        talisman = colocar(g, 1, 241, Zone.MANO)
        self._bloquea(g, aliado, talisman)

    def test_proteccion_187_hacha(self):
        g = partida(9806)
        hacha = colocar(g, 0, 187, Zone.LINEA_DEFENSA)
        hacha.controller = 0
        fuente = colocar(g, 1, 77, Zone.LINEA_DEFENSA)
        self._bloquea(g, hacha, fuente)

    def test_proteccion_224_abu_simbel(self):
        g = partida(9807)
        colocar(g, 0, 224, Zone.LINEA_APOYO)
        aliado = colocar(g, 0, 77, Zone.LINEA_DEFENSA)
        fuente = colocar(g, 1, 77, Zone.LINEA_DEFENSA)
        self._bloquea(g, aliado, fuente)

    def test_proteccion_262_terminal_en_reserva(self):
        g = partida(9808)
        colocar(g, 0, 262, Zone.RESERVA_ORO)
        aliado = colocar(g, 0, 77, Zone.LINEA_DEFENSA)
        fuente = colocar(g, 1, 77, Zone.LINEA_DEFENSA)
        self._bloquea(g, aliado, fuente)

    # 5. #002/#030: el diferido pierde la habilidad antes de barajar.
    def _gabriel(self, numero, seed):
        g = partida(seed)
        relleno(g, 0, Zone.CASTILLO, 12)
        relleno(g, 1, Zone.CASTILLO, 12)
        gab = colocar(g, 0, numero, Zone.LINEA_DEFENSA)
        presa = colocar(g, 1, 77, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(gab)
        acc = [a for a in g.acciones_legales()
               if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == gab.uid]
        self.assertTrue(acc, "no se ofrece la activada de Gabriel")
        g.aplicar(acc[0])
        if g.elecciones:
            from myl.engine.actions import Action
            g.aplicar(Action.elegir_cartas((presa.uid,)))
        g.state.turno = 2
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        g.state.tp = TP.INICIO_DE_TURNO
        g.auto_avanzar()
        return g, presa

    def test_c002_y_c030_el_diferido_silencia_antes_de_barajar(self):
        for numero, seed in ((2, 9810), (30, 9811)):
            with self.subTest(carta=numero):
                g, presa = self._gabriel(numero, seed)
                self.assertIs(presa.zona, Zone.CASTILLO)
                eventos = [e for e in g.state.log.events
                           if e.tipo == "perder_habilidad"
                           and e.datos.get("carta") == presa.uid]
                self.assertTrue(eventos, "no se registro la perdida")

    # 6. #127: la restriccion B no borra la habilidad.
    def test_c127_restriccion_de_uso_no_es_perdida(self):
        g = partida(9812)
        bandido = colocar(g, 0, 127, Zone.LINEA_DEFENSA)
        g.registrar_habilidades_de(bandido)
        oro = colocar(g, 0, 113, Zone.RESERVA_ORO)
        g.registrar_habilidades_de(oro)
        clave = g.habilidades[oro.def_id]["activadas"][0]["clave"]
        self.assertFalse(g.puede_activar_habilidad(oro, clave)[0])
        self.assertFalse(C.silenciada(g, oro))       # conserva la habilidad (B)
        g.state.mover(bandido, Zone.CEMENTERIO, razon="test")
        self.assertTrue(g.puede_activar_habilidad(oro, clave)[0])
        self.assertFalse(C.silenciada(g, oro))


if __name__ == "__main__":
    unittest.main()
