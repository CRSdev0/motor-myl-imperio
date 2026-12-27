"""Mesa rica y determinista para las correcciones del sondeo de ediciones.

Coloca la carta bajo prueba rodeada de cartas inertes de cada tipo y coste
en todas las zonas de ambos jugadores, y permite añadir respondedores
rivales. No es una suite: la usan ``test_sondeo_*.py``.
"""
from __future__ import annotations

from plantilla_nucleo import Action, CardType, Zone
from myl.engine import CardInst
from myl.engine.timing import TP
import plantilla_dracula as _dracula
import plantilla_libertadores as _libertadores
import plantilla_onyria as _onyria

P0, P1 = 0, 1
ALIADO, ARMA, TOTEM = CardType.ALIADO, CardType.ARMA, CardType.TOTEM
ORO, TALISMAN = CardType.ORO, CardType.TALISMAN
DEFENSA, APOYO, RESERVA = (
    Zone.LINEA_DEFENSA, Zone.LINEA_APOYO, Zone.RESERVA_ORO)
PAGADO, MANO, CEMENTERIO = Zone.ORO_PAGADO, Zone.MANO, Zone.CEMENTERIO
DESTIERRO, CASTILLO = Zone.DESTIERRO, Zone.CASTILLO

_EDICIONES = {
    "1": (_dracula, "dracula", _dracula.DB_DRACULA),
    "2": (_libertadores, "libertadores", _libertadores.DB_LIBERTADORES),
    "3": (_onyria, "onyria", _onyria.DB_ONYRIA),
}
_EN_MESA = (
    (DEFENSA, ALIADO, 1), (DEFENSA, ALIADO, 2), (DEFENSA, ALIADO, 3),
    (APOYO, TOTEM, 1), (APOYO, TOTEM, 2),
    (RESERVA, ORO, None), (RESERVA, ORO, None), (PAGADO, ORO, None),
)
_FUERA = (
    (MANO, ALIADO, 1), (MANO, ALIADO, 2), (MANO, TOTEM, 1), (MANO, ARMA, 1),
    (MANO, ORO, None), (MANO, TALISMAN, 1),
    (CEMENTERIO, ALIADO, 1), (CEMENTERIO, ALIADO, 3), (CEMENTERIO, TOTEM, 1),
    (CEMENTERIO, ARMA, 1), (CEMENTERIO, ORO, None),
    (CEMENTERIO, TALISMAN, 1),
)
_CASTILLO = (
    (ALIADO, 1), (ALIADO, 2), (ALIADO, 3), (TOTEM, 1), (ARMA, 1),
    (ORO, None), (TALISMAN, 1),
) * 2


