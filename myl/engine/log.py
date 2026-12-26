"""Registro de eventos: replay, undo y debugging de reglas.

Toda mutacion del estado pasa por aqui. Eso da tres cosas gratis:
  1. Replay exacto de una partida a partir de (semilla, acciones).
  2. Diffs legibles cuando un test falla.
  3. Traza para entender por que la IA eligio lo que eligio.
"""

from __future__ import annotations

import copy
import json
from contextlib import contextmanager
from collections.abc import Callable
from contextvars import ContextVar, Token
from dataclasses import dataclass, field
from typing import Any, Iterator


@dataclass(frozen=True, slots=True)
class ContextoResolucionCriterios:
    """Identidad inmutable de una resolución interpretativa.

    Una resolución puede originar varios eventos y sobrevivir una elección.
    Las invocaciones anidadas reciben una identidad propia y enlazan el padre.
    """

    partida_id: str
    referencia: str
    referencia_padre: str | None
    referencia_accion_iniciadora: str | None


@dataclass(frozen=True, slots=True)
class Event:
    tick: int
    tipo: str
    jugador: int | None
    datos: dict[str, Any] = field(default_factory=dict)
    #: La traza interna es completa; esta marca controla las vistas para
    #: jugadores. `None` significa que el evento es publico para la mesa.
    destinatarios_privados: tuple[int, ...] | None = None
    #: Enlaces de auditoría exclusivamente internos; nunca forman parte de
    #: to_dict() ni de una vista de jugador.
    auditoria_interna: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "tick": self.tick,
            "tipo": self.tipo,
            "jugador": self.jugador,
            **self.datos,
        }

    def __str__(self) -> str:
        extra = " ".join(f"{k}={v}" for k, v in self.datos.items())
        quien = "-" if self.jugador is None else f"P{self.jugador}"
        return f"[{self.tick:>5}] {quien:>3} {self.tipo:<24} {extra}"


