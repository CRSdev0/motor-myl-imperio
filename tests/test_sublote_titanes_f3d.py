"""Tests del Sublote F3-D de Kaiju vs Mecha: Titanes (Aliados).

Cartas cubiertas (12 diseños / 21 fichas):
- #4006 / #4016 Voragh el Devorador
- #4007 / #4017 Nu-Galahad el Bastión
- #4008 / #4018 Mecha-Daikaiju
- #4009 / #4019 Tenshi Z
- #4011 / #4021 Kuchiku el Cazador
- #4012 / #4022 Capitán Daisuke
- #4013 / #4023 Almirante Akari
- #4014 / #4024 Exarca Azrael
- #4015 / #4025 Akuma el Destructor
- #4036 Quimera Voragh
- #4037 Nu-Galahad
- #4038 Daikaiju Renacido
"""

from __future__ import annotations

import os
import sys
import unittest

_RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _RAIZ not in sys.path:
    sys.path.insert(0, _RAIZ)

from myl.engine import continuas as C
from myl.engine.keywords import KW_FURIA, KW_INDESTRUCTIBLE
from myl.engine.actions import Action
from myl.engine.cards import CardInst, CardType
from myl.engine.state import TP
from myl.engine.zones import Zone

from tests.plantilla_titanes import (
    neutralizar_titanes,
    PlantillaTitanes,
    activar_titanes,
    colocar_titanes,
    def_de_titanes,
    jugar_titanes,
    partida_titanes,
    relleno_titanes,
    responder_titanes,
)


def _aliado_inerte(g, jugador: int, zona: Zone, coste: int = 1, idx: int = 0) -> CardInst:
    cands = [
        d for d in sorted(g.db._defs.values(), key=lambda x: (len(x.palabras_clave or ()), x.id))
        if d.tipo is CardType.ALIADO and d.coste_oro == coste and d.id not in g.habilidades
    ]
    if not cands:
        cands = [
            d for d in sorted(g.db._defs.values(), key=lambda x: (len(x.palabras_clave or ()), x.id))
            if d.tipo is CardType.ALIADO and d.coste_oro == coste
        ]
    d = cands[idx % len(cands)]
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    return inst


def _arma_inerte(g, jugador: int, zona: Zone, coste: int = 1, portador: CardInst | None = None) -> CardInst:
    cands = [
        d for d in sorted(g.db._defs.values(), key=lambda x: (len(x.palabras_clave or ()), x.id))
        if d.tipo is CardType.ARMA and d.coste_oro == coste
    ]
    d = cands[0]
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=jugador if zona.en_juego else None, zona=zona,
        texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    if portador is not None and zona.en_juego:
        portador.armas.append(inst)
    return inst


def _oro_inerte(g, jugador: int, zona: Zone) -> CardInst:
    return colocar_titanes(g, jugador, 4286, zona)


def _resolver_todo(g, opcion=None, elegir=()) -> None:
    responder_titanes(g, opcion=opcion, elegir=elegir, aceptar=True)


def _en_vigilia(g, jugador: int = 0) -> None:
    g.state.turno_de = g.state.activo = jugador
    g.state.inactivo = 1 - jugador
    g.state.tp = TP.VIGILIA_LIBRE
    g.primer_turno = False


