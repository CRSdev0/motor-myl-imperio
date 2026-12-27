"""F4 D.COSTE / D.MOSTRAR: #286 Angelus.

Un test por cláusula:

* al entrar, muestra las cinco primeras cartas de tu Castillo y pone UNA carta
  cualquiera en tu Mano;
* o pone DOS cartas, pero solo Armas y/o Tótems;
* en el modo de dos no se ofrecen las cartas que no son Arma/Tótem;
* el resto permanece en el Castillo en su orden, sin barajar;
* con dos o más Armas/Tótems, Anular o Desterrar tus Armas/Tótems cuesta un
  Oro adicional (recargo por ACCIÓN, no por objetivo);
* sin dos o más Armas/Tótems no hay recargo.

Interpretación de IA (EDE), no ruling oficial. AMB-116.
"""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from plantilla_cartas import (  # noqa: E402
    Action, CardType, PlantillaCartas, TP, Zone, colocar, definicion_libre,
    eventos, partida, poner_oro_en_reserva,
)

P0, P1 = 0, 1
ANGELUS = 286


def montar(seed):
    g = partida(seed)
    g.primer_turno = False
    g.state.turno = 2
    g.state.turno_de = g.state.activo = P0
    g.state.inactivo = P1
    g.state.tp = TP.VIGILIA_LIBRE
    return g


def cartas(g, jugador, zona):
    return list(g.state.jugadores[jugador].zona(zona))


def jugar_angelus(g):
    ang = colocar(g, P0, ANGELUS, Zone.MANO)
    poner_oro_en_reserva(g, ang)
    return ang


def preparar_cinco(g):
    """Dos Armas, un Tótem y dos Aliados en el tope del Castillo de P0."""
    armas = []
    for _ in range(2):
        d = definicion_libre(g, CardType.ARMA)
        armas.append(colocar(g, P0, d.numero, Zone.CASTILLO))
    d = definicion_libre(g, CardType.TOTEM)
    totem = colocar(g, P0, d.numero, Zone.CASTILLO)
    aliados = []
    for _ in range(2):
        d = definicion_libre(g, CardType.ALIADO)
        aliados.append(colocar(g, P0, d.numero, Zone.CASTILLO))
    return armas, totem, aliados


def escena_recargo(g, *, dos=True, controlador=P0):
    """Angelus y (si ``dos``) dos Armas/Tótems controlados por P0."""
    colocar(g, controlador, ANGELUS, Zone.RESERVA_ORO)
    usadas = []
    if dos:
        for tipo in (CardType.ARMA, CardType.TOTEM):
            d = definicion_libre(g, tipo, excluir=usadas)
            usadas.append(d.id)
            colocar(g, controlador, d.numero, Zone.LINEA_APOYO)
    return usadas


def escena_anular(g, *, dos=True, oro=2):
    """P0 juega un Tótem; P1 tiene un anulador fixture y ``oro`` Oros."""
    g.modo_ventana_respuesta = "siempre"
    escena_recargo(g, dos=dos)
    d_nuevo = definicion_libre(g, CardType.TOTEM, coste=1)
    nuevo = colocar(g, P0, d_nuevo.numero, Zone.MANO)
    g.state.oro_de_prueba(P0)

    d_anul = definicion_libre(g, CardType.TALISMAN, coste=1)
    anul = colocar(g, P1, d_anul.numero, Zone.MANO)
    g.habilidades[d_anul.id] = {
        "nombre": "Fixture anulador",
        "resolucion_talisman": {
            "objetivos_declaracion": [
                {"clave": "j", "clase": "jugada_en_curso", "de": "cualquiera"},
            ],
            "programa": [{"v": "anular", "params": {"carta": {"ref": "j"}}}],
            "respuesta": {"categoria": "anular"},
        },
        "completo": False, "completo_carta": False,
    }
    for _ in range(oro):
        g.state.oro_de_prueba(P1)
    return nuevo, anul