class EventLog:
    """Registro de eventos: replay, undo, debugging y AUDITORIA DE REGLAS.

    Cada evento lleva automatico el turno y el punto de temporizacion en que
    se emitio. Sin eso el log no es autosuficiente: no se puede verificar
    desde el log que "en el primer turno no se roba" (DAR 4.3) ni que un Oro
    se pone una sola vez por turno, porque nada de eso queda registrado.

    ``contexto`` es un callable que devuelve un dict; se invoca en cada ``add``
    y se fusiona con los datos del evento.

    Los datos se COPIAN al entrar. Sin esa copia el log se reescribe solo: si el
    motor pasa una lista que luego vacia con ``.clear()`` (por ejemplo
    ``self.atacantes`` tras resolver el combate), el evento ya registrado
    muestra la lista vacia. Es un fallo silencioso y muy caro aqui, porque el
    auditor de reglas lee el log: si el log se altera retroactivamente, las
    reglas dejan de estar verificandose y empiezan a dar verde por falta de
    datos.
    """

    __slots__ = (
        "_events", "contexto", "tick", "partida_id", "contexto_criterios",
        "_secuencia_resolucion", "_contexto_resolucion_criterios",
    )

    def __init__(
        self, contexto: Callable[[], dict] | None = None, *,
        partida_id: str | None = None,
    ) -> None:
        self._events: list[Event] = []
        self.tick = 0
        self.contexto = contexto
        self.partida_id = partida_id
        self.contexto_criterios: Callable[[], dict[str, Any]] | None = None
        self._secuencia_resolucion = 0
        self._contexto_resolucion_criterios: ContextVar[
            ContextoResolucionCriterios | None
        ] = ContextVar(f"eventlog_resolucion_{id(self)}", default=None)

    def set_contexto(self, fn: Callable[[], dict]) -> None:
        self.contexto = fn

    def set_contexto_criterios(
        self, fn: Callable[[], dict[str, Any]],
    ) -> None:
        """Asocia una aplicación con su contexto de acción sin afectar el log general."""
        self.contexto_criterios = fn

    @property
    def contexto_resolucion_criterios_actual(
        self,
    ) -> ContextoResolucionCriterios | None:
        return self._contexto_resolucion_criterios.get()

    @contextmanager
    def nueva_resolucion_criterios(
        self,
    ) -> Iterator[ContextoResolucionCriterios]:
        """Abre una resolución nueva, enlazada a la resolución activa si existe."""
        padre = self.contexto_resolucion_criterios_actual
        contexto_aplicacion: dict[str, Any] = {}
        if self.contexto_criterios is not None:
            try:
                contexto_aplicacion = dict(self.contexto_criterios() or {})
            except Exception:  # noqa: BLE001 - auditoría no debe romper el juego
                contexto_aplicacion = {}
        partida_id = (
            self.partida_id
            or contexto_aplicacion.get("partida_id")
            or "partida-sin-id"
        )
        self._secuencia_resolucion += 1
        contexto = ContextoResolucionCriterios(
            partida_id=str(partida_id),
            referencia=(
                f"{partida_id}:resolucion:{self._secuencia_resolucion}"
            ),
            referencia_padre=(None if padre is None else padre.referencia),
            referencia_accion_iniciadora=(
                contexto_aplicacion.get("accion_id")
            ),
        )
        token = self._contexto_resolucion_criterios.set(contexto)
        try:
            yield contexto
        finally:
            self._contexto_resolucion_criterios.reset(token)

    @contextmanager
    def continuar_resolucion_criterios(
        self, contexto: ContextoResolucionCriterios | None,
    ) -> Iterator[ContextoResolucionCriterios]:
        """Restaura una resolución capturada sin crear otra referencia."""
        if contexto is None:
            with self.nueva_resolucion_criterios() as nuevo:
                yield nuevo
            return
        if not isinstance(contexto, ContextoResolucionCriterios):
            raise TypeError("contexto de resolución de criterios inválido")
        token: Token = self._contexto_resolucion_criterios.set(contexto)
        try:
            yield contexto
        finally:
            self._contexto_resolucion_criterios.reset(token)

    @staticmethod
    def _snapshot(valor: Any) -> Any:
        """Copia defensiva de un valor para que el log sea inmutable.

        Solo se copian los contenedores mutables. Las instancias de ``CardInst``
        se dejan por referencia a proposito: son la fuente de verdad y copiarlas
        daria al log una foto mentirosa del estado.
        """
        if isinstance(valor, (list, dict, set, bytearray)):
            return copy.deepcopy(valor)
        return valor

    def _add(self, tipo: str, jugador: int | None,
             destinatarios_privados: tuple[int, ...] | None,
             datos: dict[str, Any], *,
             auditoria_interna: dict[str, Any] | None = None) -> Event:
        self.tick += 1
        if self.contexto is not None:
            try:
                ctx = self.contexto()
            except Exception:  # noqa: BLE001 - el log nunca debe romper el juego
                ctx = {}
            # el contexto no pisa datos explicitos
            for k, v in ctx.items():
                datos.setdefault(k, v)
        ev = Event(
            tick=self.tick,
            tipo=tipo,
            jugador=jugador,
            datos={k: self._snapshot(v) for k, v in datos.items()},
            destinatarios_privados=destinatarios_privados,
            auditoria_interna={
                k: self._snapshot(v)
                for k, v in (auditoria_interna or {}).items()
            },
        )
        self._events.append(ev)
        return ev

    def add(self, tipo: str, jugador: int | None = None, **datos: Any) -> Event:
        """Agrega un evento público.

        Los eventos privados nuevos deben entrar por ``add_privado``. El log
        completo sigue siendo una herramienta interna de auditoría.
        """
        return self._add(tipo, jugador, None, datos)

    def accion_de_auditoria(self, jugador: int, accion: str) -> Event:
        """Mismo registro interno de acción, sin audiencia de juego."""
        return self._add("accion", jugador, (), {"acc": accion})

    def barajar_elegido(
        self, jugador: int, *, clave: str, barajadas: list[int],
        mano_no_mostrada: bool | None = None,
    ) -> Event:
        """Mantiene el movimiento interno; sólo proyecta lo autorizado."""
        meta = {} if mano_no_mostrada is None else {"mano_no_mostrada": mano_no_mostrada}
        return self._add(
            "barajar_elegido", jugador, None, {"clave": clave, "barajadas": barajadas},
            auditoria_interna=meta,
        )

    def add_privado(
        self,
        evento: str,
        jugador: int | None = None,
        *,
        destinatarios: tuple[int, ...] | list[int],
        _auditoria_interna: dict[str, Any] | None = None,
        **datos: Any,
    ) -> Event:
        """Registra contenido interno visible solo a los jugadores indicados."""
        audiencia = tuple(sorted(set(int(p) for p in destinatarios)))
        datos = dict(datos)
        datos["publica"] = False
        datos["destinatarios"] = list(audiencia)
        return self._add(
            evento, jugador, audiencia, datos,
            auditoria_interna=_auditoria_interna,
        )

    def registrar_criterio_provisional_aplicado(
        self, criterio: str, version_documental: str, escenario: str, *,
        destinatarios: tuple[int, ...] | list[int],
        solo_auditoria: bool = False,
        jugador_aplicacion: int | None = None,
    ) -> Event:
        """Anota privadamente una aplicación efectiva de un criterio.

        Los metadatos documentales también pueden identificar el motivo de una
        decisión basada en cartas o recursos ocultos. Por eso no existe una
        emisión pública por defecto: el llamador debe indicar la audiencia que
        ya está autorizada a conocer ese contexto. El historial interno
        conserva el evento completo y las proyecciones excluyen por entero a
        quienes no pertenecen a ella.
        """
        if type(solo_auditoria) is not bool:
            raise ValueError("solo_auditoria debe ser booleano estricto")
        if (
            not isinstance(destinatarios, (tuple, list))
            or any(type(p) is not int or p < 0 for p in destinatarios)
            or (not solo_auditoria and not destinatarios)
            or (solo_auditoria and destinatarios)
            or (jugador_aplicacion is not None
                and (type(jugador_aplicacion) is not int
                     or jugador_aplicacion < 0))
        ):
            raise ValueError(
                "un evento de criterio requiere audiencia privada explícita "
                "o solo_auditoria=True, y jugador de aplicación válido"
            )
        contexto_resolucion = self.contexto_resolucion_criterios_actual
        if contexto_resolucion is None:
            # Las rutas directas (fuera de Game.aplicar/aplicar_programa)
            # reciben una resolución propia. Una API llamadora que produce
            # varios avisos debe abrir un ámbito alrededor de esa operación.
            with self.nueva_resolucion_criterios():
                return self.registrar_criterio_provisional_aplicado(
                    criterio, version_documental, escenario,
                    destinatarios=destinatarios,
                    solo_auditoria=solo_auditoria,
                    jugador_aplicacion=jugador_aplicacion,
                )
        contexto = {}
        if self.contexto_criterios is not None:
            try:
                contexto = dict(self.contexto_criterios() or {})
            except Exception:  # noqa: BLE001 - auditoría no debe romper el juego
                contexto = {}
        partida_id = contexto_resolucion.partida_id
        tick_evento = self.tick + 1
        referencia_evento = f"{partida_id}:evento:{tick_evento}"
        referencia_accion_actual = contexto.get("accion_id")
        auditoria = {
            "partida_id": partida_id,
            "referencia_evento": referencia_evento,
            "referencia_resolucion": contexto_resolucion.referencia,
            "referencia_resolucion_padre": contexto_resolucion.referencia_padre,
            # Compatibilidad: referencia_accion sigue apuntando a la acción
            # que estaba ejecutándose al emitirse el evento.
            "referencia_accion": referencia_accion_actual,
            "referencia_accion_actual": referencia_accion_actual,
            "referencia_accion_iniciadora": (
                contexto_resolucion.referencia_accion_iniciadora
            ),
            "turno": contexto.get("turno"),
            "tp": contexto.get("tp"),
            "jugador_aplicacion": (
                jugador_aplicacion
                if jugador_aplicacion is not None
                else contexto.get("jugador_aplicacion")
            ),
        }
        datos = dict(
            criterio=criterio,
            version_documental=version_documental,
            escenario=escenario,
            mensaje=f"Criterio provisional aplicado — {criterio}",
        )
        if solo_auditoria:
            datos["solo_auditoria"] = True
        return self.add_privado(
            "criterio_provisional_aplicado",
            destinatarios=destinatarios,
            _auditoria_interna=auditoria,
            **datos,
        )

    # -- lectura ------------------------------------------------------
    def __len__(self) -> int:
        return len(self._events)

    def __iter__(self):
        return iter(self._events)

    def __getitem__(self, i):
        return self._events[i]

    @property
    def events(self) -> list[Event]:
        return self._events

    def last(self, n: int = 1) -> list[Event]:
        return self._events[-n:]

    def of_type(self, *tipos: str) -> list[Event]:
        return [e for e in self._events if e.tipo in tipos]

    def render(self, last: int | None = None) -> str:
        evs = self._events if last is None else self._events[-last:]
        return "\n".join(str(e) for e in evs)

    def to_json(self, indent: int | None = None) -> str:
        """Exporta la traza interna completa; no usar como vista de jugador."""
        eventos = []
        for evento in self._events:
            fila = evento.to_dict()
            if evento.destinatarios_privados is not None:
                fila["_destinatarios_privados"] = list(
                    evento.destinatarios_privados,
                )
            if evento.auditoria_interna:
                fila["_auditoria_interna"] = copy.deepcopy(
                    evento.auditoria_interna,
                )
            eventos.append(fila)
        return json.dumps(eventos, indent=indent)

    @classmethod
    def desde_json(cls, contenido: str | list[dict[str, Any]]) -> "EventLog":
        """Recupera una traza interna exportada por to_json()."""
        filas = json.loads(contenido) if isinstance(contenido, str) else contenido
        if not isinstance(filas, list):
            raise ValueError("la exportación EventLog debe ser una lista de eventos")
        log = cls()
        for fila in filas:
            if not isinstance(fila, dict):
                raise ValueError("evento exportado mal formado")
            datos = dict(fila)
            tick = datos.pop("tick", None)
            tipo = datos.pop("tipo", None)
            jugador = datos.pop("jugador", None)
            audiencia_interna = datos.pop("_destinatarios_privados", None)
            auditoria = datos.pop("_auditoria_interna", {})
            if type(tick) is not int or tick <= 0 or type(tipo) is not str:
                raise ValueError("tick o tipo de evento exportado inválido")
            if audiencia_interna is None:
                if datos.get("publica") is False:
                    audiencia_interna = datos.get("destinatarios", ())
                else:
                    audiencia_interna = None
            if audiencia_interna is not None:
                if (not isinstance(audiencia_interna, list)
                        or any(type(p) is not int or p < 0
                               for p in audiencia_interna)):
                    raise ValueError("audiencia privada exportada inválida")
                audiencia = tuple(audiencia_interna)
            else:
                audiencia = None
            if not isinstance(auditoria, dict):
                raise ValueError("metadatos de auditoría exportados inválidos")
            log._events.append(Event(
                tick=tick, tipo=tipo, jugador=jugador, datos=datos,
                destinatarios_privados=audiencia,
                auditoria_interna=copy.deepcopy(auditoria),
            ))
            log.tick = max(log.tick, tick)
            if auditoria.get("partida_id") and log.partida_id is None:
                log.partida_id = str(auditoria["partida_id"])
            referencia_resolucion = auditoria.get("referencia_resolucion")
            prefijo = f"{log.partida_id}:resolucion:"
            if isinstance(referencia_resolucion, str) and referencia_resolucion.startswith(prefijo):
                try:
                    log._secuencia_resolucion = max(
                        log._secuencia_resolucion,
                        int(referencia_resolucion[len(prefijo):]),
                    )
                except ValueError:
                    pass
            referencia_padre = auditoria.get("referencia_resolucion_padre")
            if isinstance(referencia_padre, str) and referencia_padre.startswith(prefijo):
                try:
                    log._secuencia_resolucion = max(
                        log._secuencia_resolucion,
                        int(referencia_padre[len(prefijo):]),
                    )
                except ValueError:
                    pass
        return log

    def situaciones_criterio_provisionales_para(
        self, jugador: int,
    ) -> list[dict[str, str]]:
        """Proyección mínima para UI; excluye escenario, acción y datos internos."""
        if type(jugador) is not int or jugador < 0:
            raise ValueError("jugador debe ser un índice entero estricto")
        salida = []
        for evento in self._events:
            if (evento.tipo != "criterio_provisional_aplicado"
                    or evento.destinatarios_privados is None
                    or jugador not in evento.destinatarios_privados):
                continue
            criterio = str(evento.datos.get("criterio", ""))
            version = str(evento.datos.get("version_documental", ""))
            salida.append({
                "tipo": "situacion_criterio_provisional",
                "criterio": criterio,
                "version_documental": version,
                "mensaje": (
                    f"Situación {criterio}: se aplicó un criterio "
                    "interpretativo provisional"
                ),
            })
        return salida

    def eventos_visibles_para(self, jugador: int | None = None) -> list[dict[str, Any]]:
        """Proyección segura: sin eventos privados ajenos ni sus huecos de tick.

        ``jugador=None`` produce la vista pública. Un entero produce la vista
        pública más la información dirigida a ese jugador. Los ticks de la
        proyección son locales a esa vista y no filtran cuántos eventos ocultos
        se intercalaron.
        """
        visibles = [
            e for e in self._events
            if e.destinatarios_privados is None
            or (jugador is not None and jugador in e.destinatarios_privados)
        ]
        salida: list[dict[str, Any]] = []
        for tick_vista, evento in enumerate(visibles, start=1):
            # `Event.to_dict` crea el diccionario exterior, pero conserva las
            # referencias a listas y diccionarios anidados de `Event.datos`.
            # Cada proyección debe ser una instantánea independiente: ni el
            # cliente ni otra vista pueden reescribir el historial de auditoría.
            fila = copy.deepcopy(evento.to_dict())
            fila["tick"] = tick_vista
            if evento.tipo == "robar":
                # El número robado puede verse, pero los UID de la Mano no.
                # La traza interna conserva ``cartas`` para auditar la partida.
                fila.pop("cartas", None)
            if evento.tipo == "barajar_elegido":
                clave = fila.get("clave")
                zona = clave.rsplit(":", 1)[-1] if isinstance(clave, str) else None
                de_mano = zona in ("mano", "mano_rival")
                # Para un replay anterior sin marca, la revelacion textual
                # sigue visible en su propio evento Mostrar. No se reexpone
                # en el resumen una lista de UID potencialmente reservada.
                reservada = evento.auditoria_interna.get(
                    "mano_no_mostrada", fila.pop("_mano_no_mostrada", de_mano))
                if reservada is True:
                    cartas = fila.pop("barajadas", ())
                    fila.pop("clave", None)
                    fila.update(tipo="barajar_elegido_resumen",
                                cantidad=len(cartas) if isinstance(cartas, (tuple,list)) else 0,
                                origen=zona if de_mano else "mano")
            salida.append(fila)
        return salida

    def to_json_publico(self, indent: int | None = None) -> str:
        return json.dumps(self.eventos_visibles_para(), indent=indent)

    def to_json_para(self, jugador: int, indent: int | None = None) -> str:
        return json.dumps(self.eventos_visibles_para(jugador), indent=indent)

    def render_publico(self) -> str:
        return self._render_visible(self.eventos_visibles_para())

    def render_para(self, jugador: int) -> str:
        return self._render_visible(self.eventos_visibles_para(jugador))

    @staticmethod
    def _render_visible(eventos: list[dict[str, Any]]) -> str:
        lineas = []
        for evento in eventos:
            tick = evento.get("tick", 0)
            jugador = evento.get("jugador")
            quien = "-" if jugador is None else f"P{jugador}"
            extra = " ".join(
                f"{k}={v}" for k, v in evento.items()
                if k not in ("tick", "tipo", "jugador")
            )
            lineas.append(f"[{tick:>5}] {quien:>3} "
                          f"{evento.get('tipo', ''):<24} {extra}".rstrip())
        return "\n".join(lineas)

    def clear(self) -> None:
        self._events.clear()
        self.tick = 0
