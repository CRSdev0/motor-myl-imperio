"""Autoría de decisiones encadenadas: estado del árbitro LAB, jamás reglas."""
from __future__ import annotations

from dataclasses import dataclass

# Límite extra por transacción, no una ampliación global de la política IA.
RESERVA_POR_TRAMO = 24
_INICIOS = frozenset((
    "jugar_carta", "poner_oro", "activar_habilidad",
    "elegir_cartas", "elegir_opcion", "elegir_orden",
))


def _misma(coleccion, x):
    return any(a is x for a in coleccion)


@dataclass
class _Tramo:
    reserva_usada: int = 0
    elecciones: tuple = ()
    marcos: tuple = ()


class Continuidad:
    """Hasta cerrar las elecciones derivadas de la acción real de un asiento.

    Vincula objetos vivos, no claves/UIDs serializados ni simplemente turno o
    asiento. Una respuesta conserva el vínculo si reabre el proceso, pero es
    una jugada distinta y se ofrece según el perfil normal del laboratorio.
    """
    def __init__(self):
        self._tramos = {}

    @staticmethod
    def previo(game):
        return tuple(game.elecciones), tuple(game.en_curso)

    def frontera(self, game):
        if not game.elecciones:
            self._tramos.clear()

    def despues(self, game, asiento, tipo, origen, previo):
        elecciones, marcos = self.previo(game)
        if not elecciones:
            self._tramos.clear()
            return
        antes, marcos_antes = previo
        cabecera = antes[0] if antes else None
        nuevos = tuple(p for p in elecciones if not _misma(antes,p))
        marcos_nuevos = tuple(m for m in marcos if not _misma(marcos_antes,m))
        # Una respuesta o un paso automático del mismo proceso puede reemplazar
        # el objeto Pendiente; conservamos sus nuevos descendientes, no otras
        # elecciones prefabricadas que ya estaban en la cola.
        for j,tramo in tuple(self._tramos.items()):
            ligado=_misma(tramo.elecciones,cabecera) or (
                cabecera is not None and any(m.id==cabecera.marco for m in tramo.marcos)
            )
            tramo.elecciones=tuple(p for p in tramo.elecciones if _misma(elecciones,p))
            tramo.marcos=tuple(m for m in tramo.marcos if _misma(marcos,m))
            if ligado:
                tramo.elecciones+=nuevos
                tramo.marcos+=marcos_nuevos
            if not (tramo.elecciones or tramo.marcos):
                del self._tramos[j]
        if origen=="actor_real" and tipo in _INICIOS:
            # P. ej. marcar otra carta conserva el mismo pendiente, mientras
            # jugar Poción crea la primera ranura de blanco antes de pagar.
            parte=nuevos+(cabecera,) if cabecera is not None and _misma(elecciones,cabecera) else nuevos
            if parte or marcos_nuevos:
                tramo=self._tramos.setdefault(asiento,_Tramo())
                tramo.elecciones+=tuple(p for p in parte if not _misma(tramo.elecciones,p))
                tramo.marcos+=tuple(m for m in marcos_nuevos if not _misma(tramo.marcos,m))

    def protege(self, game, asiento):
        p=game.elecciones[0] if game.elecciones else None
        tramo=self._tramos.get(asiento)
        return bool(tramo is not None and p is not None and p.jugador==asiento
                    and p.tipo.value!="respuesta"
                    and (_misma(tramo.elecciones,p) or any(m.id==p.marco for m in tramo.marcos)))

    def disponibles(self, asiento):
        tr=self._tramos.get(asiento)
        return RESERVA_POR_TRAMO-tr.reserva_usada if tr is not None else 0

    def consumir(self, asiento):
        if self.disponibles(asiento)<=0:
            raise ValueError("reserva agotada")
        self._tramos[asiento].reserva_usada+=1

    def rearmar_tras_pausa(self, asiento):
        # Requiere reanudar explícitamente desde el host, no un ciclo automático.
        tr=self._tramos.get(asiento)
        if tr is not None:
            tr.reserva_usada=0