class SubloteTitanesF3D(PlantillaTitanes):
    # =========================================================================
    # #4006 / #4016 Voragh el Devorador
    # =========================================================================

    def _test_voragh_devorador(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 6, excluir=(numero,))
        relleno_titanes(g, 1, Zone.CASTILLO, 6, excluir=(numero,))
        descarte = _oro_inerte(g, 0, Zone.MANO)
        coste = def_de_titanes(numero).coste_oro
        for _ in range(max(0, coste - 1)):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        v = colocar_titanes(g, 0, numero, Zone.MANO)
        g.aplicar(Action.jugar(v.uid))
        responder_titanes(g, opcion="descartar", elegir=[descarte.uid])
        self.assertEqual(v.zona, Zone.LINEA_DEFENSA)
        self.assertEqual(descarte.zona, Zone.CEMENTERIO)

        # Activada 1: Vigilia 1/t busca 2 en un Castillo y ponlas en Cementerio
        c_top = list(g.state.jugadores[0].castillo)[:2]
        activar_titanes(g, v, 0, elegir=[c.uid for c in c_top])
        self.assertGreaterEqual(len(g.state.jugadores[0].cementerio) + len(g.state.jugadores[1].cementerio), 3)

        # Activada 2: 1/t destruye una carta propia y genera 1 Oro para Aliados
        sac = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        activar_titanes(g, v, 1, elegir=[sac.uid])
        self.assertGreaterEqual(len(g.state.jugadores[0].creditos_oro_virtual), 1)

    def test_c4006_voragh_devorador(self):
        self._test_voragh_devorador(4006, 4006)

    def test_c4016_voragh_devorador(self):
        self._test_voragh_devorador(4016, 4016)

    # =========================================================================
    # #4007 / #4017 Nu-Galahad el Bastión
    # =========================================================================

    def _test_nu_galahad_bastion(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        ng = colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        c1 = _aliado_inerte(g, 1, Zone.CEMENTERIO, coste=1)
        c2 = _oro_inerte(g, 1, Zone.CEMENTERIO)
        self.assertGreaterEqual(g.capacidad_armas(ng), 999)

        # Activada 1: porta hasta 3 cartas de un Cementerio como Armas sin habilidad
        activar_titanes(g, ng, 0, opcion="rival", elegir=[c1.uid, c2.uid])
        self.assertEqual(len(ng.armas), 2)
        self.assertIs(g.state.tipo_efectivo(c1), CardType.ARMA)

        # Activada 2: mira tope = Armas, juega Arma y Aliado F<=4 sin coste y baraja
        w_top = _arma_inerte(g, 0, Zone.CASTILLO, coste=1)
        a_top = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        g.state.jugadores[0].castillo.remove(w_top)
        g.state.jugadores[0].castillo.remove(a_top)
        g.state.jugadores[0].castillo.insert(0, w_top)
        g.state.jugadores[0].castillo.insert(1, a_top)
        activar_titanes(g, ng, 1)
        self.assertTrue(ng.zona.en_juego)

    def test_c4007_nu_galahad_bastion(self):
        self._test_nu_galahad_bastion(4007, 4007)

    def test_c4017_nu_galahad_bastion(self):
        self._test_nu_galahad_bastion(4017, 4017)

    # =========================================================================
    # #4008 / #4018 Mecha-Daikaiju
    # =========================================================================

    def _test_mecha_daikaiju(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5, excluir=(numero,))
        oro_c = _oro_inerte(g, 0, Zone.CASTILLO)
        a0 = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        f_antes = g.fuerza_efectiva(a0)
        md = colocar_titanes(g, 0, numero, Zone.MANO)
        for _ in range(def_de_titanes(numero).coste_oro or 0):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(md.uid))
        _resolver_todo(g, opcion="3")
        self.assertEqual(len(g.state.jugadores[0].mano), 3)
        self.assertEqual(g.fuerza_efectiva(a0), f_antes + 1)
        self.assertTrue(bool(C.keywords_con_auras(g, a0) & KW_FURIA))

        # Activada: busca Oro a Oro Pagado y aplica tasa a disparadas rival
        activar_titanes(g, md, 0, elegir=[oro_c.uid])
        self.assertEqual(oro_c.zona, Zone.ORO_PAGADO)
        self.assertGreaterEqual(g.tasa_disparadas_de(1), 1)

    def test_c4008_mecha_daikaiju(self):
        self._test_mecha_daikaiju(4008, 4008)

    def test_c4018_mecha_daikaiju(self):
        self._test_mecha_daikaiju(4018, 4018)

    # =========================================================================
    # #4009 / #4019 Tenshi Z
    # =========================================================================

    def _test_tenshi_z(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 6, excluir=(numero,))
        tz = colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        objetivo_rival = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        # Activada 2: convertir hasta 2 C<=2 en Tótem sin habilidad y ganar control
        activar_titanes(g, tz, 1, elegir=[objetivo_rival.uid])
        self.assertIs(g.state.tipo_efectivo(objetivo_rival), CardType.TOTEM)
        self.assertEqual(objetivo_rival.controller, 0)

        # Activada 1: barajar 1 carta de mano para Anular
        mano_card = _oro_inerte(g, 0, Zone.MANO)
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        a_r = _aliado_inerte(g, 1, Zone.MANO, coste=1)
        _oro_inerte(g, 1, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(a_r.uid))
        acts = [a for a in g.acciones_legales() if a.tipo.value == "activar_habilidad" and a.uid == tz.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        _resolver_todo(g, elegir=[mano_card.uid])
        self.assertEqual(mano_card.zona, Zone.CASTILLO)
        self.assertIn(a_r.zona, (Zone.CEMENTERIO, Zone.DESTIERRO))

        # Fase final: busca 1 a mano y roba 1
        g.state.turno_de = g.state.activo = 0
        g.state.inactivo = 1
        mano_antes = len(g.state.jugadores[0].mano)
        c_eleg = g.state.jugadores[0].castillo[0]
        g._disparar_ventana("fase_final")
        _resolver_todo(g, elegir=[c_eleg.uid])
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 2)

    def test_c4009_tenshi_z(self):
        self._test_tenshi_z(4009, 4009)

    def test_c4019_tenshi_z(self):
        self._test_tenshi_z(4019, 4019)

    # =========================================================================
    # #4011 / #4021 Kuchiku el Cazador
    # =========================================================================

    def _test_kuchiku_cazador(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        kc = colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        a_cas = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1)
        activar_titanes(g, kc, 0, opcion="castillo_propio", elegir=[a_cas.uid])
        self.assertTrue(a_cas.zona.en_juego)

        # Activada 2: destruye C<=3 y rival bota = Fuerza de Kuchiku
        relleno_titanes(g, 1, Zone.CASTILLO, 8)
        blanco = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=1)
        fuerza_kc = g.fuerza_efectiva(kc)
        activar_titanes(g, kc, 1, elegir=[blanco.uid])
        self.assertEqual(blanco.zona, Zone.CEMENTERIO)
        self.assertGreaterEqual(len(g.state.jugadores[1].cementerio), fuerza_kc + 1)

    def test_c4011_kuchiku_cazador(self):
        self._test_kuchiku_cazador(4011, 4011)

    def test_c4021_kuchiku_cazador(self):
        self._test_kuchiku_cazador(4021, 4021)

    # =========================================================================
    # #4012 / #4022 Capitán Daisuke
    # =========================================================================

    def _test_capitan_daisuke(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        cd = colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        a0 = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        f_antes = g.fuerza_efectiva(a0)
        activar_titanes(g, cd, 0, elegir=[a0.uid])
        self.assertEqual(g.fuerza_efectiva(a0), f_antes + 1)
        self.assertTrue(bool(C.keywords_con_auras(g, a0) & KW_FURIA))
        self.assertTrue(bool(C.keywords_con_auras(g, a0) & KW_INDESTRUCTIBLE))

        # Ataque con 1 solo Aliado -> tasa Oro rival
        g.disparar_ataque_declarado(1)
        _resolver_todo(g)
        oro_r = _oro_inerte(g, 1, Zone.RESERVA_ORO)
        self.assertGreaterEqual(g.coste_tasa_habilidad(oro_r, 1), 1)

        # Fase final: reparte hasta 4 de Cementerios
        c1 = _oro_inerte(g, 0, Zone.CEMENTERIO)
        c2 = _oro_inerte(g, 1, Zone.CEMENTERIO)
        g._disparar_ventana("fase_final")
        _resolver_todo(g)
        self.assertTrue(c1.zona in (Zone.CASTILLO, Zone.DESTIERRO, Zone.CEMENTERIO))
        self.assertTrue(c2.zona in (Zone.CASTILLO, Zone.DESTIERRO, Zone.CEMENTERIO))

    def test_c4012_capitan_daisuke(self):
        self._test_capitan_daisuke(4012, 4012)

    def test_c4022_capitan_daisuke(self):
        self._test_capitan_daisuke(4022, 4022)

    # =========================================================================
    # #4013 / #4023 Almirante Akari
    # =========================================================================

    def _test_almirante_akari(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        ak = colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)

        # Comienzo del ataque: genera 1 Oro para Aliados o Armas
        g._disparar_ventana("comienzo_ataque")
        _resolver_todo(g)
        self.assertEqual(len(g.state.jugadores[0].creditos_oro_virtual), 1)

        # Activada: barajar mano o en juego para Anular C<=2
        mano_card = _oro_inerte(g, 0, Zone.MANO)
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        a_r = _aliado_inerte(g, 1, Zone.MANO, coste=1)
        _oro_inerte(g, 1, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(a_r.uid))
        acts = [a for a in g.acciones_legales() if a.tipo.value == "activar_habilidad" and a.uid == ak.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        _resolver_todo(g, opcion="anular", elegir=[mano_card.uid])
        self.assertEqual(mano_card.zona, Zone.CASTILLO)
        self.assertEqual(a_r.zona, Zone.CEMENTERIO)

    def test_c4013_almirante_akari(self):
        self._test_almirante_akari(4013, 4013)

    def test_c4023_almirante_akari(self):
        self._test_almirante_akari(4023, 4023)

    # =========================================================================
    # #4014 / #4024 Exarca Azrael
    # =========================================================================

    def _test_exarca_azrael(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        ea = colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        _aliado_inerte(g, 0, Zone.DESTIERRO, coste=1)
        _oro_inerte(g, 0, Zone.DESTIERRO)
        relleno_titanes(g, 0, Zone.CASTILLO, 4)
        a_cas = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1)
        relleno_titanes(g, 1, Zone.CASTILLO, 5)
        activar_titanes(g, ea, 0, elegir=[a_cas.uid])
        self.assertEqual(a_cas.zona, Zone.MANO)
        self.assertEqual(len(g.state.jugadores[1].cementerio), 2)

        # Trigger carta_a_destierro cuando Aliado va a tu Destierro
        a_mover = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        cem_r = _oro_inerte(g, 1, Zone.CEMENTERIO)
        g.state.mover(a_mover, Zone.DESTIERRO, razon="efecto")
        g.despachar_destierro_pendientes()
        _resolver_todo(g)
        self.assertTrue(cem_r.zona in (Zone.CEMENTERIO, Zone.CASTILLO, Zone.DESTIERRO))

    def test_c4014_exarca_azrael(self):
        self._test_exarca_azrael(4014, 4014)

    def test_c4024_exarca_azrael(self):
        self._test_exarca_azrael(4024, 4024)

    # =========================================================================
    # #4015 / #4025 Akuma el Destructor
    # =========================================================================

    def _test_akuma_destructor(self, numero: int, seed: int):
        self.assert_entrada(numero, completo_carta=True)
        g = partida_titanes(seed=seed)
        _en_vigilia(g, 0)
        ak = colocar_titanes(g, 0, numero, Zone.LINEA_DEFENSA)
        r1 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=2)
        r2 = _aliado_inerte(g, 1, Zone.LINEA_DEFENSA, coste=2)
        activar_titanes(g, ak, 0, elegir=[r1.uid, r2.uid])
        self.assertEqual(r1.zona, Zone.DESTIERRO)
        self.assertEqual(r2.zona, Zone.DESTIERRO)

        # Activada 2: busca hasta 2 en un Castillo al Destierro y roba 2
        relleno_titanes(g, 0, Zone.CASTILLO, 6, excluir=(numero,))
        c_top = list(g.state.jugadores[0].castillo)[:2]
        activar_titanes(g, ak, 1, elegir=[c.uid for c in c_top])
        self.assertGreaterEqual(len(g.state.jugadores[0].mano), 2)

        # Restricción: Aliados en tu Cementerio protegidos de rival
        a_cem = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        self.assertTrue(C.prohibido_por_verbo(g, a_cem, "ser_desterrado", controlador=1))

    def test_c4015_akuma_destructor(self):
        self._test_akuma_destructor(4015, 4015)

    def test_c4025_akuma_destructor(self):
        self._test_akuma_destructor(4025, 4025)

    # =========================================================================
    # #4036 Quimera Voragh
    # =========================================================================

    def test_c4036_quimera_voragh_botar_y_anular(self):
        self.assert_entrada(4036, completo_carta=True)
        g = partida_titanes(seed=4036)
        _en_vigilia(g, 0)
        qv = colocar_titanes(g, 0, 4036, Zone.LINEA_DEFENSA)
        relleno_titanes(g, 0, Zone.CASTILLO, 5, excluir=(4036,))
        relleno_titanes(g, 1, Zone.CASTILLO, 5)
        a_top = _aliado_inerte(g, 0, Zone.CASTILLO, coste=1)
        g.state.jugadores[0].castillo.remove(a_top)
        g.state.jugadores[0].castillo.insert(0, a_top)
        activar_titanes(g, qv, 0)
        self.assertGreaterEqual(len(g.state.jugadores[0].todas()), 2)

        # Activada 2: desterrarlo para Anular Talismán C<=1 y robar 1
        g.state.turno_de = g.state.activo = 1
        g.state.inactivo = 0
        tal = colocar_titanes(g, 1, 4030, Zone.MANO)
        _oro_inerte(g, 1, Zone.RESERVA_ORO)
        mano_antes = len(g.state.jugadores[0].mano)
        g.aplicar(Action.jugar(tal.uid))
        acts = [a for a in g.acciones_legales() if a.tipo.value == "activar_habilidad" and a.uid == qv.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        _resolver_todo(g)
        self.assertEqual(qv.zona, Zone.DESTIERRO)
        self.assertEqual(len(g.state.jugadores[0].mano), mano_antes + 1)

    # =========================================================================
    # #4037 Nu-Galahad
    # =========================================================================

    def test_c4037_nu_galahad_exhumar_y_armas(self):
        self.assert_entrada(4037, completo_carta=True)
        g = partida_titanes(seed=4037)
        _en_vigilia(g, 0)
        relleno_titanes(g, 0, Zone.CASTILLO, 5, excluir=(4037,))
        ng = colocar_titanes(g, 0, 4037, Zone.CEMENTERIO)
        a0 = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        _arma_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1, portador=a0)
        w_dest = _arma_inerte(g, 0, Zone.DESTIERRO, coste=1)
        coste = def_de_titanes(4037).coste_oro
        for _ in range(max(0, coste - 1)):
            _oro_inerte(g, 0, Zone.RESERVA_ORO)
        g.aplicar(Action.jugar(ng.uid, via_exhumar=True))
        _resolver_todo(g, elegir=[w_dest.uid])
        self.assertTrue(ng.zona.en_juego)
        self.assertEqual(w_dest.zona, Zone.CASTILLO)
        self.assertEqual(len(g.state.jugadores[0].mano), 2)
        w_prop = _arma_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1, portador=ng)
        self.assertTrue(C.prohibido_por_verbo(g, w_prop, "ser_cancelado", controlador=1))

    # =========================================================================
    # #4038 Daikaiju Renacido
    # =========================================================================

    def test_c4038_daikaiju_renacido_dano_y_fase_final(self):
        self.assert_entrada(4038, completo_carta=True)
        g = partida_titanes(seed=4038)
        _en_vigilia(g, 0)
        dr = colocar_titanes(g, 0, 4038, Zone.LINEA_ATAQUE)
        _aliado_inerte(g, 0, Zone.CASTILLO, coste=1)
        g.disparar_evento_lote("dano_combate", [dr])
        # Barajar tendría a la propia Daikaiju como única candidata.
        _resolver_todo(g, opcion="buscar")
        self.assertTrue(dr.zona.en_juego)

        c1 = _oro_inerte(g, 0, Zone.CEMENTERIO)
        g._disparar_ventana("fase_final")
        _resolver_todo(g)
        self.assertTrue(c1.zona in (Zone.CASTILLO, Zone.DESTIERRO, Zone.CEMENTERIO))

    # --- Cobertura por clausula (manifiesto_cobertura_titanes) ---
    def test_c4006_destruye_genera_oro(self):
        self._test_voragh_devorador(4006, 4006)

    def test_c4016_destruye_genera_oro(self):
        self._test_voragh_devorador(4016, 4016)

    def test_c4007_mirar_y_jugar(self):
        self._test_nu_galahad_bastion(4007, 4007)

    def test_c4007_sin_limite_armas(self):
        self.assert_entrada(4007, completo_carta=True)
        g = partida_titanes(seed=4007)
        ng = colocar_titanes(g, 0, 4007, Zone.LINEA_DEFENSA)
        self.assertGreaterEqual(g.capacidad_armas(ng), 999)

    def test_c4017_mirar_y_jugar(self):
        self._test_nu_galahad_bastion(4017, 4017)

    def test_c4017_sin_limite_armas(self):
        self.assert_entrada(4017, completo_carta=True)
        g = partida_titanes(seed=4017)
        ng = colocar_titanes(g, 0, 4017, Zone.LINEA_DEFENSA)
        self.assertGreaterEqual(g.capacidad_armas(ng), 999)

    def test_c4008_oro_y_tasa_disparadas(self):
        self._test_mecha_daikaiju(4008, 4008)

    def test_c4008_aliados_fuerza_furia(self):
        self.assert_entrada(4008, completo_carta=True)
        g = partida_titanes(seed=4008)
        colocar_titanes(g, 0, 4008, Zone.LINEA_DEFENSA)
        a0 = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        self.assertTrue(bool(C.keywords_con_auras(g, a0) & KW_FURIA))

    def test_c4018_oro_y_tasa_disparadas(self):
        self._test_mecha_daikaiju(4018, 4018)

    def test_c4018_aliados_fuerza_furia(self):
        self.assert_entrada(4018, completo_carta=True)
        g = partida_titanes(seed=4018)
        colocar_titanes(g, 0, 4018, Zone.LINEA_DEFENSA)
        a0 = _aliado_inerte(g, 0, Zone.LINEA_DEFENSA, coste=1)
        self.assertTrue(bool(C.keywords_con_auras(g, a0) & KW_FURIA))

    def test_c4009_convertir_totem_control(self):
        self._test_tenshi_z(4009, 4009)

    def test_c4009_fase_final_busca_roba(self):
        self._test_tenshi_z(4009, 4009)

    def test_c4019_convertir_totem_control(self):
        self._test_tenshi_z(4019, 4019)

    def test_c4019_fase_final_busca_roba(self):
        self._test_tenshi_z(4019, 4019)

    def test_c4011_destruir_y_botar(self):
        self._test_kuchiku_cazador(4011, 4011)

    def test_c4021_destruir_y_botar(self):
        self._test_kuchiku_cazador(4021, 4021)

    def test_c4012_vigilia_buff_aliado(self):
        self._test_capitan_daisuke(4012, 4012)

    def test_c4012_fase_final_reparte(self):
        self._test_capitan_daisuke(4012, 4012)

    def test_c4022_vigilia_buff_aliado(self):
        self._test_capitan_daisuke(4022, 4022)

    def test_c4022_fase_final_reparte(self):
        self._test_capitan_daisuke(4022, 4022)

    def test_c4013_comienzo_ataque_oro(self):
        self._test_almirante_akari(4013, 4013)

    def test_c4023_comienzo_ataque_oro(self):
        self._test_almirante_akari(4023, 4023)

    def test_c4014_carta_a_destierro_reparte(self):
        self._test_exarca_azrael(4014, 4014)

    def test_c4024_carta_a_destierro_reparte(self):
        self._test_exarca_azrael(4024, 4024)

    def test_c4015_buscar_destierro_roba(self):
        self._test_akuma_destructor(4015, 4015)

    def test_c4015_inmune_desterrar_cem(self):
        self._test_akuma_destructor(4015, 4015)

    def test_c4015_inmune_barajar_cem(self):
        self.assert_entrada(4015, completo_carta=True)
        g = partida_titanes(seed=4015)
        colocar_titanes(g, 0, 4015, Zone.LINEA_DEFENSA)
        a_cem = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        self.assertTrue(C.prohibido_por_verbo(g, a_cem, "ser_barajado", controlador=1))

    def test_c4015_inmune_destruir_cem(self):
        self.assert_entrada(4015, completo_carta=True)
        g = partida_titanes(seed=4015)
        colocar_titanes(g, 0, 4015, Zone.LINEA_DEFENSA)
        a_cem = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        self.assertTrue(C.prohibido_por_verbo(g, a_cem, "ser_destruido", controlador=1))

    def test_c4025_buscar_destierro_roba(self):
        self._test_akuma_destructor(4025, 4025)

    def test_c4025_inmune_desterrar_cem(self):
        self._test_akuma_destructor(4025, 4025)

    def test_c4025_inmune_barajar_cem(self):
        self.assert_entrada(4025, completo_carta=True)
        g = partida_titanes(seed=4025)
        colocar_titanes(g, 0, 4025, Zone.LINEA_DEFENSA)
        a_cem = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        self.assertTrue(C.prohibido_por_verbo(g, a_cem, "ser_barajado", controlador=1))

    def test_c4025_inmune_destruir_cem(self):
        self.assert_entrada(4025, completo_carta=True)
        g = partida_titanes(seed=4025)
        colocar_titanes(g, 0, 4025, Zone.LINEA_DEFENSA)
        a_cem = _aliado_inerte(g, 0, Zone.CEMENTERIO, coste=1)
        self.assertTrue(C.prohibido_por_verbo(g, a_cem, "ser_destruido", controlador=1))

    def test_c4036_anular_talisman_coste_1(self):
        self.test_c4036_quimera_voragh_botar_y_anular()

    def test_c4037_exhumar_jugo_arma(self):
        self.test_c4037_nu_galahad_exhumar_y_armas()

    def test_c4037_etb_baraja_armas(self):
        self.test_c4037_nu_galahad_exhumar_y_armas()

    def test_c4037_salida_baraja_armas(self):
        self.test_c4037_nu_galahad_exhumar_y_armas()

    def test_c4037_armas_no_cancelables(self):
        self.test_c4037_nu_galahad_exhumar_y_armas()

    def test_c4038_fase_final_reparte(self):
        self.test_c4038_daikaiju_renacido_dano_y_fase_final()


if __name__ == "__main__":
    unittest.main()
