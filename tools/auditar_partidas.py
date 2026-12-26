"""Auditoria semantica de partidas via el EventLog.

Los tests existentes cubren CRASHES y CONSERVACION de cartas. Esto cubre otra
categoria: **violaciones de regla que no rompen nada**. Un motor puede perder
una restriccion y seguir jugando partidas "normales": nadie se cae, las cartas
se conservan, y el juego esta mal.

La tecnica: correr muchas partidas y LEER el log en busca de secuencias
imposibles. Es la unica forma de encontrar bugs que no provienen de una excepcion
sino de una regla que el motor nunca dijo.

Cada regla cita el articulo del DAR que viola.
"""

from __future__ import annotations

import os
import random
import sys
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass, field

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from myl.bot import bot_aleatorio, bot_primera
from myl.bot.deckbuilder import (
    cartas_pendientes,
    construir_mazo,
)
from myl.engine import CardDb, CardType, Game, Zone
from myl.engine.log import Event

DB = CardDb.load()
#: Las cartas con "Reduce su coste" que la Fase 7a excluye del pool. El
#: auditor las vigila para que nadie las juegue con un sobrecoste.
#:
#: F4 D.DANO / D.COSTE: cuando una de esas cartas YA declara `coste_propio` (o
#: `modificadores_coste`), el motor calcula su coste y la carta deja de estar
#: «pendiente». Sigue fuera del pool del bot (la lista negra es del deckbuilder)
#: pero R19 ya no la denuncia por pagar su coste reducido. #033 Enoc es la
#: primera: «Si no controlas más de un Aliado, reduce su coste en un Oro».
def _coste_propio_implementado(db) -> frozenset[int]:
    from myl.engine.game import _cargar_programas

    programas = _cargar_programas(db)
    return frozenset(
        i for i, entrada in programas.items()
        if (entrada or {}).get("coste_propio")
        or (entrada or {}).get("modificadores_coste")
        or (entrada or {}).get("reduccion_por_descarte")
        or (entrada or {}).get("reduccion_por_botar")
        or (entrada or {}).get("reduccion_por_mostrar")
    )


def _con_entrada(db) -> frozenset[int]:
    """Definiciones que el catalogo CONECTA (tienen programa declarado).

    R19 solo debe exigir el texto impreso a cartas que el motor juega con su
    propia caja de texto: una carta sin entrada solo aparece en fixtures, que
    sustituyen sus habilidades y no pagan su coste real.
    """
    from myl.engine.game import _cargar_programas

    return frozenset(_cargar_programas(db))


COSTE_PROPIO_IDS = _coste_propio_implementado(DB)
PENDIENTES_COSTE: frozenset[int] = (
    frozenset(cartas_pendientes(DB)) & _con_entrada(DB) - COSTE_PROPIO_IDS)
RAZAS = [None, "caballero", "sombra", "heroe", "guerrero", "sacerdote", "eterno", "bestia", "dragon", "faerie"]


#: Motivos de derrota que el motor puede registrar (state.registrar_perdida,
#: costes.py y game.py). Todos son Castillo vacio, con el matiz de la via.
MOTIVOS_FIN: frozenset[str] = frozenset({
    "castillo_vacio",
    "castillo_vacio_al_robar",
    "castillo_vacio_al_botar",
    "castillo_vacio_al_mirar",
    "castillo_vacio_por_botar_como_coste",
    "castillo_vacio_por_desterrar",
})


#: F3 etapa 9 (R23): eventos del log que cierran la resolucion de un marco
#: (Talisman, habilidad) en la que una prevencion actuo. Pasado el cierre, la
#: carta prevenida puede ser afectada por OTRO efecto legitimamente.
CIERRES_DE_RESOLUCION: frozenset[str] = frozenset({
    "accion", "talisman_resolucion_finalizada", "fin_turno",
    "jugada_declarada", "habilidad_activada",
})
#: Razones de `mover` que son la AFECTACION de una carta por un efecto
#: (destruir, desterrar, barajar, subir, convertir). Los costes (`coste_*`)
#: no son prevenibles (ECL-009 D8.5) y quedan fuera.
RAZONES_DE_AFECTACION: frozenset[str] = frozenset({
    "destruida", "destruida_en_masa", "desterrada", "barajada",
    "subida_a_mano", "convertir",
})
#: Eventos de prevencion cuyo objeto es una carta en juego (CP-078/CP-079).
EVENTOS_PREVENCION_CARTA: frozenset[str] = frozenset({
    "afectar_carta", "salir_del_juego",
})


#: Eventos de F3 que el resumen de cobertura informa (solo informativo: con
#: mazos aleatorios muchos no ocurren; `tests/test_f3_cierre.py` los fuerza).
EVENTOS_F3: tuple[str, ...] = (
    "accion_prevenida", "prevencion_sin_efecto", "talisman_modo_elegido",
    "parte_ligada_omitida", "escudo_dano_creado", "convertir",
    "conversion_expira", "perder_habilidad", "objetivo_no_vigente",
    "jugada_anulada", "jugada_sin_coste",
)


def _norm_tipo(valor) -> str:
    """Normaliza `tipo_carta` del log (``"Talismán"``, ``"Tótem"``) a minúsculas
    sin acentos, de modo que R19/R20/R21 comparen igual con logs reales y con
    los fixtures sintéticos históricos (``"talisman"``, ``"totem"``)."""
    if not isinstance(valor, str):
        return ""
    sin_acentos = unicodedata.normalize("NFKD", valor)
    sin_acentos = "".join(c for c in sin_acentos if not unicodedata.combining(c))
    return sin_acentos.strip().lower()


