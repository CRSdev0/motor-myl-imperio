"""Contratos de privacidad, exactitud y atomicidad por la entrada JSONL."""
from __future__ import annotations

import json
import unittest

from myl.agentes.contrato import MAX_LINEA, SesionAgente, codificar
from myl.engine import Action, ActionType as A, TP, Zone as Z
from myl.engine.vista_jugador import proyectar_asiento
from tests.test_titanes_pulso_mixto import escena, poner, ofertas
from tests.test_bloqueo_obligatorio import mesa

ENLACE = ("asiento", "partida", "revision", "decision")


def limpio(o):
    return {k: ([{i: j for i, j in a.items() if i != "id"} for a in v]
                if k == "opciones" else v)
            for k, v in o.items() if k not in ("partida", "revision", "decision")}


def llamada(s, tipo, d=None, **p):
    q = {"v": 1, "tipo": tipo, **p}
    if d is not None:
        q.update({k: d[k] for k in ENLACE})
    return json.loads(s.jsonl(codificar(q)))


def instantanea(g):
    return (
        g.state.turno, g.state.turno_de, g.state.tp, g.state.activo, g.state.prioridad,
        tuple((p.oro_virtual, p.n_oro_disponible,
               tuple((z.value, tuple((c.uid, c.def_id, c.owner, c.controller, c.identidad_copia,
                                     c.zona, c.jugandose, c.fuerza_mod, c.coste_mod,
                                     tuple(c.habilidades_usadas.items()))
                                    for c in p.zona(z))) for z in Z))
              for p in g.state.jugadores),
        tuple((id(e), e.eleccion_uids, e.candidatos, e.opciones) for e in g.elecciones),
        tuple((id(m), m.en_e) for m in g.en_curso), tuple(g.atacantes), tuple(g.pares_de_bloqueo()),
        g.state.ganador, codificar(g.rng.getstate()), tuple(codificar(e.to_dict()) for e in g.log.events),
        g._criterio_secuencia_accion,
    )


def paso_d(j=0, pago="ambos", incluir_escudo=True):
    g = escena(j)
    g.modo_ventana_respuesta = "siempre"
    k = 1 - j
    pulso = poner(g, j, 4046, Z.MANO)
    poner(g, j, 227, Z.RESERVA_ORO)
    colapso = poner(g, k, 4052, Z.MANO)
    if incluir_escudo:
        poner(g, k, 4053, Z.MANO)
    jugable = poner(g, k, 2019, Z.MANO) if pago in ("ambos", "alterna") else None
    oro = poner(g, k, 227, Z.RESERVA_ORO) if pago in ("ambos", "normal") else None
    # Las tres familias objetivo quedan en el Castillo de Pulso sin revelar
    # qué carta está arriba. Dos cartas ajenas no respondedoras en Mano mutan
    # en contrafactuales; no son parte del conjunto visible.
    ocultas = [poner(g, j, x, Z.MANO) for x in (4050, 1226)]
    for _ in range(12):
        for p in (0, 1):
            poner(g, p, 4286, Z.CASTILLO)
    objetivos = [poner(g, j, x, Z.CASTILLO) for x in (4009, 4066, 4075)]
    g.aplicar(next(a for a in ofertas(g, pulso) if not a.sin_coste))
    assert g.elecciones[0].tipo.value == "respuesta" and g.quien_decide() == k
    return g, pulso, colapso, jugable, oro, ocultas, objetivos


def preparar_ataque(j):
    g = escena(j)
    g.modo_ventana_respuesta = "siempre"
    tp = TP.DECLARAR_ATAQUE
    g.state.tp = tp
    c = [poner(g, j, 1152, Z.LINEA_DEFENSA) for _ in range(14)]
    b = poner(g, 1 - j, 1152, Z.LINEA_DEFENSA)
    for p in (0, 1):
        for _ in range(12):
            poner(g, p, 4286, Z.CASTILLO)
    return g, c, b


