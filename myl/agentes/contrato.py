"""Contrato v1 de una sesión local. El objeto Game pertenece solo al host."""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import islice
import json
import secrets

from myl.engine.actions import Action, ActionType as A
from myl.engine.cards import Zone
from myl.engine.game import GameError
from myl.engine.vista_jugador import VistaAsiento, proyectar_asiento

from .perfil_sombra import marco_publicable, respuesta_publicable
from .perfil_laboratorio_doble import (contexto_respuesta_laboratorio,
                                       ficha_laboratorio, ficha_belial_paso_d,
                                       ficha_dragon_dorado_paso_d, ficha_anular_competitivo)
from .perfil_mesa_laboratorio import anotar_mesa_por_asiento
from .perfil_contexto_totems import contexto_selector_totems, modo_tempilcahue_publico
from .perfil_elecciones_laboratorio import liberona_mostradas, adivina_mostradas
from .perfil_disparos_laboratorio import disparo_opcional_propio
from .perfil_elecciones_laboratorio import busqueda_propia, marcas_eleccion_cartas

VERSION = 1
MAX_LINEA = 16_384
MAX_MUESTRA = 8
MAX_VALIDACIONES = 24
MAX_ALERTAS = 12
MAX_CARTAS = 50
ENLACE = frozenset(("partida", "asiento", "revision", "decision"))
BASE = frozenset(("tipo", "v"))
CLASES_ALERTA = frozenset(("omision", "ilegal", "tactica", "duda"))
RECHAZOS = frozenset(("habilidad_no_activada", "jugada_no_realizada"))
_ATQ = "DECLARAR_ATAQUE"
_BLQ = "DECLARAR_BLOQUEO"


class ErrorContrato(Exception):
    """Código de rechazo público. No reenvía excepciones, IDs ni argumentos internos."""


class ContradiccionMotor(RuntimeError):
    """El host debe detener la partida y conservar su prefijo privado."""


def _token():
    # Identidad de transporte, nunca el generador de números del juego.
    return secrets.token_urlsafe(15)


def _iguales(d: dict, llaves) -> bool:
    return set(d) == set(llaves)


def _pares_json(pares):
    d = {}
    for k, v in pares:
        if k in d:
            raise ValueError("JSON duplicado")
        d[k] = v
    return d


def _invalid_const(_):
    raise ValueError("número inválido")


def codificar(d):
    return json.dumps(d, ensure_ascii=False, separators=(",", ":"), sort_keys=True, allow_nan=False)


def decodificar(linea):
    if type(linea) is not str or len(linea) > MAX_LINEA or len(linea.encode("utf-8")) > MAX_LINEA:
        raise ValueError("línea fuera de límites")
    return json.loads(linea, object_pairs_hook=_pares_json, parse_constant=_invalid_const)


def _perfil_conocido(accion, vista):
    if accion.tipo is A.DECLARAR_ATAQUE:
        return {"tipo": "declarar_ataque", "cartas": [vista.por_uid[u] for u in accion.uids]}
    if accion.tipo is A.DECLARAR_BLOQUEO:
        return {"tipo": "declarar_bloqueo",
                "pares": [[vista.por_uid[b], vista.por_uid[a]] for b, a in accion.pares]}
    raise ValueError("acción sin forma de combate")


@dataclass
class Decision:
    enlace: dict
    vista: VistaAsiento
    alcance: str
    opciones: dict[str, Action] = field(default_factory=dict, repr=False)
    por_accion: dict[tuple, str] = field(default_factory=dict, repr=False)
    menu: list[dict] = field(default_factory=list)
    extra: dict = field(default_factory=dict)
    validaciones: int = 0

    def emitir(self, accion: Action, descriptor: dict) -> dict:
        clave = accion.key()
        token = self.por_accion.get(clave)
        if token is None:
            token = _token()
            while token in self.opciones:
                token = _token()
            self.por_accion[clave] = token
            self.opciones[token] = accion
        return {"id": token, **descriptor}