@dataclass
class Hallazgo:
    regla: str
    articulo: str
    detalle: str
    turno: int = 0
    tick: int = 0

    def __str__(self) -> str:
        return f"[{self.regla}] {self.articulo} | turno {self.turno} tick {self.tick} | {self.detalle}"


def _b2_declarado(datos) -> int:
    """Recargo B2 que la propia jugada declara.

    Las jugadas actuales registran el total (`coste_adicional_total`, con los
    objetivos del pago); los fixtures historicos solo traen el recargo por
    nombre (`coste_adicional_nombre`, D.NOMBRAR N3).
    """
    total = datos.get("coste_adicional_total")
    if total is not None:
        return int(total)
    return int(datos.get("coste_adicional_nombre") or 0)


def _coste_explicado(coste, esperado, recargos, turno, jugador) -> bool:
    """?El coste pagado se explica por el impreso + B2 + recargos?

    El recargo "afectar a tus Aliados" (#037) se cobra solo cuando la jugada
    declara objetivos que alcanzan a un Aliado del rival, asi que se admite
    tanto sin el como con el (nunca por encima).
    """
    extra = 0
    for (hasta, beneficiado), n in recargos.items():
        if beneficiado == 1 - jugador and turno < hasta:
            extra += int(n)
    return esperado <= coste <= esperado + extra


