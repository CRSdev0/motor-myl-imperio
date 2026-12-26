"""Validación optativa de Imperio Racial; no modifica el modo laboratorio."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import json
import unicodedata

from .cards import CardFlag, CardType, _RE_SIN_LIMITE_COPIAS

PERFIL = "imperio-racial-2026-12-03"  # Identidad del snapshot de banlist.
MAX_ALIADOS_SIN_RAZA_PRINCIPAL = 4  # DAR abril 2026 §4.1.
_RAZAS_NEUTRAS = frozenset({"sinraza", "noraza"})


def _nombre(texto: str) -> str:
    # Insensible a acentos, espacios, puntuación y variantes de apóstrofo.
    letras = unicodedata.normalize("NFKD", texto.casefold())
    return "".join(c for c in letras if c.isalnum())


def _razas_impresas(carta) -> frozenset[str] | None:
    """Vacío = Sin Raza explícita; None = fuente ausente o incoherente."""
    crudo = getattr(carta, "raza_catalogo_original", None)
    nombre, slug = crudo if crudo is not None else (carta.raza, carta.raza_slug)
    campos = [frozenset(r for parte in v.split("/") if (r := _nombre(parte)))
              for v in (slug, nombre) if isinstance(v, str)]
    campos = [razas for razas in campos if razas]
    if not campos:
        return None
    if any(r & _RAZAS_NEUTRAS for r in campos):
        return frozenset() if all(r <= _RAZAS_NEUTRAS for r in campos) else None
    multiples = [r for r in campos if len(r) > 1]
    # El slug es canónico para una sola raza; la etiqueta impresa también
    # puede declarar varias aunque el slug de catálogo sea abreviado.
    return multiples[0] if multiples else campos[0]


@lru_cache(maxsize=1)
def _perfil():
    archivo = Path(__file__).resolve().parents[2] / "datos" / "torneo" / (PERFIL + ".json")
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    reglas = {_nombre(r["nombre"]): (r["tope"], r.get("tipo"))
              for r in datos["restricciones"]}
    if datos["version"] != PERFIL or len(reglas) != len(datos["restricciones"]):
        raise ValueError("Snapshot de banlist incoherente")
    # Errata ortográfica de la misma ficha, no un segundo límite.
    reglas["sherlockholmes"] = reglas["sherlokholmes"]
    return reglas


@dataclass(frozen=True)
class InformeTorneo:
    errores: tuple[str, ...]
    impresiones_no_verificadas: tuple[int, ...]
    perfil: str = PERFIL
    impresiones_raza_no_verificada: tuple[int, ...] = ()
    aliados_sin_raza_principal: int = 0

    @property
    def estado(self) -> str:
        if self.errores:
            return "ilegal"
        if self.impresiones_no_verificadas or self.impresiones_raza_no_verificada:
            return "no_verificado"
        return "valido"


def validar_torneo(mazo, *, impresiones_verificadas=(), raza_original=None) -> InformeTorneo:
    """Valida construir y vestir el mazo, con la banlist versionada fija.

    impresiones_verificadas contiene IDs cuya elegibilidad para ESTE perfil
    ya fue comprobada externamente; la BD o el nombre no lo prueban. No es
    una verificación vigente en fechas posteriores al snapshot.
    raza_original es el slug de la raza inicial al comprobar tras sideboard.
    """
    errores: list[str] = []
    no_verificadas: set[int] = set()
    verificadas = set(impresiones_verificadas)
    cartas = {}
    for did in dict.fromkeys([*mazo.main, *mazo.side]):
        try:
            d = mazo.db.get(did)
        except KeyError:
            d = None
        if d is None:
            errores.append(f"Impresión desconocida: {did}")
        else:
            cartas[did] = d
            if did not in verificadas:
                no_verificadas.add(did)
    principal = [cartas[i] for i in mazo.main if i in cartas]
    if len(mazo.main) != 50:
        errores.append("El mazo principal debe tener exactamente 50 cartas.")
    if len(mazo.side) > 15:
        errores.append("El banquillo admite como máximo 15 cartas.")
    tipos = {CardType.ALIADO, CardType.ARMA, CardType.TOTEM}
    if sum(c.tipo in tipos for c in principal) < 17:
        errores.append("Se requieren 17 Aliados, Armas o Tótems en el principal.")
    if not any(c.es_oro_inicial for c in principal):
        errores.append("El principal necesita un Oro Inicial válido (DAR 4.2).")

    por_aliado = {i: _razas_impresas(c) for i, c in cartas.items() if c.tipo is CardType.ALIADO}
    raza_no_verificada = {i for i, r in por_aliado.items() if r is None}
    sin_raza = sum(i in por_aliado and por_aliado[i] == frozenset() for i in mazo.main)
    if sin_raza > MAX_ALIADOS_SIN_RAZA_PRINCIPAL:
        errores.append(f"El principal admite hasta {MAX_ALIADOS_SIN_RAZA_PRINCIPAL} "
                       f"copias de Aliados Sin Raza (tiene {sin_raza}).")
    razas = {r for i in mazo.main for r in (por_aliado.get(i) or ())}
    raza_registrada = {_nombre(raza_original)} if raza_original is not None else razas
    if len(razas) > 1 or razas - raza_registrada:
        errores.append("El principal debe conservar una sola raza en Imperio Racial.")
    # El tope de neutros se aplica al principal presentado al inicio de cada
    # juego, no a la suma principal + banquillo. La raza sí se mantiene.
    raza_principal_incierta = (not raza_registrada and
                               any(i in raza_no_verificada for i in mazo.main))
    for i in dict.fromkeys(mazo.side):
        r = por_aliado.get(i)
        if r and (len(r) > 1 or (r - raza_registrada and not raza_principal_incierta)):
            errores.append(f"Aliado de banquillo fuera de la raza registrada: {cartas[i].nombre}")
    reglas = _perfil()
    grupos = {}
    conteo = Counter()
    for i in [*mazo.main, *mazo.side]:
        d = cartas.get(i)
        if d is None:
            continue
        nombre = _nombre(d.nombre)
        if nombre == "sherlokholmes":
            nombre = "sherlockholmes"
        conteo[nombre] += 1
        grupos.setdefault(nombre, {})[d.id] = d

    for nombre, impresiones in grupos.items():
        defs = tuple(impresiones.values())
        regla = reglas.get(nombre)
        tope = None
        if regla:
            limite, tipo = regla
            if tipo is None or all(c.tipo.value.casefold() == tipo.casefold() for c in defs):
                tope = limite
            else:
                # Homónimo ambiguo: no se autoriza como Oro Drácula.
                no_verificadas.update(c.id for c in defs)
        if tope is None:
            if any(c.es_unica for c in defs):
                tope = 1
            elif not all(c.sin_limite_copias or bool(c.flags & CardFlag.SIN_LIMITE_COPIAS)
                         or bool(_RE_SIN_LIMITE_COPIAS.search(c.habilidad or "")) for c in defs):
                tope = 3
        if tope is not None and conteo[nombre] > tope:
            errores.append(f"{defs[0].nombre}: {conteo[nombre]} copias entre principal y banquillo (máx. {tope}).")
    return InformeTorneo(tuple(dict.fromkeys(errores)), tuple(sorted(no_verificadas)),
                         impresiones_raza_no_verificada=tuple(sorted(raza_no_verificada)),
                         aliados_sin_raza_principal=sin_raza)