def escena_desterrar(g, *, dos=True, oro=2):
    """P1 activa un desterrador fixture sobre un Arma de P0."""
    usadas = escena_recargo(g, dos=dos)
    d_arma = definicion_libre(g, CardType.ARMA, excluir=usadas, coste_min=1)
    usadas.append(d_arma.id)
    objetivo = colocar(g, P0, d_arma.numero, Zone.LINEA_APOYO)

    g.state.turno_de = g.state.activo = P1
    g.state.inactivo = P0
    g.state.tp = TP.VIGILIA_LIBRE

    d_f = definicion_libre(g, CardType.TOTEM, excluir=usadas)
    fuente = colocar(g, P1, d_f.numero, Zone.LINEA_APOYO)
    g.habilidades[d_f.id] = {
        "nombre": "Fixture desterrador",
        "activadas": [{
            "clave": "activada:fixture_desterrar",
            "texto": "Una vez por turno: Destierra una carta.",
            "coste": {"tipo": "oro", "n": 1},
            "objetivos_declaracion": [{
                "clave": "carta", "clase": "carta", "zonas": ["en_juego"],
                "de": "cualquiera", "n": 1, "minimo": 1,
            }],
            "programa": [
                {"v": "desterrar", "params": {"carta": {"ref": "carta"}}},
            ],
        }],
        "completo": False, "completo_carta": False,
    }
    g.registrar_habilidades_de(fuente)
    for _ in range(oro):
        g.state.oro_de_prueba(P1)
    return fuente, objetivo


def pasar_ventanas(g, limite=10):
    for _ in range(limite):
        if not g.elecciones or g.elecciones[0].tipo.value != "respuesta":
            return
        g.aplicar(Action.no_responder())