@dataclass
class Auditor:
    """Reglas semanticas que se pueden verificar leyendo el log."""

    hallazgos: list[Hallazgo] = field(default_factory=list)
    # Sin una base explícita se conserva la compatibilidad con el auditor
    # histórico de Vigilantes. Las partidas mixtas pasan su CardDb real.
    db: CardDb | None = field(default=None, kw_only=True)
    costes_no_verificados: list[Hallazgo] = field(default_factory=list, init=False)

    def __post_init__(self) -> None:
        if self.db is None:
            self._db_auditoria = DB
            self._costes_propios = COSTE_PROPIO_IDS
            self._pendientes_coste = PENDIENTES_COSTE
        else:
            self._db_auditoria = self.db
            self._costes_propios = _coste_propio_implementado(self.db)
            self._pendientes_coste = (
                frozenset(cartas_pendientes(self.db)) & _con_entrada(self.db)
                - self._costes_propios
            )

    def _add(self, regla: str, articulo: str, e: Event, detalle: str) -> None:
        self.hallazgos.append(
            Hallazgo(regla, articulo, detalle, e.datos.get("turno", 0), e.tick)
        )

    def revisar(
        self, eventos: list[Event], n_cartas: dict[int, int] = 0, *,
        oro_esperado_por_tick: dict[int, int] | None = None,
    ) -> None:
        """Audita un log, con oráculo externo opcional de pago total (B1+B2).

        El oráculo se indexa por tick de carta_jugada. Ante una reducción
        propia posible y sin oráculo no se puede certificar B1 desde el log;
        ese caso se guarda aparte de las infracciones verificables.
        """
        oro_esperado_por_tick = oro_esperado_por_tick or {}
        self.costes_no_verificados.clear()
        # --- estado derivado del log ---
        mano: dict[int, int] = defaultdict(int)  # jugador -> cartas en mano
        oro_turno: dict[tuple[int, int], int] = defaultdict(int)  # (turno, jugador)
        oro_inicial: Counter = Counter()
        ultimo_fin_turno = 0
        indestructibles_vivos: set[int] = set()
        fin = False
        fin_en: tuple = (0, "")
        turno_para_retroceso: int | None = None
        # --- estado derivado SOLO del log (Fase 7a) ---
        #: (turno, jugador) -> True si ya hubo una jugada de carta. Es lo que
        #: permite verificar la regla de ORDEN del Oro de turno (DAR 5.B) sin
        #: tocar el estado de la partida: si ya hubo una jugada, poner el Oro
        #: despues es ilegal por definicion.
        jugada_en_turno: set[tuple[int, int]] = set()
        reduccion_efecto_pendiente = False
        #: uid -> zona, siguiendo los eventos 'mover'.
        zona_de: dict[int, str] = {}
        #: uids de Talismanes convertidos al resolverse (F3 etapa 7C, CP-077):
        #: quedan legitimamente en la zona de su nuevo tipo.
        convertidos_al_resolver: set[int] = set()
        #: F3 etapa 9: uids prevenidos en la resolucion en curso (R23) y
        #: Talismanes jugados por Exhumar (R24).
        prevenidos: set[int] = set()
        exhumados: set[int] = set()
        #: F4 D.COSTE: recargos "afectar a tus Aliados" (#037) vigentes:
        #: {(hasta_turno, jugador_beneficiado): n}. El pagador es su rival.
        recargos_afectar: dict = {}
        #: F4: (turno, jugador) con `debe_descartar` en su punto de control.
        descartes_avisados: set = set()
        #: uids de cartas jugadas, para detectar dobles jugadas.
        cartas_jugadas: Counter = Counter()
        #: uid -> def_id, para poder contrastar el coste pagado con el impreso.
        def_id_de: dict[int, int] = {}
        # Declaración -> pago ordinario. Distingue el cobro de una jugada
        # del de habilidades con la misma carta (ETB o su respuesta).
        pagos_de_jugada: dict[tuple[int, int], list[int]] = {}

        for e in eventos:
            t = e.tipo
            turno = e.datos.get("turno", 0)
            tp = e.datos.get("tp", "")
            j = e.jugador
            if t == "mover" and e.datos.get("def_id") is not None:
                def_id_de[e.datos.get("carta", -1)] = e.datos["def_id"]
            if t == "mover" and e.datos.get("a") in (
                    Zone.MANO.value, Zone.CASTILLO.value):
                # Volver a la Mano o al Castillo (Baraja, Subir...) la hace
                # otra copia que puede jugarse de nuevo (DAR 8.101-102).
                cartas_jugadas.pop(e.datos.get("carta", -1), None)
            if t == "carta_jugada_declarada" and e.datos.get("origen") in (
                    Zone.CEMENTERIO.value, Zone.DESTIERRO.value):
                # F3 etapa 5: jugar desde el Cementerio o el Destierro por la
                # instruccion de un efecto (verbo `jugar`, Buscar y jugar)
                # tambien juega una copia nueva de la carta.
                cartas_jugadas.pop(e.datos.get("carta", -1), None)
            if t == "jugada_declarada" and e.datos.get("desde_destierro") is True:
                # ECL-029 P1: Uriel se juega de su Destierro por un permiso
                # (no es una activada ni un efecto): copia nueva, como Exhumar.
                cartas_jugadas.pop(e.datos.get("carta", -1), None)
            if t == "jugada_declarada" and e.datos.get("exhumada") is True:
                # F3 etapa 4: Exhumar juega la carta desde el Cementerio (DAR
                # glosario «Exhumar»): es una copia nueva que puede jugarse de
                # nuevo, igual que al volver a la Mano.
                cartas_jugadas.pop(e.datos.get("carta", -1), None)

            # R01 -- la partida no continua tras `fin`.
            # La derrota se fija en mitad de una resolucion y el motor termina
            # de ESCRIBIR esa misma resolucion (programa_interrumpido,
            # mostrar_resuelto, etb_efecto, carta_jugada, oro_turno_puesto...):
            # son registros de cierre del mismo punto de control, no jugadas.
            # Lo que viola la regla es que la partida SIGA: una accion nueva
            # de un jugador, un inicio/fin de turno o un cambio de paso de
            # turno despues de `fin`.
            if fin:
                continua = (
                    t in ("accion", "inicio_turno", "fin_turno", "inicio_vigilia",
                          "declarar_ataque", "declarar_bloqueo", "agrupar")
                    or (turno, tp) != fin_en
                )
                if continua and t not in ("robar",):
                    self._add("R01", "la partida ya termino", e, f"evento '{t}' tras el fin")
                    fin = False  # reporta una sola vez
            if t == "fin":
                fin = True
                fin_en = (turno, tp)

            # R02 -- primer turno sin robo (DAR 4.3 / 5.D.d)
            # OJO: el setup (turno 0) roba 8 por DAR 4.2, eso es correcto. La
            # regla solo aplica al TURNO 1 en adelante.
            # Solo el robo NATURAL (Fase Final, ROBAR_Y_LIMITE) está prohibido en
            # el turno 1; un robo causado por un efecto en otro punto es legal.
            if (
                t == "robar"
                and e.datos.get("n", 0) > 0
                and 1 <= turno <= 1
                and tp == "ROBAR_Y_LIMITE"
            ):
                self._add("R02", "DAR 4.3: el primer turno no roba", e,
                          f"robo {e.datos['n']} en turno {turno}")

            # R03 -- un solo Oro de la mano por turno (DAR 5.B.3)
            if t == "mover" and e.datos.get("razon") == "oro_turno":
                oro_turno[(turno, j)] += 1
                if oro_turno[(turno, j)] > 1:
                    self._add("R03", "DAR 5.B.3: 1 Oro por turno", e,
                              f"{oro_turno[(turno, j)]} Oros en turno {turno}")

            # R04 -- un solo Oro Inicial por jugador (DAR 4.2)
            if t == "mover" and e.datos.get("razon") == "oro_inicial":
                oro_inicial[j] += 1

            # Rastreo de zonas para las reglas de la Fase 7a. 'mover' es la
            # unica fuente de verdad de donde esta cada carta, y como el
            # auditor NO debe tocar el estado de la partida (si no, dejaria de
            # ser un auditor y seria un segundo motor), lo reconstruimos aqui.
            if t == "mover":
                uid_m = e.datos.get("carta", e.datos.get("uid"))
                dest = e.datos.get("a") or e.datos.get("destino") or e.datos.get("zona")
                if uid_m is not None and dest is not None:
                    zona_de[uid_m] = str(dest)
                if (uid_m is not None
                        and e.datos.get("razon") == "talisman_resuelto_convertido"):
                    convertidos_al_resolver.add(uid_m)
                if oro_inicial[j] > 1:
                    self._add("R04", "DAR 4.2: 1 Oro Inicial", e,
                              f"{oro_inicial[j]} Oros iniciales para P{j}")

            # R23 -- lo prevenido no se afecta (F3 etapa 8, CP-078/CP-079):
            # tras `accion_prevenida`, y hasta que cierre la resolucion, la
            # carta protegida no abandona el juego ni cambia por el efecto
            # prevenido; y solo se previene una carta que sigue en juego.
            if t in CIERRES_DE_RESOLUCION:
                prevenidos.clear()
            if (t == "accion_prevenida"
                    and e.datos.get("evento") in EVENTOS_PREVENCION_CARTA):
                uid_p = e.datos.get("objeto")
                zona_p = zona_de.get(uid_p)
                if zona_p is not None and zona_p not in {
                        z.value for z in Zone if z.en_juego}:
                    self._add("R23", "CP-078: solo se previene una carta en juego", e,
                              f"uid {uid_p} prevenido estando en {zona_p}")
                if uid_p is not None:
                    prevenidos.add(uid_p)
            elif (t == "mover" and e.datos.get("carta") in prevenidos
                    and e.datos.get("razon") in RAZONES_DE_AFECTACION):
                self._add("R23", "CP-078: lo prevenido no se afecta", e,
                          f"uid {e.datos.get('carta')} prevenido y afectado "
                          f"({e.datos.get('razon')})")

            # R24 -- un Talisman jugado por Exhumar va al Destierro, incluso
            # si es Anulado (DAR glosario 08:241-248; F3 etapa 4).
            if (t == "jugada_declarada"
                    and _norm_tipo(e.datos.get("tipo_carta")) == "talisman"):
                # La misma copia puede volver a jugarse despues (nueva jugada
                # desde la Mano): solo la declaracion EXHUMADA exige Destierro.
                if e.datos.get("exhumada") is True:
                    exhumados.add(e.datos.get("carta", -1))
                else:
                    exhumados.discard(e.datos.get("carta", -1))

            # R05 -- la mano NO debe superar 8 al cerrar el turno (DAR 2.9)
            #
            # OJO: la primera version de esta regla decia "la mano nunca puede
            # superar 8" y disparo 22.141 veces en 3.000 partidas. Eso es
            # INCORRECTO: el DAR 5.D dice que se Roba y LUEGO se descarta
            # ("si excede el limite, ese jugador descarta"). O sea que la mano
            # pasa por 9 a proposito durante un instante. La regla correcta
            # verifica el limite en el PUNTO DE CONTROL (fin de turno), no en
            # cada movimiento.
            if t in ("mover", "robar"):
                if t == "mover":
                    destino = e.datos.get("a")
                    origen = e.datos.get("de")
                    # La Mano es de su DUENO, no de quien mueve: un efecto
                    # puede devolver una carta a la Mano del rival.
                    dueno_mov = e.datos.get("dueno", j)
                    if destino == Zone.MANO.value:
                        mano[dueno_mov] += 1
                    elif origen == Zone.MANO.value:
                        mano[dueno_mov] -= 1
                else:
                    mano[j] += e.datos.get("n", 0) or 0
            if t == "debe_descartar":
                descartes_avisados.add((turno, j))
            # punto de control: cuando el turno se cierra
            if (t == "fin_turno" and mano[j] > 8
                    and (turno, j) not in descartes_avisados):
                self._add("R05", "DAR 2.9: mano <= 8 al cerrar el turno", e,
                          f"P{j} cerro el turno con {mano[j]} cartas en mano")

            # R06 -- los turnos de fin deben ser consecutivos (+1)
            # OJO: la primera version de esta regla decia "turno != ultimo" y
            # marcaba los 11.091 incrementos NORMALES como violaciones.
            #
            # OJO 2: R07 se evaluaba DESPUES de que R06 actualizara
            # ``ultimo_tp``, asi que nunca podia disparar (comparaba el turno
            # contra si mismo). Por eso R07 lee una variable propia.
            if t == "fin_turno":
                if ultimo_fin_turno and turno != ultimo_fin_turno + 1:
                    self._add("R06", "los turnos avanzan de a uno", e,
                              f"fin_turno {ultimo_fin_turno} -> {turno}")
                if turno_para_retroceso is not None and turno < turno_para_retroceso:
                    self._add("R07", "turnos no retroceden", e,
                              f"{turno_para_retroceso} -> {turno}")
                ultimo_fin_turno = turno
                turno_para_retroceso = turno


            # R08 -- no se descarta fuera del descarte por limite de mano
            if t == "mover" and e.datos.get("razon") == "descarte":
                if tp != "DESCARTE_POR_LIMITE":
                    self._add("R08", "descarte solo por limite de mano", e, f"tp={tp}")

            # R09 -- no se Agrupa dos veces en el mismo turno
            if t == "agrupar":
                key = (turno, j)
                oro_turno[("agrupar", key)] = oro_turno.get(("agrupar", key), 0) + 1
                if oro_turno[("agrupar", key)] > 1:
                    self._add("R09", "DAR 5.A: una Agrupacion por turno", e, f"turno {turno}")

            # R10 -- el dano del plan coincide con el detalle (C4.1)
            if t == "plan_dano":
                total = e.datos.get("dano_total", 0)
                detalle = e.datos.get("detalle", []) or []
                suma = sum(d.get("dano", 0) for d in detalle)
                if total != suma:
                    self._add("R10", "DAR C4.1: dano = suma de diferencias", e,
                              f"plan dice {total}, detalle suma {suma}")

            # R11 -- un Indestructible nunca es Destruido
            # Indestructible puede ser una proteccion TEMPORAL: la otorgan
            # auras (p. ej. Libro de Enoc mientras esta en Oro Pagado, que
            # vuelve a Reserva en la Agrupacion). Por eso la marca solo vale
            # dentro del turno en que se vio la prevencion y se limpia si sale
            # una carta de una zona de la que pueden venir auras.
            if t == "inicio_turno":
                indestructibles_vivos.clear()
            if (t == "mover" and e.datos.get("de") in
                    (Zone.ORO_PAGADO.value, Zone.LINEA_APOYO.value)):
                indestructibles_vivos.clear()
            # F3: perder la habilidad (efecto, «entra sin habilidad» o una
            # continua que silencia al entrar su fuente) tambien quita
            # Indestructible: DAR 7.1 / D13.3.
            if t in ("perder_habilidad", "entra_sin_habilidad", "nombrar"):
                indestructibles_vivos.clear()
            if (t == "mover" and e.datos.get("a") in
                    (Zone.LINEA_APOYO.value, Zone.RESERVA_ORO.value)):
                indestructibles_vivos.clear()
            if t == "indestructible":
                indestructibles_vivos.add(e.datos.get("carta", -1))
            if t == "mover" and e.datos.get("razon") == "destruido_combate":
                uid = e.datos.get("carta", -1)
                if uid in indestructibles_vivos:
                    self._add("R11", "Indestructible no se Destruye en combate", e,
                              f"uid {uid} fue destruido pese a ser Indestructible")

            # R12 -- cada bloqueador bloquea a un solo atacante (DAR C2)
            # OJO: el campo "bloqueos" del log es un dict, y las claves
            # duplicadas se colapsan, asi que desde ahi es IMPOSIBLE detectar
            # un bloqueador repetido. Por eso el motor deberia loguear tambien
            # "bloqueos_lista" como lista de pares, que si lo preserva.
            if t == "declarar_bloqueo":
                pares = e.datos.get("bloqueos_lista")
                if pares is None:
                    bl = e.datos.get("bloqueos") or {}
                    pares = list(bl.items())
                atqs = [a for _, a in pares]
                bloq_ids = [b for b, _ in pares]
                if len(set(atqs)) != len(atqs):
                    self._add("R12", "DAR C2: un atacante no se bloquea dos veces", e,
                              f"atacantes repetidos: {atqs}")
                # F4 D.COMBATE (#086 Elias): la regla general es un atacante por
                # bloqueador, pero una carta puede elevar el tope («puede
                # bloquear hasta dos Aliados»). El motor anota los topes
                # ampliados en `bloqueos_tope`; sin esa clave el tope es uno.
                topes = e.datos.get("bloqueos_tope") or {}
                excesos = [b for b in set(bloq_ids)
                           if bloq_ids.count(b) > int(topes.get(b, 1))]
                if excesos:
                    self._add("R12b", "DAR C2: un bloqueador bloquea a uno solo", e,
                              f"bloqueadores repetidos por encima de su tope: {excesos}")

            # R13 -- el Castillo debe poder pagar todo el dano pedido
            # OJO: la primera version reportaba SIEMPRE. Ahora solo cuando hay
            # diferencia, que es cuando el Castillo se quedo sin cartas.
            if t == "danar_castillo":
                pedido = e.datos.get("pedido", 0) or 0
                aplicado = e.datos.get("aplicado", 0) or 0
                restante = e.datos.get("castillo_restante", 0)
                if (aplicado < pedido and restante > 0
                        and not e.datos.get("corte_escudo")):
                    self._add("R13", "el Castillo debe poder pagar el dano", e,
                              f"pedido {pedido} aplicado {aplicado} pero quedaban {restante}")

            # R14 -- la Guerra de Talismanes no continua tras cerrarse
            if t == "pasar_prioridad" and e.datos.get("pases", 0) > 2:
                self._add("R14", "DAR C3: 2 cesiones cierran la guerra", e,
                          f"{e.datos['pases']} cesiones")

            # R15 -- ninguna carta se roba dos veces en el mismo turno
            if t in ("robar", "danar_castillo"):
                vistos = set()
                for uid in e.datos.get("cartas", []) or []:
                    if uid in vistos:
                        self._add("R15", "una carta no se paga dos veces", e, f"uid {uid} repetido")
                    vistos.add(uid)

            # R16 -- la partida siempre termina con un ganador
            if t == "fin":
                if e.datos.get("motivo") not in MOTIVOS_FIN:
                    self._add("R16", "motivo de fin desconocido", e, str(e.datos.get("motivo")))

            # ---- Fase 7a: sistema de Oro y jugada de Permanentes ----
            # R17 -- al pagar un coste, cada Oro se mueve UNA vez y el numero
            # de Oros movidos iguala el coste. Un uid repetido seria pagar dos
            # veces con la misma carta: un robo de recursos silencioso.
            if t in ("jugada_declarada", "carta_jugada_declarada"):
                uid_declarado = e.datos.get("carta")
                if type(uid_declarado) is int:
                    pagos_de_jugada[(j, uid_declarado)] = []
            if t == "coste_pagado":
                k_pago = (j, e.datos.get("carta"))
                if (k_pago in pagos_de_jugada
                        and str(e.datos.get("motivo", "")).startswith("jugar ")
                        and type(e.datos.get("coste")) is int):
                    pagos_de_jugada[k_pago].append(e.datos["coste"])
                oros = e.datos.get("oros", []) or []
                coste = e.datos.get("coste", 0) or 0
                if len(oros) != len(set(oros)):
                    self._add("R17", "un Oro no se paga dos veces en el mismo coste", e,
                              f"uid repetido en {oros}")
                # El Oro virtual (creditos de `generar_oro`) paga sin mover
                # ninguna carta: el evento lo informa en `virtual`. Y un Oro
                # fisico puede aportar MAS de una unidad (#025/#065 Trono del
                # Cielo): `unidades` solo aparece cuando se desvia del conteo
                # de cartas, para conservar las huellas de los pagos normales.
                virtual = e.datos.get("virtual", 0) or 0
                unidades = e.datos.get("unidades", len(oros)) or 0
                # Un Oro de dos unidades puede SOBRECUBRIR un coste de 1 si
                # es el unico recurso: lo que no puede es quedarse corto.
                if unidades + virtual < coste:
                    self._add("R17", "las unidades de Oro deben cubrir el coste", e,
                              f"coste={coste} unidades={unidades} "
                              f"movidos={len(oros)} virtual={virtual}")
                for uid in oros:
                    if zona_de.get(uid) != Zone.ORO_PAGADO.value:
                        self._add("R18", "un Oro pagado debe quedar en la Zona de Oro Pagado", e,
                                  f"uid {uid} en {zona_de.get(uid)}")

            # R19 -- el coste impreso no es B1 cuando hay modificadores.
            # Contrastamos evidencia de cobro y oráculo total si existen.
            if t == "recargo_afectar":
                recargos_afectar[
                    (int(e.datos.get("hasta_turno", 0)),
                     e.datos.get("jugador", j))
                ] = int(e.datos.get("n", 1))
            if (t == "criterio_provisional_aplicado"
                    and e.datos.get("criterio") == "CP-088"):
                # ECL-026 P3: la proxima carta jugada paga un coste reducido
                # por un efecto (Miguel): B1 menor que el impreso.
                reduccion_efecto_pendiente = True
            if t == "carta_jugada":
                cartas_jugadas[e.datos.get("carta", -1)] += 1
                if cartas_jugadas[e.datos.get("carta", -1)] > 1:
                    self._add("R19", "una carta no se juega dos veces", e,
                              f"uid {e.datos.get('carta')} repetido")
                if e.datos.get("destino_final") in (
                        Zone.MANO.value, Zone.CASTILLO.value):
                    # F3 etapa 8C-1 (#041): «Cuando se resuelva, Barájalo en tu
                    # Castillo». El movimiento Mano->Castillo es entre zonas
                    # privadas y no lleva uid en el log; la carta jugada
                    # declara su zona final y vuelve como otra copia.
                    cartas_jugadas.pop(e.datos.get("carta", -1), None)
                tipo = _norm_tipo(e.datos.get("tipo_carta"))
                if (tipo == "talisman" and e.datos.get("carta", -1) in exhumados
                        and e.datos.get("destino_final") not in (
                            None, Zone.DESTIERRO.value)):
                    self._add("R24", "ECL-009: un Talisman exhumado va al Destierro", e,
                              f"quedo en {e.datos.get('destino_final')}")
                if tipo == "oro":
                    self._add("R20", "las cartas de Oro no se juegan, se ponen en juego", e,
                              "un Oro aparece como carta jugada")
                uid = e.datos.get("carta", -1)
                if tipo == "talisman":
                    # F1 etapa 1: un Talisman SI puede ser carta jugada, pero
                    # no es un Permanente: nunca debe quedar en una zona de
                    # juego (resuelve y va al Cementerio/Destierro).
                    zona_final = zona_de.get(uid)
                    if (zona_final in {z.value for z in Zone if z.en_juego}
                            and uid not in convertidos_al_resolver):
                        self._add("R20", "un Talisman no es un Permanente: resuelve y va al Cementerio", e,
                                  f"un Talisman quedo en {zona_final}")
                esperado = None
                if tipo == "aliado":
                    esperado = Zone.LINEA_DEFENSA.value
                elif tipo == "totem" or tipo == "arma":
                    esperado = Zone.LINEA_APOYO.value
                # Una jugada ANULADA (F1 etapa 5) no entra en juego: va al
                # Cementerio/Destierro, y `carta_jugada` lo marca con `anulada`.
                movida_efecto = any(
                    m.tipo == "mover" and m.datos.get("carta") == uid
                    and m.tick < e.tick
                    and m.datos.get("razon") not in
                    ("aliado_jugado", "jugada", "talisman_resuelto")
                    for m in eventos
                )
                if (esperado is not None and not e.datos.get("anulada")
                        and not e.datos.get("movida_por_efecto")
                        and not movida_efecto
                        and zona_de.get(uid) not in (None, esperado)):
                    self._add("R21", "una carta jugada debe quedar en su zona de Permanente", e,
                              f"tipo={tipo} quedo en {zona_de.get(uid)}, esperaba {esperado}")
                pagado = e.datos.get("coste", -1)
                pagos = pagos_de_jugada.pop((j, uid), ())
                if len(pagos) == 1 and pagos[0] != pagado:
                    self._add("R19", "el cobro ordinario debe coincidir con la jugada", e,
                              f"debito={pagos[0]} carta_jugada={pagado}")
                if e.tick in oro_esperado_por_tick:
                    esperado_oro = oro_esperado_por_tick[e.tick]
                    if pagado != esperado_oro:
                        self._add("R19", "el coste pagado debe respetar DAR 6.B1 y B2", e,
                                  f"pagado={pagado} esperado={esperado_oro}")
                if tipo in ("aliado", "totem", "arma"):
                    def_id = def_id_de.get(uid)
                    if def_id is not None:
                        d = self._db_auditoria.get(def_id)
                        impreso = d.coste_oro or 0
                        if e.tick not in oro_esperado_por_tick:
                            esperado_sin_b1 = (
                                impreso + _b2_declarado(e.datos)
                                - (e.datos.get("descuento_por_descarte") or 0)
                            )
                            reduccion_por_efecto = (
                                e.datos.get("reduccion_efecto")
                                or (reduccion_efecto_pendiente and pagado < impreso)
                            )
                            # Una reducción propia conocida explica que el
                            # impreso no sea el oráculo, no certifica el valor.
                            if (type(pagado) is int and pagado >= 0
                                    and (e.datos.get("sin_pagar_coste")
                                         or reduccion_por_efecto
                                         or (def_id in self._costes_propios
                                             and pagado < esperado_sin_b1))):
                                self.costes_no_verificados.append(Hallazgo(
                                    "R19", "B1/B2 sin oráculo independiente",
                                    f"{d.nombre}: pagado={pagado} impreso={impreso}",
                                    turno, e.tick,
                                ))
                            elif (type(pagado) is not int or pagado < 0 or
                                  not _coste_explicado(pagado, esperado_sin_b1,
                                                       recargos_afectar, turno, j)):
                                self._add("R19", "el coste pagado no se explica con el impreso y B2", e,
                                          f"pagado={pagado} impreso={d.coste_oro}")
                        if def_id in self._pendientes_coste:
                            self._add("R19", "reducción impresa sin implementación en el catálogo", e,
                                      f"{d.nombre} se pagaría de más")
                # DAR 5.B habla de la primera accion de juego de la VIGILIA: una
                # respuesta jugada antes (p. ej. en el Paso D de una disparada
                # «Al comienzo del turno», F4 D.FASE) no cierra la ventana.
                if e.datos.get("tp") not in (
                        "INICIO_DE_TURNO", "AGRUPACION", "INICIO_DE_VIGILIA",
                        # D.MOMENTOS M2: la ventana `vigilia_inicio` deja jugar
                        # cartas cuyo texto lo autoriza («al comienzo de la
                        # Vigilia» / «cualquier Fase») con el turno aun en
                        # PONER_ORO; no cierran la puesta de Oro (AMB-028), asi
                        # que no pueden disparar R22.
                        "PONER_ORO"):
                    jugada_en_turno.add((turno, j))
                reduccion_efecto_pendiente = False

            # R22 -- el Oro de turno es la PRIMERA accion de juego del turno
            # (DAR 5.B): si ya hubo una jugada de carta para ese jugador en ese
            # turno, poner el Oro despues viola la regla por orden.
            if t == "mover" and e.datos.get("razon") == "oro_turno" and (turno, j) in jugada_en_turno:
                self._add("R22", "DAR 5.B: el Oro de turno debe ser la primera accion de juego", e,
                          f"P{j} ya habia jugado una carta en el turno {turno}")