class ContratoAgentes(unittest.TestCase):
    def test_ocultas_se_permutan_sin_cambiar_vista_opciones_ni_historial(self):
        for j in (0, 1):
            with self.subTest(actor=1-j):
                g, _, _, _, _, ocultas, objetivos = paso_d(j)
                s = SesionAgente(g, 1 - j)
                b = instantanea(g)
                uno = llamada(s, "observar")
                self.assertEqual(instantanea(g), b)
                self.assertEqual(uno["alcance"], "paso_d_impresiones_auditadas")
                self.assertEqual(llamada(s, "observar"), uno)
                self.assertNotIn("mano", uno["vista"]["jugadores"][j])
                self.assertIn("mano", uno["vista"]["jugadores"][1-j])
                self.assertNotIn("castillo", uno["vista"]["jugadores"][j])
                self.assertEqual(uno["responde_a"]["numero"], "4046")
                visibles = codificar(uno)
                for c in (*ocultas, *objetivos):
                    self.assertNotIn(g.state.nombre_de(c), visibles)
                # Reordenar ambos Castillos y sustituir identidades de Mano
                # rival sin cambiar tamaño, estado público ni Mano del observador.
                p = g.state.jugadores[j]
                for f in g.state.jugadores:
                    f.castillo.reverse()
                p.mano[-1].def_id = objetivos[0].def_id
                p.mano[-2].def_id = objetivos[1].def_id
                p.mano.reverse()
                g.log.add_privado("buscar", j, destinatarios=(j,),
                                  carta=objetivos[1].uid, cadena="CANARIO_NUNCA_PUBLICAR")
                dos = llamada(SesionAgente(g, 1-j), "observar")
                self.assertEqual(limpio(uno), limpio(dos))
                self.assertNotIn("CANARIO_NUNCA_PUBLICAR", codificar(dos))

    def test_ventana_siempre_no_revela_si_rival_tenia_respuesta(self):
        def mundo(tiene_colapso, j):
            k = 1-j
            g = escena(j)
            with self.assertRaisesRegex(ValueError, "ventanas siempre"):
                SesionAgente(g, j, sombra=False)
            g.modo_ventana_respuesta = "siempre"
            pulso = poner(g, j, 4046, Z.MANO)
            poner(g, j, 227, Z.RESERVA_ORO)
            poner(g, k, 4052 if tiene_colapso else 1226, Z.MANO)
            poner(g, k, 227, Z.RESERVA_ORO)
            for n in (4009, 4066, 4075):
                poner(g, j, n, Z.CASTILLO)
            g.aplicar(ofertas(g, pulso)[0])
            s = SesionAgente(g, j, sombra=False)
            self.assertEqual(llamada(s, "observar")["tipo"], "espera")
            self.assertIs(g.elecciones[0].tipo.value == "respuesta", True)
            self.assertEqual(g.quien_decide(), k)
            # Los menús del rival realmente difieren en la capacidad oculta.
            self.assertEqual(any(a.tipo is A.JUGAR_CARTA for a in g.acciones_legales()), tiene_colapso)
            s.aplicar_local(Action.no_responder())
            d = llamada(s, "observar")
            self.assertEqual(d["alcance"], "paso_d_impresiones_auditadas")
            self.assertEqual([a["tipo"] for a in d["opciones"]], ["no_responder"])
            return limpio(d)
        for j in (0, 1):
            self.assertEqual(mundo(False, j), mundo(True, j))

    def test_revelacion_autorizada_hace_visible_mano_no_castillo_y_se_revoca(self):
        g, _, _, _, _, ocultas, objetivos = paso_d()
        self.assertFalse(g.mano_publica_de(0))
        g.state.manos_publicas_temporales.append({"jugador": 0, "hasta_turno": g.state.turno+1})
        self.assertTrue(g.mano_publica_de(0))
        d = proyectar_asiento(g, 1)
        self.assertTrue({c.uid for c in ocultas} <= d.por_uid.keys())
        self.assertTrue(all(c.uid not in d.por_uid for c in objetivos))
        self.assertEqual(len(d.documento["jugadores"][0]["mano"]), 3)  # Pulso públicamente en curso.
        g.state.manos_publicas_temporales.clear()
        self.assertTrue(all(c.uid not in proyectar_asiento(g, 1).por_uid for c in ocultas))

    def test_jsonl_rechaza_asiento_duelo_revision_reuso_y_datos_ajenos_sin_mutar(self):
        g, _, _, _, _, _, _ = paso_d(0)
        s = SesionAgente(g, 1, sombra=False)
        d = llamada(s, "observar")
        m = d["opciones"][0]
        base = instantanea(g)
        for k, valor in (("asiento", 0), ("asiento", True), ("partida", "otra"),
                         ("revision", "vieja"), ("decision", "distinta")):
            with self.subTest(campo=k, valor=valor):
                no = llamada(s, "elegir", {**d, k: valor}, id=m["id"])
                self.assertEqual(no["codigo"], "referencia_invalida")
                self.assertEqual(instantanea(g), base)
        self.assertEqual(llamada(s, "elegir", d, id="inventada")["codigo"], "referencia_invalida")
        for crudo in ('{"v":1,"tipo":"observar","tipo":"elegir"}', '{"v":true,"tipo":"observar"}',
                      '{"v":NaN,"tipo":"observar"}', '[]', " " * (MAX_LINEA + 1)):
            self.assertEqual(json.loads(s.jsonl(crudo))["codigo"], "mensaje_invalido")
        self.assertEqual(instantanea(g), base)
        self.assertEqual(llamada(s, "elegir", d, id=m["id"])["tipo"], "aplicada")
        aceptada = instantanea(g)
        self.assertEqual(llamada(s, "elegir", d, id=m["id"])["codigo"], "referencia_invalida")
        self.assertEqual(instantanea(g), aceptada)

    def test_stdio_sombra_recibe_una_alerta_pero_no_ejecuta(self):
        from io import StringIO
        from tools.laboratorio_agentes import _pausa_jsonl
        g, _, _, _, _, _, _ = paso_d()
        s = SesionAgente(g, 1)
        b = instantanea(g)
        d = llamada(s, "observar")
        p = {k: d[k] for k in ENLACE}
        data = [
            {"v": 1, "tipo": "reportar", **p, "clase": "omision",
             "intencion": {"tipo": "responder", "refs": []}},
            {"v": 1, "tipo": "elegir", **p, "id": d["opciones"][0]["id"]},
            {"v": 1, "tipo": "continuar"},
        ]
        i = StringIO("\n".join(map(codificar,data))+"\n")
        o = StringIO()
        self.assertTrue(_pausa_jsonl(s, d, i, o))
        self.assertEqual([json.loads(l)["tipo"] for l in o.getvalue().splitlines()],
                         ["decision", "alerta_recibida", "rechazada"])
        self.assertEqual(instantanea(g), b)
        self.assertEqual(len(s.alertas), 1)

    def test_cli_interactiva_rechaza_perfil_legado_antes_de_abrir_mazos(self):
        from contextlib import redirect_stderr
        from io import StringIO
        from tools.laboratorio_agentes import main
        con = StringIO()
        with self.assertRaises(SystemExit) as err, redirect_stderr(con):
            main(["inexistente-a.json", "inexistente-b.json", "--redactada",
                  "no-crear.jsonl", "--asiento", "1", "--semilla", "1", "--stdio-sombra"])
        self.assertEqual(err.exception.code, 2)
        self.assertIn("exige --ventanas-siempre", con.getvalue())

    def test_si_el_motor_contradice_la_oferta_se_detiene_sin_fallback(self):
        g, _, _, _, _, _, _ = paso_d()
        s = SesionAgente(g, 1, sombra=False)
        d = llamada(s, "observar")
        antes = instantanea(g)
        real = g.aplicar
        def rechazar(_):
            raise RuntimeError("solo host: CANARIO_INTERNO")
        try:
            g.aplicar = rechazar
            aviso = llamada(s, "elegir", d, id=d["opciones"][0]["id"])
        finally:
            g.aplicar = real
        self.assertEqual(aviso["codigo"], "sesion_detenida")
        self.assertNotIn("CANARIO", codificar(aviso))
        self.assertEqual(llamada(s, "observar")["codigo"], "sesion_detenida")
        self.assertEqual(instantanea(g), antes)
        self.assertEqual(s.registro_privado[0]["estado"], "contradiccion")

    def test_una_alerta_y_preparar_no_juegan_ni_consumen_azar(self):
        g, _, _, _, _, _, _ = paso_d()
        s = SesionAgente(g, 1)
        b = instantanea(g)
        d = llamada(s, "observar")
        a = llamada(s, "reportar", d, clase="omision", intencion={"tipo": "responder", "refs": []})
        self.assertEqual(a, {"tipo": "alerta_recibida", "ejecutada": False, "v": 1})
        self.assertEqual(len(s.alertas), 1)
        self.assertEqual(s.registro_privado, ())
        self.assertEqual(llamada(s, "elegir", d, id=d["opciones"][0]["id"])["codigo"], "solo_sombra")
        self.assertEqual(llamada(s, "reportar", d, clase="omision",
                                 intencion={"tipo": "responder", "refs": ["r999"]})["codigo"], "alerta_invalida")
        self.assertEqual(instantanea(g), b)

    def test_colapso_responde_con_pago_real_y_previsiones_separadas(self):
        for j, via in ((0, "pago_normal"), (1, "sin_coste_impreso")):
            with self.subTest(actor=1-j, via=via):
                g, pulso, colapso, sacrificio, oro, ocultas, objetivos = paso_d(j)
                s = SesionAgente(g, 1-j, sombra=False)
                d = llamada(s, "observar")
                refs = {c["numero"]: c["ref"] for c in d["vista"]["jugadores"][1-j]["mano"]}
                hechos = [x for x in d["opciones"] if x.get("carta") == refs["4052"]]
                self.assertEqual({a["via"] for a in hechos}, {"pago_normal", "sin_coste_impreso"})
                a = next(x for x in hechos if x["via"] == via and
                         (via == "pago_normal" or x["pago_cartas"] == [refs["2019"]]))
                self.assertEqual(llamada(s, "elegir", d, id=a["id"])["tipo"], "aplicada")
                for _ in range(20):
                    if not g.elecciones:
                        break
                    q = g.acciones_legales()
                    a = next((x for x in q if x.tipo is A.NO_RESPONDER), q[0])
                    s.aplicar_local(a)
                self.assertFalse(g.elecciones)
                self.assertIs(colapso.zona, Z.CEMENTERIO)
                self.assertIs(pulso.zona, Z.CEMENTERIO)
                self.assertIs(sacrificio.zona, Z.MANO if via == "pago_normal" else Z.DESTIERRO)
                self.assertIs(oro.zona, Z.ORO_PAGADO if via == "pago_normal" else Z.RESERVA_ORO)
                self.assertTrue(all(c.zona is Z.CASTILLO for c in objetivos))
                robos = [e for e in g.log.events if e.tipo == "robar"]
                self.assertTrue(any(e.jugador == 1-j and e.datos.get("n") == 1 for e in robos))
                self.assertTrue(any(e.jugador == j and e.datos.get("n") == 1 for e in robos))

    def test_combate_valida_y_aplica_eleccion_real_fuera_de_la_poda(self):
        for j in (0, 1):
            with self.subTest(asiento=j):
                g, atacantes, defensor = preparar_ataque(j)
                s = SesionAgente(g, j, sombra=False)
                d = llamada(s, "observar")
                self.assertEqual(d["alcance"], "combate_sugerencias_no_exhaustivas")
                self.assertEqual(len(d["etapa"]["posibles"]), 14)
                atacan = d["etapa"]["posibles"][-5:]
                form = {"tipo": "declarar_ataque", "cartas": atacan}
                a = Action.atacar([x.uid for x in atacantes[-5:]])
                self.assertNotIn(a, g.acciones_legales(j))
                b = instantanea(g)
                positiva = llamada(s, "preparar", d, intencion=form)
                self.assertEqual(positiva["tipo"], "validada_sin_ejecutar")
                self.assertFalse(positiva["en_muestra"])
                for r in (atacan + [atacan[-1]], [], ["r994"]):
                    self.assertEqual(llamada(s, "preparar", d, intencion={**form, "cartas": r})
                                     ["codigo"], "intencion_no_admitida")
                self.assertEqual(instantanea(g), b)
                self.assertEqual(llamada(s, "elegir", d, id=positiva["opcion"]["id"])["tipo"], "aplicada")
                self.assertEqual(g.atacantes, list(a.uids))
                self.assertTrue(all(x.zona is Z.LINEA_ATAQUE for x in atacantes[-5:]))
                self.assertIs(defensor.zona, Z.LINEA_DEFENSA)

    def test_bloqueo_elias_y_una_obligacion_negativa_segun_preflight_del_motor(self):
        g, _, bloqueadores = mesa((1152, 1152), (86, 1152), (0,))
        g.modo_ventana_respuesta = "siempre"
        s = SesionAgente(g, 1, sombra=False)
        d = llamada(s, "observar")
        b1, b2 = d["etapa"]["defensores"]
        a1, a2 = d["etapa"]["atacantes"]
        b = instantanea(g)
        i = {"tipo": "declarar_bloqueo", "pares": []}
        self.assertEqual(llamada(s, "preparar", d, intencion=i)["codigo"], "no_legal")
        q = llamada(s, "preparar", d, intencion={**i, "pares": [[b1, a1], [b1, a2]]})
        self.assertEqual(q["tipo"], "validada_sin_ejecutar")
        self.assertEqual(instantanea(g), b)
        self.assertEqual(llamada(s, "elegir", d, id=q["opcion"]["id"])["tipo"], "aplicada")
        self.assertEqual({x for x, _ in g.pares_de_bloqueo()}, {bloqueadores[0]})
        self.assertEqual(len(g.pares_de_bloqueo()), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
