"""Elecciones del jugador: la parte del motor que antes se decidia sola.

El problema que resuelve
------------------------
Hasta ahora, cuando una carta decia "busca UNA carta Azi" y habia tres en el
Castillo, el motor se llevaba la primera. Tambien cuando decia "Baraja HASTA dos
cartas" aplicaba el maximo. Y "Elige un efecto" no existia.

Eso son tres silencios con la misma causa: un efecto que el jugador deberia
decidir se resolvia con un default invisible. El DAR lo dice de otra manera
(Glosario "Buscar"): *"Siempre que se busque una carta, esta va a la mano del
controlador del efecto"*, y el jugador elige la que quiere. No "la primera valida".

Como se pausa un efecto
----------------------
El truco esta en que un efecto NO se ejecuta de golpe. Cuando necesita una
decision, devuelve una ``EleccionPendiente`` con **los pasos que quedan por
ejecutar**, y ``aplicar_programa`` se detiene ahi. Cuando el jugador elige,
``Game.aplicar`` recoge la eleccion, ejecuta los pasos con la eleccion ya
resuelta, y sigue.

Se guarda el RESTO del programa, no una funcion de continuacion, a proposito: un
``lambda`` no se puede loguear ni comparar ni serializar, y el log de este motor
es la unica evidencia que sirve para depurar un efecto que fallo tres turnos
despues.

Invariante
----------
Mientras haya una eleccion pendiente, ``acciones_legales()`` devuelve SOLO las
acciones de esa eleccion. Es lo que impide que un jugador pueda hacer otra cosa
en medio: en el DAR, la eleccion de objetivos del Paso A bloquea el resto del
turno, y mezclarlo permitiria hacer trampas del tipo "miro el Castillo, veo que
no me sirve, y juego otra cosa".
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class TipoEleccion(str, Enum):
    """Que clase de decision espera el efecto."""

    #: Cuantas cartas de las candidatas. `minimo` puede ser 0 ("hasta N").
    CARTAS = "cartas"
    #: Entre cual de las opciones declaradas.
    OPCION = "opcion"
    #: Construye de manera sucesiva un orden exacto de UID.
    ORDEN = "orden"
    #: Ventana de respuesta (Paso D, F1 etapa 4; ECL-004 Q1). Le toca decidir
    #: a ``jugador`` (dueño del turno `turno` dentro de `orden`); responde con
    #: una jugada/activación legal o con ``NO_RESPONDER``. La continuación
    #: (Paso E del marco y lo exterior) viaja en ``programa_restante``.
    RESPUESTA = "respuesta"


@dataclass
class EleccionPendiente:
    """Una decision que el motor no puede tomar por el jugador.

    ``programa_restante`` son los pasos que faltan por ejecutar cuando se
    resuelva. Si esta vacio, el efecto se termina con la eleccion.
    """

    clave: str
    jugador: int
    tipo: TipoEleccion
    prompt: str
    #: Identificadores de candidatos. Para CARTAS/ORDEN de cartas son UID;
    #: una ORDEN puede usar tokens cuando ordena habilidades u otros elementos.
    candidatos: tuple[int, ...] = ()
    #: Claves de las opciones. Vacio en una eleccion de cartas.
    opciones: tuple[str, ...] = ()
    #: Etiquetas visibles para elecciones ORDEN cuyos elementos son
    #: habilidades/contextos y no UID de cartas. La clave entera es el token
    #: que viaja por Action.elegir_orden; el texto permite presentarlo sin
    #: fingir que representa una carta física.
    orden_etiquetas: dict[int, str] = field(default_factory=dict)
    #: Etiquetas visibles para selecciones de elementos que no son cartas
    #: físicas (por ejemplo, declarar qué habilidades simultáneas se usan).
    #: La mecánica acumulativa sigue siendo CARTAS, pero estos tokens no son
    #: UID de cartas.
    candidatos_etiquetas: dict[int, str] = field(default_factory=dict)
    #: Cuantas cartas hacen falta, y el rango si es "hasta".
    minimo: int = 1
    maximo: int = 1
    n: int = 1
    #: Clave que recibe la eleccion dentro de `params`, para que el paso
    #: reanudado la encuentre al continuar.
    parametro: str = "seleccion"
    programa_restante: list = field(default_factory=list)
    #: El paso que ORIGINO la eleccion, cuando hace falta re-ejecutarlo al
    #: resolver. Es el caso de "elige un efecto" y de "hasta N": son
    #: constructores, y su eleccion no es una lista de uids sino una opcion o
    #: una cantidad, asi que no hay nada que "quedarse guardado"; lo que hay que
    #: hacer es volver a correr el mismo paso con la eleccion ya metida.
    #:
    #: Se guarda aparte de `programa_restante` y NO se mezcla con el, porque el
    #: orden importa: al resolver se ejecuta ESTE paso y despues el resto. Si
    #: fuera una sola lista, el resto se encadenaria por delante y la eleccion se
    #: aplicaria al final, que es al reves de como esta escrita la carta.
    paso_pendiente: dict | None = None
    #: Contexto reservado del programa que originó un constructor pendiente.
    #: Se restaura al reejecutar `paso_pendiente`; no forma parte de los
    #: argumentos de los verbos ordinarios del programa.
    contexto_paso_pendiente: dict[str, Any] = field(
        default_factory=dict, repr=False,
    )
    #: Contexto inmutable de la resolución que abrió esta elección. Al
    #: confirmarla se restauran la identidad, el padre y la acción iniciadora;
    #: no se usa un identificador global mutable.
    contexto_resolucion_criterios: Any = field(default=None, repr=False)
    #: Capturas BR-11/Q2 del contenedor suspendido; despacho en programa_restante.
    contexto_mostrar_diferido: Any = field(default=None, repr=False)
    #: Texto de la carta, para el log y para la interfaz.
    texto_carta: str = ""
    #: De donde salio la eleccion, para poder TERMINAR el efecto. Son las
    #: listas de cartas concretas ("el Castillo", "el Cementerio"), por eso son
    #: referencias y no nombres: al reanudar hay que quitar la carta de la
    #: lista de la que vino, y el Castillo ya esta barajado en ese momento, con
    #: lo que buscar por nombre volveria a fallar.
    #:
    #: `repr=False` a proposito: el dataclass imprime sus campos en el log, y
    #: un Castillo con 43 cartas son 43 lineas de <CardInst ...> POR cada
    #: eleccion. En una partida larga eso son megabytes de log para volver a
    #: leer la misma informacion. Los uids de `candidatos` ya dicen lo que hace
    #: falta.
    origenes: list = field(default_factory=list, repr=False)
    destino: str = "mano"
    dueno_castillo: int = -1
    #: En una busqueda filtrada, revelar la elegida antes de moverla valida
    #: publicamente que cumple la condicion.
    revelar_busqueda_filtrada: bool = False
    #: Una carta elegida de mano con filtro se revela antes de barajarla.
    revelar_seleccion_filtrada: bool = False
    #: La eleccion de busqueda no termina hasta que se mueven las elegidas y se
    #: baraja el Castillo intervenido.
    barajar_castillo_despues: bool = False
    #: Uids que el jugador acaba de elegir. Se guarda en la eleccion (y no se
    #: pasa como parametro) porque `completar` la necesita y la reanudacion
    #: vuelve a ejecutar el verbo de busqueda.
    eleccion_uids: tuple[int, ...] = ()
    #: Las elecciones privadas de cartas no deben aparecer en el log publico.
    #: Se usa cuando se elige entre identidades que el propio efecto acaba de
    #: consultar en una zona privada.
    privada: bool = False
    #: Si el verbo necesita mas que "mover la carta" al resolver, pone aqui su
    #: propia funcion. Es el caso de `desterrar`, que ademas de mover tiene que
    #: respetar `Indesterrable`.
    #:
    #: Es la unica funcion que se guarda en la eleccion, y se decide a
    #: proposito: `programa_restante` es DATO, no codigo, porque el log y las
    #: comparaciones necesitan poder leer que va a pasar. Un closure ahi seria
    #: ilegible y no comparable. En cambio este hook no describe el efecto, solo
    #: termina la parte de "mover" que ya se decidio, y las REGLAS se quedan en
    #: su modulo. Si el motor necesitara serializar la eleccion, este campo es el
    #: primero que habria que rehacer.
    al_resolver: Any = None
    #: Validador de una selección acumulada. Buscar usa esto para comprobar
    #: relaciones entre las cartas elegidas (p. ej. nombres distintos) tanto
    #: al enumerar acciones como antes de registrar una acción. Se mantiene
    #: fuera del repr porque puede cerrar sobre el contexto de filtros.
    validador_eleccion: Any = field(default=None, repr=False)
    #: Validador del CIERRE de la ranura (REG-003): la selección que se
    #: confirma (o la que alcanza el máximo) ya no admite más cartas, así que
    #: el umbral del 0 % se evalúa sin el margen optimista de
    #: ``validador_eleccion``. Si es ``None`` se usa ``validador_eleccion``.
    validador_cierre: Any = field(default=None, repr=False)
    #: Controlador del efecto cuyo programa debe continuar. Puede diferir de
    #: `jugador`, que es quien decide esta elección (por ejemplo, cada jugador
    #: elige de su propia mano en un efecto de Lamec).
    jugador_programa: int | None = None
    #: Un efecto suspendido puede tener una continuación interna que debe
    #: terminar antes de añadir la continuación de los programas que lo
    #: contienen. `programa_restante` sigue siendo la única cadena; este
    #: marcador hace que los llamadores exteriores anexen sus pasos al final.
    continuar_despues_de_programa_restante: bool = False
    #: Solo ``TipoEleccion.RESPUESTA`` (Paso D). ``marco`` es el id del marco
    #: abierto al que se responde (el más interior); ``orden`` es el orden fijo
    #: de turnos ``(rival(controlador), controlador)`` y ``turno`` el índice del
    #: turno que esta elección representa (0 o 1). El dueño es ``orden[turno]``.
    marco: int | None = None
    orden: tuple[int, ...] = ()
    turno: int = 0

    #: F5 lote 134 (#1194 Bathory): la elección sirve para elegir cartas que el
    #: verbo va a AFECTAR (destruir/desterrar/barajar). Al resolverla, el motor
    #: emite el evento posterior ``afectado`` para las elegidas, con la
    #: instantánea de controladores tomada justo antes de moverlas. Las
    #: elecciones de búsqueda/mano no lo activan.
    afecta_cartas: bool = False
    #: Testigo host de ETB propio opcional: token, fuente, copia y regla.
    #: Nunca se publica ni decide juego; no forma parte de comparaciones.
    declaracion_etb_propio: tuple | None = field(default=None, repr=False, compare=False)
    #: Metadatos de destinos del reparto del Castillo ya validado. No cambia
    #: elecciones, orden, identidad, legalidad ni referencias históricas.
    reparto_castillo_lab: tuple | None = field(default=None, repr=False, compare=False)
    #: Marcador de una seleccion de cartas previamente mostradas. Solo LAB.
    mostradas_lab: str | None = field(default=None, repr=False, compare=False)
    #: Solo F06/Drácula: testigo público condicionado al retorno de Muma.
    regreso_muma_lab: dict = field(default_factory=dict, repr=False, compare=False)
    #: Testigo privado de cinco disparos LIB; no se serializa ni cambia reglas.
    disparos_lib_focal_lab: dict = field(default_factory=dict, repr=False, compare=False)
    #: Testigo de fuente publica Oruga en su declaracion/orden. Solo host.
    disparos_ony_oruga_lab: dict = field(default_factory=dict, repr=False, compare=False)
    #: Private capture witnesses of the three Libertadores self-shuffle tasks.
    barajadas_lib_exactas_lab: dict = field(default_factory=dict, repr=False, compare=False)
    #: Testigo separado para una declaración opcional al hacer daño de combate.
    declaracion_dano_propio: tuple | None = field(default=None, repr=False, compare=False)
    #: Testigo privado del host para ordinales posteriores de Harker.
    harker_nombrar_lab: tuple | None = field(default=None, repr=False, compare=False)

    def completar(self, game: Any) -> list[int]:
        """Ejecuta la eleccion: mueve las cartas elegidas y devuelve sus uids.

        Es el otro mitad de la busqueda. ``buscar_castillo`` deja la eleccion a
        medio hacer (candidatas capturadas, nada movido) y esto la termina.
        """
        from .cards import Zone

        st = game.state
        movidas: list[int] = []
        for uid in self.eleccion_uids:
            for coleccion in self.origenes:
                c = next((x for x in coleccion if x.uid == uid), None)
                if c is None:
                    continue
                if self.revelar_busqueda_filtrada:
                    st.revelar_publicamente(
                        c,
                        motivo="buscar_con_filtro",
                        jugador=self.jugador,
                    )
                elif self.revelar_seleccion_filtrada:
                    st.revelar_publicamente(
                        c,
                        motivo="demostrar_filtro_de_barajar",
                        jugador=self.jugador,
                    )
                # NO se quita de `coleccion` aqui: `mover` quita la carta de la
                # zona en la que esta de verdad. Quitarla antes la dejaba
                # declarando una zona en la que ya no estaba, y el movimiento la
                # rechazaba con ErrorDeInvariante.
                zona = {"mano": Zone.MANO, "cementerio": Zone.CEMENTERIO,
                        "destierro": Zone.DESTIERRO}[self.destino]
                st.mover(c, zona, razon="buscada")
                movidas.append(uid)
                break
        if self.barajar_castillo_despues:
            st.barajar_castillo(
                self.dueno_castillo, game.rng, razon="buscar"
            )
        return movidas

    def __str__(self) -> str:

        if self.tipo is TipoEleccion.RESPUESTA:
            return (f"[{self.clave}] {self.prompt} (turno {self.turno + 1} "
                    f"de {len(self.orden)})")
        if self.tipo is TipoEleccion.OPCION:
            return f"[{self.clave}] {self.prompt} (opciones: {', '.join(self.opciones)})"
        if self.tipo is TipoEleccion.ORDEN and self.orden_etiquetas:
            detalle = "; ".join(
                f"{uid}: {texto}"
                for uid, texto in self.orden_etiquetas.items()
            )
            return f"[{self.clave}] {self.prompt} ({detalle})"
        if self.candidatos_etiquetas:
            detalle = "; ".join(
                f"{uid}: {texto}"
                for uid, texto in self.candidatos_etiquetas.items()
            )
            return f"[{self.clave}] {self.prompt} ({detalle})"
        return (f"[{self.clave}] {self.prompt} "
                f"(elige {self.n} de {len(self.candidatos)}"
                + (f", de {self.minimo} a {self.maximo}" if self.maximo > 1 else "")
                + ")")