def sembrar_aliados(g: Game, jugador: int, n: int = 2) -> None:
    """Mete Aliados en la Linea de Defensa para forzar combate."""
    st = g.st
    p = st.jugadores[jugador]
    puestos = 0
    for c in list(p.castillo):
        if puestos >= n:
            break
        if DB.get(c.def_id).tipo is CardType.ALIADO:
            p.castillo.remove(c)
            st.mover(c, Zone.LINEA_DEFENSA, razon="sembrar")
            c.turno_entrada_juego = st.turno - 1
            puestos += 1


def jugar_partida(s: int, sembrar: bool = False, reglas: Counter | None = None,
                  ejemplos: list | None = None) -> Game:
    """Juega la partida de indice `s` (reproducible) y devuelve el Game."""
    reglas = Counter() if reglas is None else reglas
    ejemplos = [] if ejemplos is None else ejemplos
    decks = []
    for i in range(2):
        r = RAZAS[(s + i) % len(RAZAS)]
        decks.append(construir_mazo(DB, seed=s * 31 + i, nombre=f"p{i}", raza=r, racial=r is not None))
    g = Game(decks, DB, seed=90_000 + s, nombres=("A", "B"))

    # setup con mulligan a veces
    while g.pendientes_mul:
        acc = g.acciones_legales()
        g.aplicar(acc[-1] if (s % 3 == 0 and len(acc) > 1) else acc[0])

    # Determinismo: `bot_aleatorio` usa el `random` GLOBAL sin semilla, lo
    # que hacia variar los conteos entre corridas. Cada partida lleva su
    # propio generador sembrado por el indice de partida.
    if s % 2:
        bot = bot_primera
    else:
        _rng_bot = random.Random(7_000_000 + s)

        def bot(_st, acciones, _rng=_rng_bot):
            return _rng.choice(acciones)
    pasos = 0
    # El bot `bot_primera` puede entrar en un ciclo legal de dos acciones (p.
    # ej. #199 sube del Cementerio y #152 vuelve a generar el Oro). Eso no es
    # un defecto del motor ni una partida sin fin: es el bot repitiendo la
    # misma accion. Se evita repetir la MISMA clave dos veces seguidas
    # eligiendo la primera accion distinta; las reglas semanticas se siguen
    # auditando igual.
    historial_claves: list[str] = []
    # F4 oleada 3: con las activadas nuevas el bot necesita mas acciones por
    # turno; 5 de 600 partidas (105, 125, 255, 535, 565) terminan de forma
    # natural entre 1500 y ~3000 acciones, sin bucles (comprobado con tope 8000).
    while not g.st.terminada and pasos < 4000:
        pasos += 1
        dueno = g.st.turno_de
        # Sembrar Aliados fue necesario cuando el motor NO podia jugar
        # cartas: sin Aliados reales no habia combate y la auditoria no
        # tocaba la mitad de las reglas. Ahora que _jugar_carta funciona,
        # sembrar ENMASCARA el comportamiento real del bot, asi que es
        # opcional y por defecto esta DESACTIVADO: si el bot no juega
        # cartas, queremos que la auditoria lo delate, no que lo tape.
        if sembrar and pasos % 3 == 1:
            for jug in (dueno, g.rival(dueno)):
                if len(g.st.jugadores[jug].linea_defensa) < 2:
                    sembrar_aliados(g, jug, 1)
        g.auto_avanzar()
        if g.st.terminada:
            break
        try:
            acc = g.acciones_legales(g.quien_decide())
        except Exception as e:  # noqa: BLE001
            reglas[f"EXCEPCION:{type(e).__name__}"] += 1
            if len(ejemplos) < 20:
                ejemplos.append(Hallazgo("EXC", "partida lanzo", str(e)[:120], g.st.turno, len(g.log)))
            break
        if not acc:
            reglas["EXCEPCION:sin acciones legales"] += 1
            break
        elegida = bot(g.st, acc)
        # Ciclo corto A-B-A-B: se elige una accion fuera del ciclo. No se
        # relajan reglas; solo se evita que el bot repita indefinidamente un
        # intercambio legal (p. ej. #199 y #152).
        recientes = historial_claves[-3:] + [elegida.key()]
        if len(recientes) >= 4 and len(set(recientes)) <= 2:
            excluidas = set(recientes)
            alternativas = [x for x in acc if x.key() not in excluidas]
            if alternativas:
                elegida = alternativas[0]
        historial_claves.append(elegida.key())
        g.aplicar(elegida)
    return g


