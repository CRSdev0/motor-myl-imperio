"""Disparadores de habilidades: la maquinaria de la Fase 6b.

Un disparador es la RELACION entre un evento ("cuando entra en juego") y un
programa de efectos ("roba una carta"). El motor no sabe que Cain roba una
carta: sabe que, cuando la instancia 42 entra en juego, hay un disparador
registrado con el verbo ``robar``.

Por que un registro y no una condicion en cada sitio
----------------------------------------------------
Porque las habilidades tienen LIMITE y VENTANA, y esas dos cosas se centralizan
mucho mejor en un unico sitio. Si cada efecto comprobara por su cuenta si ya se
uso este turno, habria once sitios donde olvidarse. Aqui hay uno, y ademas el
limite ya quedo implementado y probado aparte (tests/test_limite_activacion.py).

El ETB tiene un detalle que parece obvio y no lo es
--------------------------------------------------
"Cuando entra en juego" se dispara cuando la carta ENTRA, y la carta puede
entrar por tres caminos distintos: jugarla, un efecto que la pone en juego, o
un efecto que la saca del Destierro. Los tres son "entra en juego". Por eso el
disparador se dispara DESPUES del movimiento (mover es el punto unico por el que
pasa todo cambio de zona) y no en el codigo de "jugar carta": si se disparara
aqui, las cartas que pone un efecto no tendrian su ETB.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from .cards import CardInst

if TYPE_CHECKING:  # pragma: no cover - solo para tipos
    from .game import Game


@dataclass
class Disparador:
    """Una habilidad disparadaanclado a una carta.

    ``clave`` identifica la habilidad DENTRO de la carta. Dos habilidades
    "una vez por turno" de la misma carta son dos Disparadores con claves
    distintas: si compartieran clave, usar una bloquearia a la otra, que es
    justo lo que el test L4 del limite comprueba.
    """

    #: "Cuando entra en juego", "una vez por turno", "en tu Vigilia"...
    evento: str
    #: Identificador unico de ESTA habilidad dentro de la carta.
    clave: str
    #: Verbos a aplicar, en orden.
    verbos: list[str]
    #: Parametros que se pasan a los verbos (n, objetivo...).
    params: dict[str, Any] = field(default_factory=dict)
    #: True si el efecto se resuelve al declararse (ETB) o tras la ventana de
    #: respuesta. El DAR 6.B obliga a dejar ventana de respuesta entre la
    #: declaracion (Paso A) y la resolucion (Paso E), asi que TODOS los
    #: disparadores abren ventana. Se deja el campo porque algunos efectos
    #: (los que no hacen objetivo) se resuelven en el mismo paso.
    abre_ventana: bool = True
    #: Donde puede estar la carta para que esto dispare. Vacío = cualquiera.
    zonas_validas: frozenset = frozenset()
    #: Si el disparador ya se resolvio en este turno y no puede volver a
    #: dispararse (se usa para el limite por turno, no para el de zona).
    ya_usado_turno: int = -1
    #: Identidad de copia para disparadores cargados desde la declaración de
    #: una carta. ``None`` conserva disparadores registrados externamente (por
    #: ejemplo, fixtures) sin ligarlos a una copia concreta.
    identidad_copia: int | None = None
    #: Clasificación explícita para la declaración colectiva de 7.4. False es
    #: el valor histórico: toda tarea sin metadata sigue siendo obligatoria.
    opcional: bool = False


class Registro:
    """Los disparadores de la partida, indexados por carta.

    Vive en el ``Game``, no en el ``GameState``: es una estructura de control
    del motor de efectos, no estado de juego. Si viviera en el estado, al
    clonar o al serializar para replay se arrastraria en el log.
    """

    __slots__ = ("_por_carta",)

    def __init__(self) -> None:
        self._por_carta: dict[int, list[Disparador]] = {}

    def registrar(self, uid: int, disp: Disparador) -> None:
        self._por_carta.setdefault(uid, []).append(disp)

    def quitar(self, uid: int) -> None:
        """Olvida los disparadores de una carta.

        Se llama al salir de la zona de juego. Un disparador de "Cuando entra en
        juego" no puede volver a dispararse para esa instancia porque la
        instancia ya no esta en juego, y la siguiente vez que entre sera una
        copia distinta con su propio registro.
        """
        self._por_carta.pop(uid, None)

    def limpiar_declarativos(self, uid: int) -> int:
        """Retira registros reconstruibles desde la declaración de la carta.

        Los disparadores etiquetados pertenecen al índice derivado de la copia
        actual y se vuelven a registrar al preparar una entrada. Los
        disparadores sin identidad son registros externos explícitos (como los
        de fixtures) y se conservan. Las tareas ya capturadas mantienen su
        referencia al objeto ``Disparador`` y pueden terminar aunque el índice
        vivo cambie.
        """
        actuales = self._por_carta.get(uid)
        if not actuales:
            return 0
        conservados = [
            disp for disp in actuales
            if disp.identidad_copia is None
        ]
        retirados = len(actuales) - len(conservados)
        if conservados:
            self._por_carta[uid] = conservados
        else:
            self._por_carta.pop(uid, None)
        return retirados

    def de(self, uid: int) -> list[Disparador]:
        return self._por_carta.get(uid, [])

    def limpiar_zona(self, inst: CardInst) -> None:
        if not inst.zona.en_juego:
            self.quitar(inst.uid)

    def limpiar_no_en_juego(self, juego: Game) -> int:
        """Pasa por todas las cartas y olvida las que ya no estan en juego.

        Se usa como red de seguridad: si un movimiento nuevo se colara sin pasar
        por ``limpiar_zona``, esto lo recoge igual. Preferible un registro con
        basura que un disparador disparandose sobre una carta en el Cementerio.
        """
        quitados = 0
        for jugador in juego.state.jugadores:
            for inst in jugador.todas():
                if not inst.zona.en_juego and inst.uid in self._por_carta:
                    self.quitar(inst.uid)
                    quitados += 1
        return quitados

    def __len__(self) -> int:
        return sum(len(v) for v in self._por_carta.values())

    def tiene_evento(self, evento: str) -> bool:
        """¿Hay algun disparador registrado para ``evento``? (consulta barata).

        La usan los observadores que, como ``ataque_declarado`` (#1007), se
        despachan en un punto muy caliente (cada declaracion de ataque). Evita
        recorrer la mesa cuando ninguna carta usa ese evento.
        """
        return any(d.evento == evento
                   for disparadores in self._por_carta.values()
                   for d in disparadores)
