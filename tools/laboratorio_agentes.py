"""Piloto de observación: mismo bot/mazos, interfaz JSONL redactada por un asiento."""
from __future__ import annotations

import argparse
from pathlib import Path
import json
import random
import sys

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from myl.agentes.contrato import SesionAgente, MAX_LINEA, codificar, decodificar
from myl.engine import Game
from tools import simular_torneo_mixto as P

PETICION_OBSERVAR = '{"v":1,"tipo":"observar"}'


def _mazos(archivos):
    db, partes, indice = P._cargar_bases()
    mazos = [P._mazo(P._cargar_json(p), db, indice) for p in archivos]
    parciales = P._parciales(partes, {i for m in mazos for i in m.main + m.side})
    for m in mazos:
        res = m.validar_torneo()
        if (res.errores or res.impresiones_raza_no_verificada or m.validar(racial=False)
                or parciales.intersection(m.main + m.side)):
            # No enviar una lista con el mazo del rival por el canal de asiento.
            raise ValueError("mazo inválido para el perfil acotado local")
    return db, mazos


def _pausa_jsonl(sesion, observado, entrada, salida):
    """Enlace local de operador: envía solo su decisión, recoge hasta 8 mensajes.

    No habilita jugar; ninguna solicitud en sombra llega a aplicar. Sin el
    flag de operador no se espera por stdin. EOF continúa con el bot vigente.
    """
    salida.write(codificar(observado) + "\n")
    salida.flush()
    for _ in range(8):
        linea = entrada.readline(MAX_LINEA + 2)
        if not linea:
            return False
        if len(linea) > MAX_LINEA and not linea.endswith("\n"):
            # No intentar interpretar el resto de una línea truncada.
            salida.write('{"v":1,"tipo":"rechazada","codigo":"mensaje_invalido"}\n')
            salida.flush()
            return False
        try:
            cmd = decodificar(linea)
        except (ValueError, UnicodeError, RecursionError):
            cmd = None
        if (type(cmd) is dict and set(cmd) == {"v", "tipo"}
                and type(cmd["v"]) is int and cmd["v"] == 1 and cmd["tipo"] == "continuar"):
            return True
        respuesta = sesion.jsonl(linea)
        salida.write(respuesta + "\n")
        salida.flush()
    return True


def ejecutar_sombra(g, sesion, semilla, lado, limite, cupo, *, publico,
                  replay_privado=None, interactivo=None):
    """Réplica observacional del CLI mixto. No modifica ni usa una política distinta."""
    r = random.Random(semilla * 7919 + 13)
    enviadas = {"respuesta": 0, "ataque": 0, "bloqueo": 0}
    referencias = []
    en_stdio = interactivo is not None
    for paso in range(limite):
        if g.state.terminada:
            break
        sesion.avanzar_automatico()
        if g.state.terminada:
            break
        ac = g.acciones_legales()
        if not ac:
            raise RuntimeError("sin decisiones legales antes del final")
        if g.quien_decide() == lado and sum(enviadas.values()) < cupo:
            if g.elecciones:
                clase = "respuesta" if g.elecciones[0].tipo.value == "respuesta" else None
            else:
                clase = {"DECLARAR_ATAQUE": "ataque", "DECLARAR_BLOQUEO": "bloqueo"}.get(g.state.tp.name)
            # Reservar espacio para las dos familias de combate además de Paso D.
            if clase is not None and enviadas[clase] < (cupo + 1) // 2:
                obs = json.loads(sesion.jsonl(PETICION_OBSERVAR))
                if obs.get("alcance") not in (None, "no_proyectada"):
                    publico.write(codificar(obs) + "\n")
                    publico.flush()
                    referencias.append({"ventana_publicada": sum(enviadas.values())+1,
                                        "prefijo_host": paso, "clase": clase,
                                        "canal": obs["alcance"]})
                    enviadas[clase] += 1
                    if en_stdio:
                        en_stdio = _pausa_jsonl(sesion, obs, *interactivo)
        elegida = P.elegir_accion_piloto(g, ac, r)
        sesion.aplicar_local(elegida, origen="sombra")
    if not g.state.terminada:
        raise RuntimeError("límite de pasos sin terminar")
    eventos = [e.to_dict() for e in g.state.log.events]
    registros = sesion.registro_privado
    resumen = {"v": 1, "tipo": "resumen_host", "duelo_terminado": True,
               "turno": g.state.turno, "ganador": g.state.ganador, "nulo": g.state.duelo_nulo,
               "decisiones": len(registros), "ventanas": enviadas}
    if replay_privado is not None:
        rec = {
            "semilla": semilla, "asiento_foco": lado, "ventanas_y_prefijos": referencias,
            "acciones": list(registros), "eventos_sha256": P._sha(eventos),
            "resultado": resumen, "alertas_host": sesion.alertas,
        }
        # No reutilizar un nombre con datos privados. Este archivo solo existe en
        # el host; jamás se transmite por stdin/stdout ni al jugador.
        with replay_privado.open("x", encoding="utf-8", newline="\n") as f:
            f.write(codificar(rec) + "\n")
    return resumen


def main(argv=None, *, entrada=None, salida=None):
    entrada = sys.stdin if entrada is None else entrada
    salida = sys.stdout if salida is None else salida
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mazo_a", type=Path)
    ap.add_argument("mazo_b", type=Path)
    ap.add_argument("--semilla", type=int, required=True)
    ap.add_argument("--asiento", type=int, choices=(0, 1), required=True)
    ap.add_argument("--max-pasos", type=int, default=3500)
    ap.add_argument("--ventanas", type=int, default=6)
    ap.add_argument("--redactada", type=Path, required=True)
    ap.add_argument("--replay-privado-host", type=Path)
    ap.add_argument("--ventanas-siempre", action="store_true",
                    help="no inferir respuestas privadas por el salto de paso D")
    ap.add_argument("--stdio-sombra", action="store_true",
                    help="pausar por JSONL de operador; no acepta jugadas de jugador")
    a = ap.parse_args(argv)
    if not (1 <= a.max_pasos <= 5000 and 2 <= a.ventanas <= 12):
        ap.error("límites: 1–5000 pasos y 2–12 ventanas")
    if (a.redactada.exists() or (a.replay_privado_host is not None
            and (a.replay_privado_host.exists()
                 or a.replay_privado_host.resolve() == a.redactada.resolve()))):
        ap.error("use archivos diferentes y nuevos")
    if a.stdio_sombra and not a.ventanas_siempre:
        ap.error("el canal interactivo exige --ventanas-siempre")
    db, mazos = _mazos((a.mazo_a, a.mazo_b))
    g = Game(mazos, db, seed=a.semilla, nombres=("A", "B"),
             partida_id=f"piloto-mixto-{a.semilla}",
             modo_ventana_respuesta="siempre" if a.ventanas_siempre else None)
    jugador = SesionAgente(g, a.asiento, sombra=True)
    with a.redactada.open("x", encoding="utf-8", newline="\n") as f:
        res = ejecutar_sombra(g, jugador, a.semilla, a.asiento, a.max_pasos, a.ventanas, publico=f,
                              replay_privado=a.replay_privado_host,
                              interactivo=(entrada, salida) if a.stdio_sombra else None)
    salida.write(codificar(res) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