def correr(
    n_partidas: int,
    verbose: bool = False,
    sembrar: bool = False,
) -> tuple[Counter, list[Hallazgo], list[int], Counter]:
    reglas: Counter = Counter()
    ejemplos: list[Hallazgo] = []
    turnos: list[int] = []
    #: Contadores de cobertura: que eventos se OCURRIERON y cuantas veces. Sin
    #: esto, "0 hallazgos" es ambiguo: puede ser que las reglas的新 no se
    #: ejercitaron, no que fueran correctas. Un auditor que no dice que probo
    #: no vale nada.
    cobertura: Counter = Counter()
    Aud = Auditor

    for s in range(n_partidas):
        g = jugar_partida(s, sembrar, reglas, ejemplos)

        if not g.st.terminada:
            reglas["EXCEPCION:no termino"] += 1
            continue
        turnos.append(g.st.turno)
        for _ev in g.log.events:
            cobertura[_ev.tipo] += 1
        aud = Aud()
        aud.revisar(g.log.events)
        for h in aud.hallazgos:
            reglas[h.regla] += 1
            if len(ejemplos) < 40 and not any(
                e.regla == h.regla and e.articulo == h.articulo for e in ejemplos
            ):
                ejemplos.append(h)

    return reglas, ejemplos, turnos, cobertura