class Mesa:
    def __init__(self, numero, zona, *, respondedores=(), propias=(), oro=6):
        numero = str(numero)
        self.modulo, self.sufijo, self.db = _EDICIONES[numero[0]]
        self.g = self._f("partida")(1)
        self.usadas: set[int] = set()
        self.carta = self.poner(P0, numero, zona)
        self.respondedores = [self.poner(P1, n, z) for n, z in respondedores]
        # Antes del relleno: este neutraliza las definiciones que usa.
        self.propias = [self.poner(P0, n, z) for n, z in propias]
        for j in (P0, P1):
            for z, tipo, coste in _EN_MESA + _FUERA:
                self.inerte(j, z, tipo, coste)
            for tipo, coste in _CASTILLO:
                self.inerte(j, CASTILLO, tipo, coste)
            for _ in range(oro):
                self.g.state.oro_de_prueba(j)
        self.g.modo_ventana_respuesta = "siempre"
        self.g.state.turno = 5
        for j in (P0, P1):
            for z in (DEFENSA, APOYO, RESERVA):
                for c in self.zona(j, z):
                    c.turno_entrada_juego = 1

    # ------------------------------------------------------------ montaje
    def _f(self, nombre):
        return getattr(self.modulo, f"{nombre}_{self.sufijo}")

    def zona(self, jugador, zona):
        return self.g.state.jugadores[jugador].zona(zona)

    def poner(self, jugador, numero, zona):
        c = self._f("colocar")(self.g, jugador, numero, zona)
        if zona.en_juego:
            self.g.registrar_habilidades_de(c)
            c.turno_entrada_juego = 1
        self.usadas.add(c.def_id)
        return c

    def inerte(self, jugador, zona, tipo, coste):
        cands = [d for d in self.db.by_type(tipo) if d.coste_oro == coste]
        libres = [d for d in cands if d.id not in self.usadas] or [
            d for d in cands if d.id != self.carta.def_id]
        d = min(libres, key=lambda d: (
            not self.modulo._entrada_vacia(d), d.numero))
        self.usadas.add(d.id)
        self._f("neutralizar")(self.g, d)
        c = CardInst(
            uid=self.g.state.nuevo_uid(), def_id=d.id, owner=jugador,
            controller=jugador if zona.en_juego else None, zona=zona,
            texto_flags=d.texto_flags)
        self.zona(jugador, zona).append(c)
        return c

    def tipo_coste(self, jugador, zona, tipo, coste=None):
        return [c for c in self.zona(jugador, zona)
                if c.def_id >= 0 and c is not self.carta
                and c not in self.respondedores and c not in self.propias
                and self.db.get(c.def_id).tipo is tipo
                and (coste is None or self.db.get(c.def_id).coste_oro == coste)]

    def portar(self, arma, aliado):
        aliado.armas.append(arma.uid)

    def turno(self, jugador, *, guerra=False):
        """Prioridad de P0 en el turno de ``jugador``."""
        st = self.g.state
        st.turno_de = st.activo = jugador
        st.inactivo = 1 - jugador
        if guerra:
            st.tp, st.prioridad = TP.GUERRA_TALISMANES, P0
            st.guerra_terminada = False
            st.pases_consecutivos = 0 if jugador == P1 else 1
            st.ventana_fase = st.ventana_fase_jugador = None
        else:
            st.tp = TP.VIGILIA_LIBRE

    def pasar_turno(self):
        """Cierra el turno: vencen sus efectos y empieza el siguiente."""
        self.g.state.expirar_efectos_fin_turno()
        self.g._avanzar_turno()

    # ------------------------------------------------------------- acciones
    def activas(self, carta=None):
        carta = carta or self.carta
        return [a for a in self.g.acciones_legales(P0)
                if a.tipo.name == "ACTIVAR_HABILIDAD" and a.uid == carta.uid]

    def activar(self, indice=0, *, carta=None, uids=None):
        self.g.aplicar(next(
            a for a in self.activas(carta)
            if (a.objetivo or 0) == indice
            and (uids is None or tuple(a.uids) == tuple(uids))))

    def jugar(self, portador=None):
        self._f("jugar")(self.g, self.carta, portador)

    def etb(self):
        self.g.disparar_evento_lote("etb", (self.carta,))

    def eventos(self, tipo):
        return [e for e in self.g.state.log.events if e.tipo == tipo]

    # ----------------------------------------------------------- respuestas
    def seguir(self, *, elegir=(), opcion=None, hasta=None, aceptar=True):
        """Resuelve las elecciones hasta que ``hasta(e)`` sea cierto.

        Devuelve la elección que cumplió ``hasta`` o None al terminar.
        """
        opciones = [opcion] if isinstance(opcion, str) else list(opcion or ())
        quiero = [getattr(c, "uid", c) for c in elegir]
        for _ in range(80):
            if not self.g.elecciones:
                return None
            e = self.g.elecciones[0]
            if hasta is not None and hasta(e):
                return e
            tipo = e.tipo.value
            if tipo == "respuesta":
                self.g.aplicar(Action.no_responder())
            elif tipo == "opcion":
                o = next((x for x in opciones if x in e.opciones),
                         e.opciones[0])
                self.g.aplicar(Action.elegir_opcion(o))
            elif tipo == "orden":
                self.g.aplicar(Action.elegir_orden(next(
                    u for u in e.candidatos if u not in e.eleccion_uids)))
            elif e.parametro in ("declaracion_disparadores",
                                 "declaracion_salida"):
                self.g.aplicar(Action.elegir_cartas(
                    tuple(e.candidatos) if aceptar else ()))
            else:
                sel = [u for u in e.eleccion_uids if u in e.candidatos]
                sel += [u for u in quiero
                        if u in e.candidatos and u not in sel]
                sel = sel[:e.maximo]
                sel += [u for u in e.candidatos
                        if u not in sel][:max(0, e.minimo - len(sel))]
                self.g.aplicar(Action.elegir_cartas(tuple(sel)))
        raise AssertionError("demasiadas elecciones")

    def ventana_de(self, clave, *, elegir=(), opcion=None):
        """Acciones de P1 al responder a la habilidad ``clave`` de P0."""
        def es(e):
            if e.tipo.value != "respuesta" or e.jugador != P1:
                return False
            marco = self.g._marco_por_id(e.marco)
            return getattr(marco, "clave", None) == clave
        e = self.seguir(elegir=elegir, opcion=opcion, hasta=es)
        if e is None:
            return []
        propios = {c.uid for c in self.respondedores}
        return [a for a in self.g.acciones_legales(P1) if a.uid in propios]

    def objetivos(self, ref, *, elegir=(), opcion=None):
        """Elección de la ranura declarada ``ref``."""
        return self.seguir(
            elegir=elegir, opcion=opcion,
            hasta=lambda e: e.clave.rsplit(":", 1)[-1] == ref)
