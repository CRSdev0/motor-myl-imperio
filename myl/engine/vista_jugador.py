"""Proyección por asiento. Las referencias del host no forman parte del mensaje."""
from __future__ import annotations

from dataclasses import dataclass, field

from .cards import Zone

_ZONAS_PUBLICAS = (
    Zone.RESERVA_ORO, Zone.ORO_PAGADO, Zone.LINEA_DEFENSA, Zone.LINEA_ATAQUE,
    Zone.LINEA_APOYO, Zone.CEMENTERIO, Zone.DESTIERRO,
)
_ZONAS = frozenset(z.value for z in Zone)
_ZONAS_PUBLICAS_TXT = frozenset(z.value for z in _ZONAS_PUBLICAS)
_EVENTOS_NUM = {"robar", "dano_castillo", "botar", "barajar_castillo"}


@dataclass
class VistaAsiento:
    """Separar los puentes de referencia internos del documento serializable."""

    documento: dict
    por_uid: dict[int, str] = field(repr=False)
    por_ref: dict[str, int] = field(repr=False)


def texto_impreso_efectivo(juego,d):
    """Una correccion nominal de visibilidad, sin ampliar acceso ni modificar DB.
    #2184 LTD 175 SP, Fe de Erratas Julio 2026 p16 item30: no puede ser
    Anulado; la transcripcion SQL local anadio inmunidad de habilidad espuria.
    """
    texto=d.habilidad
    if (juego.db.ediciones.get(d.edicion_id,{}).get("slug")=="libertadores"
            and str(d.numero)=="2184"):
        return texto.replace("No puede ser Anulado ni su habilidad cancelada.",
                             "No puede ser Anulado.",1)
    if (juego.db.ediciones.get(d.edicion_id,{}).get("slug")=="libertadores"
            and str(d.numero)=="2160" and d.nombre.lower()=="sable corto"):
        # LTD 151-157 V y articulo oficial Open Nacional 2026.
        # SQL permanece intocable; la superposicion solo corrige esta frase.
        return texto.replace("El portador gana 1 de Fuerza e Indestructible.",
                             "El portador gana 1 de Fuerza e Indesterrable.",1)
    if (juego.db.ediciones.get(d.edicion_id,{}).get("slug")=="onyria"
            and str(d.numero)=="3209" and "lemental" in d.nombre.lower()):
        # ONY 110-160 C, primarias oficiales 110.png/209.png.
        return texto.replace("Aliado Holmes", "Aliado Sherlock Holmes",1)
    return texto


def _ficha(juego, c, ref):
    if c.def_id < 0:
        # El Oro virtual/de prueba no revela una definición oculta.
        return {"ref": ref, "tipo": "Oro", "nombre": "Oro de prueba", "dueno": c.owner,
                "controlador": c.controller, "zona": c.zona.value}
    d = juego.db.get(c.def_id)
    ed = juego.db.ediciones.get(d.edicion_id) or {}
    f = {
        "ref": ref, "edicion": ed.get("slug"), "numero": d.numero,
        "nombre": juego.state.nombre_de(c), "tipo": juego.state.tipo_efectivo(c).value,
        "zona": c.zona.value, "dueno": c.owner, "controlador": c.controller,
        "coste_impreso": d.coste_oro, "texto_impreso": texto_impreso_efectivo(juego,d)[:680],
    }
    if c.zona.en_juego and juego.state.tipo_efectivo(c).value == "Aliado":
        f["fuerza"] = juego.fuerza_efectiva(c)
    return f


def _eventos(juego, asiento):
    """No exportar un evento completo, su tick ni un ID nativo.

    El filtro por destinatario es condición necesaria pero no suficiente. Solo
    se copian los campos de eventos cuyo significado soporta este protocolo.
    """
    visibles = []
    for e in juego.eventos_para(asiento):
        t = e.get("tipo")
        jug = e.get("jugador")
        if type(jug) is not int or jug not in (0, 1):
            continue
        fila = {"tipo": t, "asiento": jug}
        if t == "mover":
            de, a = e.get("de"), e.get("a")
            if de not in _ZONAS or a not in _ZONAS:
                continue
            if de not in _ZONAS_PUBLICAS_TXT and a not in _ZONAS_PUBLICAS_TXT:
                # Una transición privada no es un evento de interfaz de v1.
                continue
            fila.update(de=de, a=a)
            if e.get("identidad_publica") is True and type(e.get("nombre")) is str:
                fila["nombre_visible"] = e["nombre"][:110]
        elif t == "mostrar_carta":
            if (e.get("publica") is not True or type(e.get("nombre")) is not str
                    or e.get("zona_origen") not in _ZONAS):
                continue
            fila.update(nombre_visible=e["nombre"][:110], de=e["zona_origen"])
        elif t in _EVENTOS_NUM:
            if type(e.get("n")) is not int or e["n"] < 0:
                continue
            fila["cantidad"] = e["n"]
        elif t in ("declarar_ataque", "declarar_bloqueo"):
            # El multicard se consulta en la mesa actual con actores y referencias.
            # No copiar diccionarios del motor ni el actor legado de bloqueo.
            continue
        else:
            continue
        visibles.append(fila)
    return visibles[-12:]


def proyectar_asiento(juego, asiento: int) -> VistaAsiento:
    """Lista blanca de mesa, conteos y Mano autorizada, sin tope ni orden de Castillo."""
    if type(asiento) is not int or asiento not in (0, 1) or len(juego.state.jugadores) != 2:
        raise ValueError("asiento inválido")
    por_uid, por_ref, poblaciones = {}, {}, []
    for i, p in enumerate(juego.state.jugadores):
        es_publica = juego.mano_publica_de(i)
        ver_mano = asiento == i or es_publica
        fila = {"asiento": i, "mano_cantidad": len(p.mano), "mano_publica": es_publica,
                "castillo_cantidad": len(p.castillo), "mesa_y_zonas": []}
        if ver_mano:
            fila["mano"] = []
        for zona in _ZONAS_PUBLICAS + ((Zone.MANO,) if ver_mano else ()):
            # El orden de la Mano no es una señal de cómo llegó desde el Castillo.
            cartas = sorted(p.zona(zona), key=lambda c: (c.def_id, c.uid)) if zona is Zone.MANO else p.zona(zona)
            for c in cartas:
                ref = f"r{len(por_uid)+1}"
                por_uid[c.uid] = ref
                por_ref[ref] = c.uid
                destino = fila["mano"] if zona is Zone.MANO else fila["mesa_y_zonas"]
                destino.append(_ficha(juego, c, ref))
        poblaciones.append(fila)
    return VistaAsiento({
        "asiento": asiento, "turno": juego.state.turno,
        # El sorteo de primer jugador ya es público antes del mulligan.
        # turno_de se inicializa al comenzar T1; antes activo tiene el sorteo.
        "jugador_del_turno": juego.state.activo if juego.state.turno==0 else juego.state.turno_de,
        "fase": juego.state.tp.name,
        "jugadores": poblaciones, "historial_visible": _eventos(juego, asiento),
        "combate": {
            "atacantes": [por_uid[u] for u in juego.atacantes if u in por_uid],
            "bloqueos": [[por_uid[b], por_uid[a]] for b, a in juego.pares_de_bloqueo()
                         if b in por_uid and a in por_uid],
        },
    }, por_uid, por_ref)
