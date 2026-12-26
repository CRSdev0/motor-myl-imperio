"""Carga de `datos/costes_alternativos.json`.

Un modulo diminuto y a proposito. Podria ser una funcion en `game.py`, pero el
coste alternativo de una carta es un DATO IMPRESO, igual que su coste o su
habilidad, y por eso vive en `datos/` y no en el codigo. La ventaja practica es
que a\u00f1adir la segunda carta con coste alternativo es escribir en el JSON y no
tocar el motor.
"""

from __future__ import annotations

import json
import os
from functools import lru_cache
from typing import Any

RUTA = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))))),
    "datos", "costes_alternativos.json",
)


@lru_cache(maxsize=1)
def _datos() -> dict[str, Any]:
    with open(RUTA, encoding="utf-8") as f:
        return json.load(f)


def alternativas() -> dict[str, Any]:
    """Todas las cartas con coste alternativo, por numero impreso."""
    return dict(_datos().get("cartas", {}))


def alternativo_de(def_card: Any) -> dict | None:
    """El coste alternativo de una carta, o ``None`` si no lo tiene.

    Se busca por **numero impreso** y no por ``id`` de definicion. El id cambio
    al reimportar los textos y hay que buscarlo en la base para conocerlo, o sea
    que es un dato que no se puede comprobar leyendo el JSON; el numero impreso
    si. Y el error de esa eleccion fue mio: puse un id de memoria y resulto ser
    otro, con lo que Azazel no tenia coste alternativo y el motor no lo
    encuentra.

    Los ceros a la izquierda se quitan de LOS DOS lados. En la base el numero va
    sin ceros ("133") y en el JSON se escriben con ceros, porque asi se ordenan
    las claves al leer el fichero. Compararlos tal cual es el mismo error otra
    vez, y cuesta el mismo rato: Azazel se quedaba sin coste alternativo y nadie
    sabria por que.

    Que una carta no tenga coste alternativo es el caso normal de 301 de las
    302, asi que se devuelve ``None`` y no una excepcion.
    """
    numero = (def_card.numero or "").lstrip("0")
    cartas = _datos().get("cartas", {})
    entrada = None
    for clave, valor in cartas.items():
        if clave.lstrip("0") == numero:
            entrada = valor
            break
    if entrada is None:
        return None
    return dict(entrada.get("alternativo") or {})


def condicion_ventana_de(def_card: Any) -> tuple:
    """Condicion de VENTANA de la via gratuita de una respuesta (ECL-024 /
    ECL-010 E.COLAPSO), o ``()`` si la carta no la declara.

    ``("mirar_mano", "buscar_castillo")`` = en respuesta a que tu oponente
    fuera a mirar tu mano o buscar cartas en un Castillo (#276/#291): la via
    gratuita solo existe si el efecto respondido hace una de las dos cosas, con
    la zona conocida en el Paso D. No es parte del coste (no entra en
    ``Coste``): decide cuando se OFRECE esta forma de pagar.
    """
    numero = (def_card.numero or "").lstrip("0")
    for clave, valor in _datos().get("cartas", {}).items():
        if clave.lstrip("0") == numero:
            return tuple(valor.get("condicion_ventana") or ())
    return ()


def destino_via_gratuita_de(def_card: Any) -> "str | None":
    """Destino final (``destierro``) que fija la VIA GRATUITA de la carta, o
    ``None`` (F3 etapa 8C-1; #023/#059: «puedes jugar este Talisman sin pagar
    su coste y Destierralo»). Pagando el coste impreso no se aplica."""
    numero = (def_card.numero or "").lstrip("0")
    for clave, valor in _datos().get("cartas", {}).items():
        if clave.lstrip("0") == numero:
            return valor.get("destino_via_gratuita")
    return None

def destierro_al_declarar_via_gratuita_de(def_card: Any) -> bool:
    """Indica si la vía gratuita compromete la carta en Destierro en A."""
    numero = (def_card.numero or "").lstrip("0")
    for clave, valor in _datos().get("cartas", {}).items():
        if clave.lstrip("0") == numero:
            return valor.get("destierro_al_declarar_via_gratuita") is True
    return False