class SesionAgente:
    """Sesión serial de un asiento. No ofrece un RPC general sobre Game.

    El host es propietario exclusivo del Game durante la sesión. Todo avance,
    incluido el bot y el automático, debe entrar por este objeto. La revisión en
    cable es un identificador aleatorio, no tick, hash ni contador privado.
    """

    def __init__(self, juego, asiento: int, *, sombra: bool = True, laboratorio_doble: bool = False):
        if type(asiento) is not int or asiento not in (0, 1):
            raise ValueError("asiento inválido")
        if type(sombra) is not bool:
            raise ValueError("modo inválido")
        if not sombra and juego.modo_ventana_respuesta != "siempre":
            raise ValueError("actuación externa exige ventanas siempre")
        self.__juego = juego
        self.__asiento = asiento
        self.__sombra = sombra
        self.__laboratorio_doble = laboratorio_doble is True
        self.__partida = _token()
        self.__dec: Decision | None = None
        self.__bloqueada = False
        self.__alertas: list[dict] = []
        self.__registro: list[dict] = []

    @property
    def alertas(self):
        """Auditoría del host, nunca vía JSONL."""
        return [dict(a) for a in self.__alertas]

    @property
    def registro_privado(self):
        """Prefijo de acciones autoritativas. Insumo para replay solo del host."""
        return tuple(dict(a) for a in self.__registro)

    def _decision(self):
        g, j = self.__juego, self.__asiento
        if self.__bloqueada:
            raise ErrorContrato("sesion_detenida")
        if g.state.terminada or j != g.quien_decide():
            raise ErrorContrato("no_decide")
        if self.__dec is not None:
            return self.__dec

        enlace = {"partida": self.__partida, "asiento": j,
                  "revision": _token(), "decision": _token()}
        v = proyectar_asiento(g, j)
        if self.__laboratorio_doble:
            anotar_mesa_por_asiento(g,v)
            # La fuerza efectiva sigue siendo exclusiva de la mesa. Añadir
            # fuerza impresa sólo a Aliados de Mano propia ya proyectados.
            ficha_propia=next(x for x in v.documento["jugadores"] if x["asiento"]==j)
            por_ref_propia={v.por_uid.get(c.uid):c for c in g.state.jugadores[j].mano
                           if c.uid in v.por_uid and c.def_id>=0}
            for ficha in ficha_propia.get("mano",()):
                c=por_ref_propia.get(ficha.get("ref"))
                if c is None:
                    continue
                d0=g.db.get(c.def_id)
                if d0.tipo.value=="Aliado" and type(d0.fuerza) is int:
                    ficha["fuerza_impresa"]=d0.fuerza

        tp = g.state.tp.name
        d = Decision(enlace, v, "no_proyectada")
        if self.__laboratorio_doble:
            # Saldo propio: sin ID de crédito, fuente interna, carta vinculada,
            # efecto al usar ni información de recursos no públicos del rival.
            from myl.engine.oro_virtual import serializar_restriccion_oro
            creditos=g.state.jugadores[j].creditos_oro_virtual
            visibles=[{"cantidad":c.cantidad,
                       "uso":serializar_restriccion_oro(c.restriccion),
                       "vence":c.duracion}
                      for c in creditos if c.cantidad>0]
            if visibles:
                d.extra["oro_virtual_propio"]=visibles
        if g.elecciones:
            m = marco_publicable(g, j)
            if m is not None:
                d.alcance = "paso_d_impresiones_auditadas"
                d.extra["responde_a"] = m
                for a in g.acciones_legales(j):
                    if self.__laboratorio_doble:
                        ficha = (ficha_belial_paso_d(g, j, a, v)
                                 or ficha_dragon_dorado_paso_d(g, j, a, v)
                                 or ficha_anular_competitivo(g,j,a,v))
                        if ficha is not None:
                            d.menu.append(d.emitir(a, ficha))
                            continue
                    if not respuesta_publicable(g, j, a, v):
                        continue
                    if a.tipo is A.NO_RESPONDER:
                        vista = {"tipo": "no_responder"}
                    else:
                        vista = {"tipo": "responder", "carta": v.por_uid[a.uid],
                                 "via": "sin_coste_impreso" if a.sin_coste else "pago_normal"}
                        if a.uids:
                            vista["pago_cartas"] = [v.por_uid[u] for u in a.uids]
                    d.menu.append(d.emitir(a, vista))
        elif not g.pendientes_mul and g.state.ventana_fase is None and tp in (_ATQ, _BLQ):
            # No generar todos los 2**N eligiendo un subconjunto. Una propuesta
            # concreta se valida exactamente, incluyendo asignaciones múltiples.
            # v1 no ofrece consultar el Botar que mire una reserva de Castillo.
            if tp == _ATQ and g.state.peajes_atacar:
                self.__dec = d
                return d
            d.alcance = "combate_sugerencias_no_exhaustivas"
            if tp == _ATQ:
                d.extra["etapa"] = {
                    "tipo": "declarar_ataque",
                    "posibles": [v.por_uid[c.uid] for c in g.atacantes_posibles(j)
                                 if c.uid in v.por_uid],
                }
                # Muestra unitaria y pase por el mismo validador exacto.
                propuestas = (Action.atacar([v.por_ref[r]]) for r in d.extra["etapa"]["posibles"])
            else:
                defensa = g.state.jugadores[g.state.rival(g.state.turno_de)]
                d.extra["etapa"] = {
                    "tipo": "declarar_bloqueo",
                    "atacantes": v.documento["combate"]["atacantes"],
                    "defensores": [v.por_uid[c.uid] for c in defensa.linea_defensa
                                    if c.uid in v.por_uid],
                }
                propuestas = g.iterar_bloqueos_legales(j)
            for a in islice(propuestas, MAX_MUESTRA):
                try:
                    g.validar_declaracion_combate(a, j)
                    ficha = _perfil_conocido(a, v)
                except (GameError, KeyError):
                    continue
                d.menu.append(d.emitir(a, ficha))
        if self.__laboratorio_doble:
            if d.alcance == "no_proyectada" and g.elecciones and g.elecciones[0].tipo.value == "cartas":
                disparo = disparo_opcional_propio(g, j, v, g.acciones_legales(j))
                if disparo is not None:
                    ctx, opciones = disparo
                    d.alcance = "laboratorio_disparo_opcional"
                    d.extra["eleccion"] = ctx
                    d.menu.extend(d.emitir(a, ficha) for a, ficha in opciones)
            if d.alcance == "no_proyectada" and g.elecciones:
                mostradas=adivina_mostradas(g,j,v,g.acciones_legales(j))
                if mostradas is not None:
                    ctx, opciones, refs = mostradas
                    d.alcance = "laboratorio_mostradas_adivina"
                    d.extra["eleccion"] = ctx
                    v.por_uid.update(refs)
                    v.por_ref.update({r:u for u,r in refs.items()})
                    d.menu.extend(d.emitir(a,ficha) for a,ficha in opciones)
            if d.alcance == "no_proyectada" and g.elecciones:
                publicadas=liberona_mostradas(g,j,v,g.acciones_legales(j))
                if publicadas is not None:
                    ctx, opciones, refs = publicadas
                    d.alcance = "laboratorio_mostradas_liberona"
                    d.extra["eleccion"] = ctx
                    v.por_uid.update(refs)
                    v.por_ref.update({r:u for u,r in refs.items()})
                    d.menu.extend(d.emitir(a,ficha) for a,ficha in opciones)
            if d.alcance == "no_proyectada" and g.elecciones and g.elecciones[0].tipo.value == "cartas":
                especial = busqueda_propia(g, j, v, g.acciones_legales(j))
                if especial is not None:
                    ctx, opciones, refs = especial
                    d.alcance = "laboratorio_busqueda_propia"
                    d.extra["eleccion"] = ctx
                    v.por_uid.update(refs)
                    v.por_ref.update({r:u for u,r in refs.items()})
                    d.menu.extend(d.emitir(a, ficha) for a, ficha in opciones)
            if g.elecciones and g.elecciones[0].tipo.value == "respuesta":
                contexto = contexto_respuesta_laboratorio(g, j, v)
                if contexto is not None:
                    publicado = d.extra.setdefault("responde_a", contexto)
                    modo = modo_tempilcahue_publico(g, j)
                    if modo is not None:
                        publicado["modo"] = modo
        if self.__laboratorio_doble and d.alcance == "no_proyectada":
            for a in g.acciones_legales(j):
                ficha = ficha_laboratorio(g, j, a, v)
                if ficha is not None:
                    d.menu.append(d.emitir(a, ficha))
            if d.menu:
                d.alcance = "laboratorio_doble_superficie_parcial"
                contexto = marcas_eleccion_cartas(g, j, v)
                if contexto is not None:
                    d.extra["eleccion"] = contexto
        if self.__laboratorio_doble:
            contexto_selector_totems(g, j, v, d)
        self.__dec = d
        return d

    def observar(self):
        if (not self.__sombra and self.__juego.modo_ventana_respuesta != "siempre"):
            return self._error("sesion_detenida")
        if self.__bloqueada:
            return self._error("sesion_detenida")
        g = self.__juego
        if g.state.terminada:
            return {"v": VERSION, "tipo": "fin", "partida": self.__partida}
        if self.__asiento != g.quien_decide():
            return {"v": VERSION, "tipo": "espera", "partida": self.__partida}
        d = self._decision()
        if not self.__sombra and d.alcance == "no_proyectada":
            # No anunciar al cliente un subpaso que no puede observar legalmente.
            return {"v": VERSION, "tipo": "espera", "partida": self.__partida}
        # La salida del cable no es la estructura que usa el motor al validar.
        return json.loads(codificar({
            "v": VERSION, "tipo": "decision", **d.enlace,
            "alcance": d.alcance, "vista": d.vista.documento,
            "opciones": d.menu, **d.extra,
        }))

    def _ligar(self, req):
        # Mismo código independiente de si existe otro asiento o duelo.
        if (type(req.get("asiento")) is not int or req["asiento"] != self.__asiento
                or req.get("partida") != self.__partida):
            raise ErrorContrato("referencia_invalida")
        d = self.__dec
        if (not self.__sombra and self.__juego.modo_ventana_respuesta != "siempre"):
            raise ErrorContrato("sesion_detenida")
        if (d is None or self.__bloqueada or self.__juego.state.terminada
                or self.__juego.quien_decide() != self.__asiento
                or any(req.get(k) != d.enlace[k] for k in ENLACE)):
            raise ErrorContrato("referencia_invalida")
        return d

    @staticmethod
    def _lista(x):
        return type(x) is list and len(x) <= MAX_CARTAS

    def _intencion(self, d, i):
        if type(i) is not dict or d.alcance != "combate_sugerencias_no_exhaustivas":
            raise ErrorContrato("intencion_no_admitida")
        f = d.extra["etapa"]
        tipo = i.get("tipo")
        if tipo != f["tipo"]:
            raise ErrorContrato("intencion_no_admitida")
        if tipo == "declarar_ataque":
            r = i.get("cartas")
            if (not _iguales(i, ("tipo", "cartas")) or not self._lista(r) or not r
                    or not all(type(u) is str and u in f["posibles"] for u in r)
                    or len(set(r)) != len(r)):
                raise ErrorContrato("intencion_no_admitida")
            return Action.atacar([d.vista.por_ref[x] for x in r])
        r = i.get("pares")
        if (not _iguales(i, ("tipo", "pares")) or not self._lista(r)
                or not all(type(p) is list and len(p) == 2 and type(p[0]) is str
                           and type(p[1]) is str and p[0] in f["defensores"]
                           and p[1] in f["atacantes"] for p in r)
                or len({p[1] for p in r}) != len(r)):
            raise ErrorContrato("intencion_no_admitida")
        pares = tuple(sorted((d.vista.por_ref[b], d.vista.por_ref[a]) for b, a in r))
        return Action(A.DECLARAR_BLOQUEO, pares=pares)

    def _preparar(self, req, d):
        if d.validaciones >= MAX_VALIDACIONES:
            raise ErrorContrato("limite_decision")
        d.validaciones += 1
        a = self._intencion(d, req["intencion"])
        try:
            self.__juego.validar_declaracion_combate(a, self.__asiento)
        except GameError:
            raise ErrorContrato("no_legal") from None
        ficha = d.emitir(a, _perfil_conocido(a, d.vista))
        return {"v": VERSION, "tipo": "validada_sin_ejecutar", "opcion": ficha,
                "en_muestra": any(o["id"] == ficha["id"] for o in d.menu)}

    def _reportar(self, req, d):
        clase, i = req.get("clase"), req.get("intencion")
        if (type(clase) is not str or clase not in CLASES_ALERTA
                or type(i) is not dict or not _iguales(i, ("tipo", "refs"))
                or type(i["tipo"]) is not str or not i["tipo"].isascii()
                or not i["tipo"].replace("_", "").isalpha() or len(i["tipo"]) > 40
                or not self._lista(i["refs"])
                or not all(type(r) is str and r in d.vista.por_ref for r in i["refs"])):
            raise ErrorContrato("alerta_invalida")
        if len(self.__alertas) >= MAX_ALERTAS:
            raise ErrorContrato("limite_sesion")
        q = {"asiento": self.__asiento, "decision": d.enlace["decision"], "clase": clase,
             "intencion": {"tipo": i["tipo"], "refs": list(i["refs"])},
             "prefijo_privado": len(self.__registro), "alcance": d.alcance}
        self.__alertas.append(q)
        # Una alerta no valida/descarta nada, ni aplica acción ni consume RNG.
        return {"v": VERSION, "tipo": "alerta_recibida", "ejecutada": False}

    def _elegir(self, req, d):
        if self.__sombra:
            raise ErrorContrato("solo_sombra")
        token = req.get("id")
        if type(token) is not str or token not in d.opciones:
            raise ErrorContrato("referencia_invalida")
        g, j = self.__juego, self.__asiento
        a = d.opciones[token]
        if d.alcance == "combate_sugerencias_no_exhaustivas":
            try:
                g.validar_declaracion_combate(a, j)
            except GameError:
                raise ErrorContrato("no_legal") from None
        elif d.alcance == "paso_d_impresiones_auditadas":
            es_forma_lab = (self.__laboratorio_doble and (
                ficha_belial_paso_d(g, j, a, d.vista) is not None
                or ficha_dragon_dorado_paso_d(g, j, a, d.vista) is not None
                or ficha_anular_competitivo(g, j, a, d.vista) is not None))
            if (marco_publicable(g, j) is None
                    or not (es_forma_lab or respuesta_publicable(g, j, a, d.vista))
                    or a not in g.acciones_legales(j)):
                raise ErrorContrato("no_legal")
        elif d.alcance == "laboratorio_disparo_opcional" and self.__laboratorio_doble:
            disparo = disparo_opcional_propio(g, j, d.vista, g.acciones_legales(j))
            if disparo is None or not any(x == a for x, _ in disparo[1]):
                raise ErrorContrato("no_legal")
        elif d.alcance == "laboratorio_mostradas_adivina" and self.__laboratorio_doble:
            mostradas=adivina_mostradas(g,j,d.vista,g.acciones_legales(j))
            if mostradas is None or not any(x == a for x, _ in mostradas[1]):
                raise ErrorContrato("no_legal")
        elif d.alcance == "laboratorio_mostradas_liberona" and self.__laboratorio_doble:
            publicadas=liberona_mostradas(g,j,d.vista,g.acciones_legales(j))
            if publicadas is None or not any(x == a for x, _ in publicadas[1]):
                raise ErrorContrato("no_legal")
        elif d.alcance == "laboratorio_busqueda_propia" and self.__laboratorio_doble:
            opciones = busqueda_propia(g, j, d.vista, g.acciones_legales(j))
            if opciones is None or not any(x == a for x, _ in opciones[1]):
                raise ErrorContrato("no_legal")
        elif d.alcance == "laboratorio_doble_superficie_parcial" and self.__laboratorio_doble:
            if ficha_laboratorio(g, j, a, d.vista) is None or a not in g.acciones_legales(j):
                raise ErrorContrato("no_legal")
        else:
            raise ErrorContrato("no_legal")
        self._aplicar(a, "asiento_externo")
        return {"v": VERSION, "tipo": "aplicada"}

    def _aplicar(self, a, origen):
        g = self.__juego
        self.__dec = None
        inicio = len(g.state.log.events)
        actor = g.quien_decide()
        try:
            g.aplicar(a)
            if any(e.tipo in RECHAZOS for e in g.state.log.events[inicio:]):
                raise ContradiccionMotor("rechazo autoritativo")
        except Exception as exc:
            self.__bloqueada = True
            self.__registro.append({"asiento": actor, "accion": a.key(), "origen": origen,
                                    "estado": "contradiccion", "clase": type(exc).__name__})
            raise ContradiccionMotor("Detener; no repetir ni jugar fallback") from exc
        self.__registro.append({"asiento": actor, "accion": a.key(), "origen": origen,
                                "estado": "aplicada"})

    def avanzar_automatico(self):
        if self.__bloqueada:
            raise ContradiccionMotor("sesión detenida")
        g = self.__juego
        if not (g.pendientes_mul or g.elecciones):
            antes = (g.state.turno, g.state.tp, len(g.state.log.events))
            g.auto_avanzar()
            if antes != (g.state.turno, g.state.tp, len(g.state.log.events)):
                self.__dec = None

    def aplicar_local(self, a, *, origen="bot_local"):
        """Solo host: sombra/bot/fallback etiquetado, no accesible por JSONL."""
        if self.__bloqueada:
            raise ContradiccionMotor("sesión detenida")
        if origen not in ("bot_local", "sombra", "fallback_timeout", "fallback_limite", "fallback_cobertura",
                           "forzada_motor", "fallback_invalida", "fallback_equivalente"):
            raise ValueError("origen inválido")
        if a not in self.__juego.acciones_legales():
            raise ValueError("acción local no ofrecida")
        self._aplicar(a, origen)

    @staticmethod
    def _error(codigo):
        return {"v": VERSION, "tipo": "rechazada", "codigo": codigo}

    def jsonl(self, linea: str) -> str:
        """Una línea de entrada → una línea de salida; excepciones nativas no salen."""
        try:
            req = decodificar(linea)
            if type(req) is not dict or type(req.get("v")) is not int or req["v"] != VERSION:
                raise ErrorContrato("mensaje_invalido")
            t = req.get("tipo")
            if t == "observar" and _iguales(req, BASE):
                return codificar(self.observar())
            registros = {
                "preparar": ({"intencion"}, self._preparar),
                "reportar": ({"clase", "intencion"}, self._reportar),
                "elegir": ({"id"}, self._elegir),
            }
            if type(t) is not str or t not in registros:
                raise ErrorContrato("mensaje_invalido")
            extras, invocar = registros[t]
            if not _iguales(req, BASE | ENLACE | extras):
                raise ErrorContrato("mensaje_invalido")
            return codificar(invocar(req, self._ligar(req)))
        except ErrorContrato as exc:
            return codificar(self._error(str(exc)))
        except (UnicodeError, ValueError, RecursionError):
            return codificar(self._error("mensaje_invalido"))
        except ContradiccionMotor:
            return codificar(self._error("sesion_detenida"))