class Angelus286(PlantillaCartas):
    # ------------------------------------------------------------------
    # Entrada del catálogo
    # ------------------------------------------------------------------
    def test_c286_entrada_del_catalogo(self):
        # Pendiente de decisi?n del usuario: el modo se elige tras mostrar
        # (AMB-116) y el recargo usa AMB-117, ninguna canonizada.
        e = self.assert_entrada(ANGELUS, completo_carta=False)
        self.assertTrue(e.get("pendiente"))
        etb = e["programa"][0]
        self.assertEqual(etb["evento"], "etb")
        self.assertEqual(etb["v"], "mostrar_y_elegir")
        self.assertEqual(etb["params"]["n"], 5)
        self.assertEqual(etb["params"]["zona"], "castillo_propio")
        modos = {m["id"]: m for m in etb["params"]["modos"]}
        self.assertEqual(modos["una"]["n"], 1)
        self.assertNotIn("filtro", modos["una"])
        self.assertEqual(modos["dos"]["n"], 2)
        self.assertEqual(modos["dos"]["filtro"]["tipo"], ["Arma", "Tótem"])
        cont = {c["clave"]: c for c in e["continuas"]}
        rec = cont["cont:angelus_recargo_anular_desterrar"]["efectos"][0]
        self.assertEqual(rec["tipo"], "recargo_accion")
        self.assertEqual(rec["n"], 1)
        self.assertEqual(rec["verbos"], ["anular", "desterrar"])
        self.assertEqual(rec["tipos"], ["arma", "totem"])
        self.assertEqual(rec["minimo"], 2)

    # ------------------------------------------------------------------
    # ETB: muestra cinco y una carta cualquiera
    # ------------------------------------------------------------------
    def test_c286_etb_muestra_cinco_y_permite_una_carta_cualquiera(self):
        g = montar(286601)
        armas, totem, aliados = preparar_cinco(g)
        original = [c.uid for c in cartas(g, P0, Zone.CASTILLO)]
        ang = jugar_angelus(g)
        self.assertIs(ang.zona, Zone.RESERVA_ORO)
        self.assertEqual(
            len([e for e in eventos(g, "mostrar_carta")]), 5)

        modo = g.elecciones[0]
        self.assertEqual(modo.tipo.value, "opcion")
        self.assertEqual(set(modo.opciones), {"una", "dos"})
        g.aplicar(Action.elegir_opcion("una"))

        eleccion = g.elecciones[0]
        self.assertEqual(eleccion.tipo.value, "cartas")
        self.assertEqual((eleccion.minimo, eleccion.maximo), (1, 1))
        self.assertEqual(set(eleccion.candidatos), set(original))

        elegida = aliados[0]
        g.aplicar(Action.elegir_cartas((elegida.uid,)))
        self.assertIs(elegida.zona, Zone.MANO)
        self.assertEqual(
            [c.uid for c in cartas(g, P0, Zone.CASTILLO)],
            [u for u in original if u != elegida.uid],
        )

    # ------------------------------------------------------------------
    # ETB: dos, solo Armas/Tótems
    # ------------------------------------------------------------------
    def test_c286_etb_permite_dos_solo_si_son_armas_o_totems(self):
        g = montar(286602)
        armas, totem, aliados = preparar_cinco(g)
        jugar_angelus(g)
        g.aplicar(Action.elegir_opcion("dos"))

        eleccion = g.elecciones[0]
        self.assertEqual((eleccion.minimo, eleccion.maximo), (2, 2))
        self.assertEqual(
            set(eleccion.candidatos),
            {armas[0].uid, armas[1].uid, totem.uid},
        )
        g.aplicar(Action.elegir_cartas((armas[0].uid, totem.uid)))
        self.assertIs(armas[0].zona, Zone.MANO)
        self.assertIs(totem.zona, Zone.MANO)
        self.assertIs(armas[1].zona, Zone.CASTILLO)
        self.assertTrue(all(a.zona is Zone.CASTILLO for a in aliados))

    def test_c286_etb_el_modo_de_dos_no_ofrece_cartas_ajenas(self):
        g = montar(286603)
        armas, totem, aliados = preparar_cinco(g)
        jugar_angelus(g)
        g.aplicar(Action.elegir_opcion("dos"))
        candidatos = set(g.elecciones[0].candidatos)
        for carta in aliados:
            self.assertNotIn(carta.uid, candidatos)
        self.assertEqual(
            candidatos, {armas[0].uid, armas[1].uid, totem.uid})

    # ------------------------------------------------------------------
    # El resto queda en el Castillo, sin barajar
    # ------------------------------------------------------------------
    def test_c286_el_resto_queda_en_el_castillo_sin_barajar(self):
        g = montar(286604)
        armas, totem, aliados = preparar_cinco(g)
        original = [c.uid for c in cartas(g, P0, Zone.CASTILLO)]
        rng_antes = g.rng.getstate()
        jugar_angelus(g)
        g.aplicar(Action.elegir_opcion("una"))
        elegida = original[2]
        g.aplicar(Action.elegir_cartas((elegida,)))

        self.assertEqual(
            [c.uid for c in cartas(g, P0, Zone.CASTILLO)],
            [u for u in original if u != elegida],
        )
        self.assertEqual(g.rng.getstate(), rng_antes)
        self.assertEqual(eventos(g, "barajar"), [])
        resuelto = eventos(g, "mostrar_resuelto")[-1]
        self.assertEqual(resuelto.datos["n_reveladas"], 5)
        self.assertFalse(resuelto.datos["barajado"])
        final = eventos(g, "mostrar_y_elegir_resuelto")[-1]
        self.assertFalse(final.datos["barajado"])
        self.assertEqual(final.datos["resto"], [u for u in original
                                                if u != elegida])

    # ------------------------------------------------------------------
    # Recargo por ACCIÓN: con dos o más Armas/Tótems
    # ------------------------------------------------------------------
    def test_c286_con_dos_armas_o_totems_anular_o_desterrar_cuesta_mas(self):
        g = montar(286605)
        escena_recargo(g, dos=True)
        arma = cartas(g, P0, Zone.LINEA_APOYO)[1]
        aliado = colocar(g, P0, definicion_libre(
            g, CardType.ALIADO).numero, Zone.LINEA_DEFENSA)
        self.assertEqual(g.recargo_accion_max(P1, ("anular",)), 1)
        self.assertEqual(g.recargo_accion_max(P1, ("destruir",)), 0)
        self.assertEqual(
            g.recargo_por_accion(
                P1, [{"verbo": "anular", "objetos": (arma,)}]), 1)
        self.assertEqual(
            g.recargo_por_accion(
                P1, [{"verbo": "desterrar", "objetos": (arma,)}]), 1)
        self.assertEqual(
            g.recargo_por_accion(
                P1, [{"verbo": "destruir", "objetos": (arma,)}]), 0)
        self.assertEqual(
            g.recargo_por_accion(
                P1, [{"verbo": "anular", "objetos": (aliado,)}]), 0)
        # El recargo no grava al propio controlador de Angelus.
        self.assertEqual(g.recargo_accion_max(P0, ("anular",)), 0)
        self.assertEqual(g.recargo_por_accion(
            P0, [{"verbo": "anular", "objetos": (arma,)}]), 0)

    def test_c286_sin_dos_armas_o_totems_no_hay_recargo(self):
        g = montar(286606)
        escena_recargo(g, dos=False)
        # Una sola Arma en juego: la condición de dos o más no se cumple.
        d = definicion_libre(g, CardType.ARMA)
        arma = colocar(g, P0, d.numero, Zone.LINEA_APOYO)
        self.assertEqual(g.recargo_accion_max(P1, ("anular",)), 0)
        self.assertEqual(
            g.recargo_por_accion(
                P1, [{"verbo": "anular", "objetos": (arma,)}]), 0)

    def test_c286_sin_angelus_no_hay_recargo(self):
        g = montar(286607)
        d_arma = definicion_libre(g, CardType.ARMA)
        arma = colocar(g, P0, d_arma.numero, Zone.LINEA_APOYO)
        d_totem = definicion_libre(g, CardType.TOTEM)
        colocar(g, P0, d_totem.numero, Zone.LINEA_APOYO)
        self.assertEqual(g.recargo_accion_max(P1, ("anular",)), 0)
        self.assertEqual(
            g.recargo_por_accion(
                P1, [{"verbo": "anular", "objetos": (arma,)}]), 0)

    # ------------------------------------------------------------------
    # Integración real: Anular de un Talismán de respuesta
    # ------------------------------------------------------------------
    def test_c286_anular_real_paga_un_oro_adicional(self):
        g = montar(286608)
        nuevo, anul = escena_anular(g, dos=True)
        g.aplicar(Action.jugar(nuevo.uid))
        marco = g._marco_jugada(nuevo.uid)
        self.assertEqual(
            g.respuestas_legales(P1, marco), [Action.jugar(anul.uid)])
        g.aplicar(Action.jugar(anul.uid))
        pasar_ventanas(g)
        self.assertEqual(len(cartas(g, P1, Zone.ORO_PAGADO)), 2)
        self.assertEqual(len(cartas(g, P1, Zone.RESERVA_ORO)), 0)
        self.assertIs(nuevo.zona, Zone.CEMENTERIO)

    def test_c286_anular_sin_dos_armas_paga_su_coste(self):
        g = montar(286609)
        nuevo, anul = escena_anular(g, dos=False)
        g.aplicar(Action.jugar(nuevo.uid))
        marco = g._marco_jugada(nuevo.uid)
        self.assertEqual(
            g.respuestas_legales(P1, marco), [Action.jugar(anul.uid)])
        g.aplicar(Action.jugar(anul.uid))
        pasar_ventanas(g)
        self.assertEqual(len(cartas(g, P1, Zone.ORO_PAGADO)), 1)
        self.assertIs(nuevo.zona, Zone.CEMENTERIO)

    def test_c286_el_anular_no_se_ofrece_si_no_puede_pagar_el_recargo(self):
        g = montar(286610)
        nuevo, anul = escena_anular(g, dos=True, oro=1)
        g.aplicar(Action.jugar(nuevo.uid))
        marco = g._marco_jugada(nuevo.uid)
        self.assertEqual(g.respuestas_legales(P1, marco), [])
        g.aplicar(Action.no_responder())
        pasar_ventanas(g)
        self.assertIs(anul.zona, Zone.MANO)
        self.assertIs(nuevo.zona, Zone.LINEA_APOYO)

    # ------------------------------------------------------------------
    # Integración real: Desterrar de una habilidad activada
    # ------------------------------------------------------------------
    def test_c286_desterrar_real_paga_un_oro_adicional(self):
        g = montar(286611)
        fuente, objetivo = escena_desterrar(g, dos=True)
        acts = [a for a in g.acciones_legales(P1) if a.uid == fuente.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        self.assertEqual(g.elecciones[0].tipo.value, "cartas")
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        self.assertEqual(len(cartas(g, P1, Zone.ORO_PAGADO)), 2)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    def test_c286_desterrar_sin_dos_armas_paga_su_coste(self):
        g = montar(286612)
        fuente, objetivo = escena_desterrar(g, dos=False)
        acts = [a for a in g.acciones_legales(P1) if a.uid == fuente.uid]
        self.assertTrue(acts)
        g.aplicar(acts[0])
        g.aplicar(Action.elegir_cartas((objetivo.uid,)))
        self.assertEqual(len(cartas(g, P1, Zone.ORO_PAGADO)), 1)
        self.assertIs(objetivo.zona, Zone.DESTIERRO)

    def test_c286_el_desterrar_no_se_ofrece_si_no_puede_pagar_el_recargo(self):
        g = montar(286613)
        fuente, objetivo = escena_desterrar(g, dos=True, oro=1)
        self.assertEqual(
            [a for a in g.acciones_legales(P1) if a.uid == fuente.uid], [])
        self.assertIs(objetivo.zona, Zone.LINEA_APOYO)

    def escena_al_resolver(self, seed, oros):
        """#020 elige al resolver qué carta de coste 2 o menos Destierra."""
        g = montar(seed)
        escena_recargo(g, dos=True)
        arma = next(c for c in cartas(g, P0, Zone.LINEA_APOYO)
                    if g.db.get(c.def_id).coste_oro <= 2)
        libre = colocar(g, P0, -1, Zone.LINEA_DEFENSA)
        fuente = colocar(g, P1, 20, Zone.CEMENTERIO)
        for _ in range(oros):
            colocar(g, P1, definicion_libre(
                g, CardType.ORO).numero, Zone.RESERVA_ORO)
        g.state.turno_de = g.state.activo = P1
        g.state.inactivo = P0
        return g, arma, libre, fuente

    def test_c286_elegida_al_resolver_paga_o_se_queda(self):
        for oros, pagar in ((3, True), (3, False), (1, None)):
            with self.subTest(oros=oros, pagar=pagar):
                g, arma, _libre, fuente = self.escena_al_resolver(286614, oros)
                acts = [a for a in g.acciones_legales(P1)
                        if a.uid == fuente.uid
                        and a.tipo.value == "activar_habilidad"]
                self.assertTrue(acts)
                g.aplicar(acts[0])
                g.aplicar(Action.elegir_cartas((arma.uid,)))
                if pagar is not None:
                    self.assertIs(arma.zona, Zone.LINEA_APOYO)
                    g.aplicar(Action.elegir_opcion(
                        "Pagar" if pagar else "No pagar"))
                self.assertFalse(g.elecciones)
                self.assertIs(arma.zona, Zone.DESTIERRO if pagar
                              else Zone.LINEA_APOYO)
                self.assertEqual(
                    len(cartas(g, P1, Zone.ORO_PAGADO)), 1 + int(bool(pagar)))

    def test_c286_otra_carta_se_destierra_sin_recargo(self):
        g, _arma, libre, fuente = self.escena_al_resolver(286615, 1)
        g.aplicar(next(a for a in g.acciones_legales(P1)
                       if a.uid == fuente.uid
                       and a.tipo.value == "activar_habilidad"))
        g.aplicar(Action.elegir_cartas((libre.uid,)))
        self.assertFalse(g.elecciones)
        self.assertIs(libre.zona, Zone.DESTIERRO)


if __name__ == "__main__":
    unittest.main()
