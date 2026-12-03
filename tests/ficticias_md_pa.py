"""Cartas ficticias de laboratorio para el lote MD-PA.

Ninguna de estas cartas existe en el catalogo real ni se carga desde
``datos/programas/``. Se crean en un ``CardDb`` copiado por partida para probar
interpretaciones declarativas. El prefijo ``FIC-MDPA-`` es deliberado: no debe
confundirse con una carta impresa.

Uso tipico::

    g = partida_ficticia(123)
    d = ficha(g, "A01-arma", "Arma que silencia", CardType.ARMA, coste=1,
              continuas=[...])
    arma = poner(g, 0, d, Zone.LINEA_APOYO)
"""
from __future__ import annotations

import itertools

from plantilla_cartas import DB, partida
from myl.engine import CardType
from myl.engine.cards import CardDb, CardDef, CardInst
from myl.engine.zones import Zone


_CONTADOR = itertools.count(1)


def partida_ficticia(seed: int):
    """Partida con un ``CardDb`` propio, para no contaminar el catalogo real."""
    g = partida(seed)
    g.db = CardDb(dict(DB._defs), DB.edicion)
    # ``GameState`` guarda su propia referencia a la base; sin esto las fichas
    # ficticias existen para Game pero no para state.tipo_efectivo().
    g.state.db = g.db
    return g


def ficha(
    g,
    codigo: str,
    nombre: str,
    tipo: CardType,
    *,
    coste: int | None = 0,
    fuerza: int | None = None,
    raza: str = "",
    raza_slug: str = "",
    habilidad: str = "",
    programa: list | None = None,
    continuas: list | None = None,
    restricciones: list | None = None,
    requisitos: dict | None = None,
    requisitos_continuos: dict | None = None,
    requisitos_silenciables: bool = False,
) -> CardDef:
    """Crea una ``CardDef`` ficticia y registra su entrada en ``g``.

    ``codigo`` solo se usa para el nombre visible; el ``def_id`` es unico.
    """
    from myl.engine.game import (
        _declaraciones_continuas, _declaraciones_restricciones,
    )

    def_id = 900000 + next(_CONTADOR)
    d = CardDef(
        id=def_id,
        numero=f"FIC{codigo}",
        nombre=f"FIC-MDPA-{nombre}",
        slug=f"fic-mdp-{codigo}".lower(),
        tipo=tipo,
        raza=raza,
        raza_slug=raza_slug,
        rareza="Ficcion",
        coste_oro=coste,
        fuerza=fuerza,
        habilidad=habilidad,
        sabores="Carta ficticia de laboratorio MD-PA; no es una carta real.",
        palabras_clave=(),
        ilustrador="",
        flags=0,
        texto_flags=0,
    )
    g.db._defs[def_id] = d
    entrada: dict = {}
    if programa:
        entrada["programa"] = list(programa)
    if continuas:
        entrada["continuas"] = list(continuas)
        g.continuas_declaradas[def_id] = _declaraciones_continuas(
            {"continuas": continuas})
    if restricciones:
        entrada["restricciones"] = list(restricciones)
        g.restricciones_declaradas[def_id] = _declaraciones_restricciones(
            {"restricciones": restricciones})
    if requisitos is not None:
        entrada["requisitos_portador"] = dict(requisitos)
    if requisitos_continuos is not None:
        entrada["requisitos_portador_continuos"] = dict(requisitos_continuos)
    if requisitos_silenciables:
        entrada["requisitos_portador_silenciables"] = True
    g.habilidades[def_id] = entrada
    return d


def poner(
    g, jugador: int, d: CardDef, zona: Zone, *,
    controlador: int | None = None, registrar: bool = True,
) -> CardInst:
    """Coloca una copia fisica de la ficha ficticia en ``zona``."""
    if controlador is None and zona.en_juego:
        controlador = jugador
    inst = CardInst(
        uid=g.state.nuevo_uid(), def_id=d.id, owner=jugador,
        controller=controlador if zona.en_juego else None,
        zona=zona, texto_flags=d.texto_flags,
    )
    g.state.jugadores[jugador].zona(zona).append(inst)
    if registrar and zona.en_juego:
        g.registrar_habilidades_de(inst)
    return inst


def anexar(g, portador: CardInst, arma: CardInst) -> CardInst:
    """Anexa como el motor real: mantiene el orden y marca la version."""
    portador.armas.append(arma.uid)
    g.state._armas_version += 1
    return arma


def arma_en(
    g, jugador: int, d: CardDef, portador: CardInst,
) -> CardInst:
    """Pone la ficha como Arma en Apoyo y la anexa al portador."""
    inst = poner(g, jugador, d, Zone.LINEA_APOYO)
    return anexar(g, portador, inst)


def continua(
    clave: str, texto: str, *, ambito: str = "aliados_propios",
    efectos: list | None = None, condiciones: list | None = None,
    filtro: dict | None = None, requiere_tipo: str = "",
) -> dict:
    return {
        "clave": clave, "texto": texto, "ambito": ambito,
        "efectos": list(efectos or ()), "condiciones": list(condiciones or ()),
        **({"filtro": dict(filtro)} if filtro else {}),
        **({"requiere_tipo": requiere_tipo} if requiere_tipo else {}),
    }


def restriccion(
    clave: str, texto: str, *, objetivo: str = "aliado",
    prohibe: str = "", alcance: str = "ambos", filtro: dict | None = None,
    condiciones: list | None = None, fuentes_bloqueadas: str = "",
) -> dict:
    return {
        "clave": clave, "texto": texto, "objetivo": objetivo,
        "prohibe": prohibe, "alcance": alcance,
        "condiciones": list(condiciones or ()),
        **({"filtro": dict(filtro)} if filtro else {}),
        **({"fuentes_bloqueadas": fuentes_bloqueadas}
           if fuentes_bloqueadas else {}),
    }


def entrada_observadora(
    clave: str, pasos: list, *, tipos: list | None = None,
    portador: bool = False, frecuencia: str = "por_carta",
) -> dict:
    """Observador de entrada; ``portador=True`` lo limita al portador real."""
    return {
        "evento": "entrada", "clave": clave,
        "frecuencia_entrada": frecuencia,
        **({"tipos_entrada": list(tipos)} if tipos else {}),
        "cuando": ({"portador": True} if portador else {}),
        "op": "secuencia", "pasos": list(pasos),
    }