def main() -> int:
    n = int(os.environ.get("AUDIT_N", "600"))
    sembrar = os.environ.get("AUDIT_SEMBRAR", "0") == "1"
    modo = "con Aliados SEMBRADOS (no exercise el bot real)" if sembrar else "sin sembrar (bot real)"
    print(f"Auditoria semantica: {n} partidas, {modo}\n")
    reglas, ejemplos, turnos, cobertura = correr(n, sembrar=sembrar)

    turnos.sort()
    if turnos:
        print(f"partidas terminadas: {len(turnos)}/{n}")
        print(f"turnos: min={turnos[0]} mediana={turnos[len(turnos)//2]} max={turnos[-1]}")
    print()
    print("COBERTURA (eventos que las reglas pudieron inspeccionar):")
    clave = ("carta_jugada", "coste_pagado", "oro_turno_puesto", "mover",
             "declarar_ataque", "declarar_bloqueo", "danar_castillo", "plan_dano")
    for k in clave:
        c = cobertura.get(k, 0)
        marca = "OK " if c else "NUNCA OCURRIO"
        print(f"  {marca:>14}  {k:<18} {c}")
    print()
    print("COBERTURA F3 (eventos de las mecanicas de F3 que las partidas ejercitaron):")
    for k in EVENTOS_F3:
        c = cobertura.get(k, 0)
        print(f"  {'OK ' if c else 'sin eventos':>14}  {k:<28} {c}")
    if not cobertura.get("carta_jugada"):
        print()
        print("  AVISO: 'carta_jugada' nunca ocurrio. Las reglas de la Fase 7a")
        print("  (R17-R22) NO fueron ejercitadas. Un 0 hallazgos aqui no")
        print("  significa que sean correctas: significa que no se probaron.")
    print()
    if not reglas:
        print("SIN HALLAZGOS: ninguna regla semantica fue violada")
        return 0
    print("HALLAZGOS (agrupados por regla):")
    for r, c in reglas.most_common():
        ej = next((e for e in ejemplos if e.regla == r), None)
        art = ej.articulo if ej else "?"
        print(f"  {c:6}  {r:<16} {art}")
        if ej:
            print(f"           ej: {ej}")
    print()
    print(f"total de hallazgos: {sum(reglas.values())} en {len(turnos)} partidas")
    return 1 if reglas else 0


if __name__ == "__main__":
    sys.exit(main())
