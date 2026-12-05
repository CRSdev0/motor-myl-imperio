"""El mini-lenguaje de filtros, probado contra las cartas REALES.

La tentacion al probar un filtro es usar cartas inventadas: "una con coste 3
que no sea Talisman". El problema es que asi no se comprueba que el filtro
coincida con lo que dicen las cartas de verdad, que es justo lo que importa. Si
"coste 2 o menos" esta mal construido, un test con cartas falsas pasa igual.

Por eso todos los tests de abajo usan cartas reales de la edicion, y los
resultados se contrastan con el texto impreso de la carta. "Cain busca dos
Aliados de coste 2 o menos" se verifica buscando en la DB que existe un Aliado
de coste <= 2, y que el filtro NO deja pasar a uno de coste 3 aunque sea
Aliado.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from myl.bot.deckbuilder import construir_mazo  # noqa: E402
from myl.engine import CardDb, CardInst, CardType, Game, Zone  # noqa: E402
from myl.engine import filtros as F  # noqa: E402
from myl.engine.cards import CardDef  # noqa: E402

DB = CardDb.load()
F.construir_grupos(DB)
TODAS = DB.all()
FALLOS: list[str] = []
TOTAL = 0


def chk(desc: str, cond: bool, extra: str = "") -> None:
    global TOTAL
    TOTAL += 1
    if not cond:
        FALLOS.append(f"{desc}  [{extra}]")
        print(f"  [FALLA] {desc}  {extra}")


def hdr(t: str) -> None:
    print(f"\n{t}")


def por_tipo(t: CardType) -> list[CardDef]:
    return [d for d in TODAS if d.tipo is t]


def texto(d: CardDef) -> str:
    return " ".join((d.habilidad or "").split())


def con_filtro(f, d: CardDef, ctx=None) -> bool:
    return f(d, ctx or F.Contexto())


# ------------------------------------------------------------------
hdr("F1  tipo: las 5 familias de la edicion")
chk("Aliado", con_filtro(F.tipo("Aliado"), next(iter(por_tipo(CardType.ALIADO)))))
chk("y NO acepta un Oro", not con_filtro(F.tipo("Aliado"), next(iter(por_tipo(CardType.ORO)))))
for nombre, t in [("Arma", CardType.ARMA), ("Tótem", CardType.TOTEM),
                  ("Oro", CardType.ORO), ("Talismán", CardType.TALISMAN)]:
    muestra = por_tipo(t)[0]
    chk(f"filtra {nombre}", con_filtro(F.tipo(nombre), muestra), muestra.nombre)
    otros = [x for x in por_tipo(t) if x.tipo is t][0]
    chk(f"  y solo {nombre}", not con_filtro(F.tipo(nombre), next(d for d in TODAS if d.tipo is not t)))

hdr("F1b  tipo() con varios nombres = union (el 'o' del texto)")
u = F.tipo("Aliado", "Arma")
chk("acepta un Aliado", con_filtro(u, por_tipo(CardType.ALIADO)[0]))
chk("acepta un Arma", con_filtro(u, por_tipo(CardType.ARMA)[0]))
chk("rechaza un Oro", not con_filtro(u, por_tipo(CardType.ORO)[0]))
try:
    F.tipo("Dragon")
    chk("un tipo inexistente debe fallar", False, "no fallo")
except KeyError as e:
    chk("un tipo inexistente falla con un error util", "Conocidos" in str(e), str(e)[:60])

# ------------------------------------------------------------------
hdr("F2  coste: exacto / o menos / o mas  (los tres son cartas distintas)")
aliados = por_tipo(CardType.ALIADO)
c1 = next(d for d in aliados if d.coste_oro == 1)
c2 = next(d for d in aliados if d.coste_oro == 2)
c3 = next(d for d in aliados if d.coste_oro == 3)
print(f"  (muestras reales: c1={c1.nombre} c2={c2.nombre} c3={c3.nombre})")

chk("coste_exacto(2) acepta coste 2", con_filtro(F.coste_exacto(2), c2))
chk("coste_exacto(2) RECHAZA coste 1", not con_filtro(F.coste_exacto(2), c1))
chk("coste_exacto(2) RECHAZA coste 3", not con_filtro(F.coste_exacto(2), c3))
chk("coste_max(2) acepta coste 1", con_filtro(F.coste_max(2), c1))
chk("coste_max(2) acepta coste 2", con_filtro(F.coste_max(2), c2))
chk("coste_max(2) RECHAZA coste 3", not con_filtro(F.coste_max(2), c3), c3.nombre)
chk("coste_min(3) RECHAZA coste 2", not con_filtro(F.coste_min(3), c2))
chk("coste_min(3) acepta coste 3", con_filtro(F.coste_min(3), c3))

hdr("F2b  Un Oro sin coste impreso NO cuenta como coste 0")
oro_sin_coste = [d for d in por_tipo(CardType.ORO) if d.coste_oro is None]
chk("hay Oros sin coste impreso", len(oro_sin_coste) > 0, str(len(oro_sin_coste)))
if oro_sin_coste:
    d = oro_sin_coste[0]
    chk("coste_max(0) NO lo acepta (no cuesta 0, no cuesta nada)",
        not con_filtro(F.coste_max(0), d), d.nombre)
    chk("coste_exacto(0) tampoco",
        not con_filtro(F.coste_exacto(0), d), d.nombre)
    chk("coste_min(0) TAMPOCO: una carta sin coste impreso no cuesta 0 ni mas",
        not con_filtro(F.coste_min(0), d),
        "un filtro de coste NO debe incluir cartas sin coste impreso")

# ------------------------------------------------------------------
hdr("F3  no_tipo: 'que no sea Oro' / 'ni Aliado ni Talisman'")
f = F.no_tipo("Oro")
chk("rechaza un Oro", not con_filtro(f, por_tipo(CardType.ORO)[0]))
chk("acepta un Aliado", con_filtro(f, por_tipo(CardType.ALIADO)[0]))
f2 = F.no_tipo("Aliado", "Talismán")
chk("'ni Aliado ni Talisman' rechaza Aliado", not con_filtro(f2, por_tipo(CardType.ALIADO)[0]))
chk("'ni Aliado ni Talisman' rechaza Talisman", not con_filtro(f2, por_tipo(CardType.TALISMAN)[0]))
chk("y acepta un Oro", con_filtro(f2, por_tipo(CardType.ORO)[0]))
# la carta Onsen: "una carta que no sea Aliado ni Talisman"
onsen = next((d for d in TODAS if d.nombre == "Onsen"), None)
chk("Onsen existe en la edicion", onsen is not None)
if onsen:
    chk("su texto pide 'que no sea Aliado ni Talisman'",
        "no sea Aliado ni Talism" in texto(onsen), texto(onsen)[:80])

# ------------------------------------------------------------------
hdr("F4  no_nombre: 'que no sea Beleth' (Beleth #052)")
beleth = next((d for d in TODAS if d.nombre == "Beleth"), None)
otro = por_tipo(CardType.ALIADO)[0]
chk("Beleth existe", beleth is not None)
if beleth:
    f = F.no_nombre("Beleth")
    chk("rechaza a Beleth", not con_filtro(f, beleth), beleth.nombre)
    chk("acepta a otro Aliado", con_filtro(f, otro), otro.nombre)
    chk("y su texto lo pide de verdad", "no sean Beleth" in texto(beleth), texto(beleth)[:110])

hdr("F4b  no_nombre excluye la carta que usa la habilidad (autoexclusion)")
# Sin esto, Ezequiel podria buscarse a si mismo desde el Cementerio con Exhumar
ezequiel = next((d for d in TODAS if d.nombre == "Ezequiel"), None)
chk("Ezequiel existe", ezequiel is not None)
if ezequiel:
    # OJO: la autorreferencia por nombre se prueba con un NOMBRE DE REFERENCIA
    # explicito, no leyendo la carta. La version anterior de este test
    # comprobaba que #081 Ezequiel decia "un Aliado que no sea Ezequiel"; con el
    # texto corregido esa clausula YA NO ESTA en la carta (su habilidad real es
    # buscar un Aliado, jugarlo pagando su coste, y hacer Descartar al rival), y
    # no existe ninguna otra carta del pool que la tenga. El filtro sigue siendo
    # valido y se prueba igual, pero por su comportamiento y no por una palabra
    # que la carta ya no dice.
    chk("su texto ya NO incluye la autorreferencia (se elimino al corregir el texto)",
        "que no sea Ezequiel" not in texto(ezequiel), texto(ezequiel)[:80])
    f = F.no_nombre()
    ctx = F.Contexto(nombre_referencia="Ezequiel")
    chk("con el nombre de referencia, se rechaza a si mismo",
        not con_filtro(f, ezequiel, ctx), ezequiel.nombre)
    chk("y rechaza tambien las OTRAS copias suyas (mismo nombre = misma carta)",
        not con_filtro(f, ezequiel, F.Contexto(nombre_referencia="ezequiel")),
        "el nombre deberia ser case-insensitive")
    chk("si la referencia es otra carta, no se rechaza",
        con_filtro(f, ezequiel, F.Contexto(nombre_referencia="Cain")), ezequiel.nombre)
    chk("y sin referencia, no se rechaza nada por autorreferencia",
        con_filtro(f, ezequiel, F.Contexto()), ezequiel.nombre)

# ------------------------------------------------------------------
hdr("F5  grupos: 'un Sello', 'un Totem Monte', 'Aliados Paladin'")
sellos = F.grupo("Sello")
chk("el grupo Sello tiene 7 cartas", len(sellos) == 7, str(len(sellos)))
chk("y son los siete nombres correctos",
    sellos == frozenset(["Primer Sello", "Segundo Sello", "Tercer Sello", "Cuarto Sello",
                         "Quinto Sello", "Sexto Sello", "Septimo Sello"]), str(sorted(sellos)))
f = F.del_grupo("Sello")
for n in sellos:
    d = next(x for x in TODAS if x.nombre == n)
    chk(f"  {n} pasa el filtro 'un Sello'", con_filtro(f, d), n)
no_sello = next(d for d in por_tipo(CardType.TALISMAN) if d.nombre not in sellos)
chk("un Talisman que no es Sello NO pasa", not con_filtro(f, no_sello), no_sello.nombre)

monte = F.del_grupo("Monte")
chk("el grupo Monte tiene 2", len(F.grupo("Monte")) == 2, str(F.grupo("Monte")))
totem_monte = F.y(F.tipo("Tótem"), monte)
for n in F.grupo("Monte"):
    d = next(x for x in TODAS if x.nombre == n)
    chk(f"  {n} es un Totem Monte", con_filtro(totem_monte, d), n)
chk("pero un Totem que no es Monte no", not con_filtro(totem_monte, por_tipo(CardType.TOTEM)[0]))
try:
    F.grupo("GrupoInexistente")
    chk("un grupo inexistente debe fallar", False, "no fallo")
except KeyError as e:
    chk("un grupo inexistente falla con error util", "Construidos" in str(e), str(e)[:60])

# ------------------------------------------------------------------
hdr("F6  ARQUETIPO por nombre: 'una carta de nombre Azi' (Dagon #073)")
# REESCRITO tras el dictamen 03 (D21.1). Este bloque afirmaba que Azi era una
# RAZA ADQUIRIDA, leida de la clausula "Se considera Azi en todas las Zonas".
# ESA CLAUSULA NO EXISTE EN NINGUNA DE LAS 302 CARTAS: era una invencion de la
# API de la que se copio la base, y cuatro cartas la tenian (Dagon, Canaan, Cush,
# Azazel). Verificado contra la imagen de las cuatro.
#
# Azi no es una raza: es un ARQUETIPO, una raiz lexica del nombre
# (DAR Furia Extendido 4.9). Y la pertenencia se decide con una lista explicita,
# no con una regex, porque la regla lexical no reproduce la clasificacion real.
dagon = next((d for d in TODAS if d.nombre == "Dagon"), None)
chk("Dagon existe", dagon is not None)
if dagon:
    chk('su texto pide "una carta de nombre Azi"', "de nombre Azi" in texto(dagon), texto(dagon)[:90])
    chk("y NO dice 'Se considera Azi' (esa clausula no existe, D21.1)",
        "Se considera" not in texto(dagon), texto(dagon)[:90])
    chk("su raza IMPRESA es dragon, y lo es de verdad", dagon.raza_slug == "dragon", dagon.raza_slug)
    chk("no es una carta Azi ella misma: busca una, no es una",
        not F.de_nombre("Azi")(dagon, F.Contexto(nombre_referencia="")), "")

azi = F.de_nombre("azi")
chk("ninguna carta tiene Azi como raza IMPRESA, y eso es correcto",
    not [d for d in TODAS if (d.raza_slug or "").lower() == "azi"], "")
con_azi = [d for d in TODAS if con_filtro(azi, d)]
chk("el filtro por NOMBRE encuentra las 3 del arquetipo", len(con_azi) == 3, str(len(con_azi)))
chk("y son exactamente las de la tabla del dictamen",
    {int(d.numero) for d in con_azi} == {151, 152, 175},
    str(sorted(int(d.numero) for d in con_azi)))
chk("no encuentra a Dagon, que solo busca Azis", not any(d.nombre == "Dagon" for d in con_azi), "")
# Las dos trampas de subcadena, que un "azi in nombre" wouldn' t filtrar:
chk("NO encuentra a Angel Raziel ('azi' esta dentro de 'raziel')",
    not con_filtro(azi, next(d for d in TODAS if "Raziel" in d.nombre)), "")
chk("NO encuentra a Aniquilar Titanes (plural, y hostil al arquetipo)",
    not con_filtro(F.de_nombre("titan"), next(d for d in TODAS if "Aniquilar" in d.nombre)), "")
# Y los dos casos que SI entran y un token exacto NO entraria:
chk("SI incluye a Nephilim TITANICO, aunque no tenga el token 'TITAN' exacto",
    con_filtro(F.de_nombre("titan"), next(d for d in TODAS if "Nephilim" in d.nombre)), "")
chk("SI incluye a Los Siete SELLOS, aunque diga 'Sellos' en plural",
    con_filtro(F.de_nombre("sello"), next(d for d in TODAS if "Siete Sellos" in d.nombre)), "")
# Los otros tres arquetipos
for raiz, cuantos in (("bandido", 4), ("sello", 8)):
    n = len([d for d in TODAS if con_filtro(F.de_nombre(raiz), d)])
    chk(f"el arquetipo {raiz} tiene {cuantos} miembros", n == cuantos, str(n))
chk("una raza impresa normal tambien funciona (sombra)",
    len([d for d in TODAS if con_filtro(F.de_raza("sombra"), d)]) > 0, "")

# ------------------------------------------------------------------
hdr("F7  combinadores: y / o / no")
cain = next(d for d in TODAS if d.nombre == "Cain")
# Cain: "busca dos Aliados de coste 2 o menos"
f_cain = F.y(F.tipo("Aliado"), F.coste_max(2))
chk("el filtro de Cain acepta un Aliado de coste <= 2",
    any(con_filtro(f_cain, d) for d in aliados), "ningun Aliado barato")
caros = [d for d in aliados if d.coste_oro is not None and d.coste_oro > 2]
chk("hay Aliados de coste > 2 que el filtro debe rechazar", len(caros) > 0, str(len(caros)))
chk("y rechaza TODOS los Aliados de coste > 2",
    all(not con_filtro(f_cain, d) for d in caros),
    str([d.nombre for d in caros if con_filtro(f_cain, d)]))
chk("y rechaza un no-Aliado barato",
    not any(con_filtro(f_cain, d) for d in por_tipo(CardType.ORO) if (d.coste_oro or 0) <= 2), "")
f_no = F.no(F.tipo("Oro"))
chk("no() invierte", not con_filtro(f_no, por_tipo(CardType.ORO)[0]))
chk("no() deja pasar lo demas", con_filtro(f_no, por_tipo(CardType.ALIADO)[0]))
f_o = F.o(F.tipo("Arma"), F.tipo("Tótem"))
chk("o() acepta uno de los dos",
    con_filtro(f_o, por_tipo(CardType.ARMA)[0]) and con_filtro(f_o, por_tipo(CardType.TOTEM)[0]))
chk("o() rechaza el tercero", not con_filtro(f_o, por_tipo(CardType.ALIADO)[0]))

# ------------------------------------------------------------------
hdr("F8  filtros que dependen del contexto: mismo_tipo / mismo_nombre")
grimorio = next((d for d in TODAS if d.nombre == "Grimorio"), None)
chk("Grimorio existe", grimorio is not None)
if grimorio:
    chk("su texto pide 'una carta del mismo tipo'", "mismo tipo" in texto(grimorio), texto(grimorio)[:90])
f = F.misma_clase_que()
aliado_ref = por_tipo(CardType.ALIADO)[0]
arma_ref = por_tipo(CardType.ARMA)[0]
chk("con referencia Aliado, acepta Aliados", con_filtro(f, aliado_ref, F.Contexto(referencia=aliado_ref)))
chk("con referencia Aliado, rechaza Armas", not con_filtro(f, arma_ref, F.Contexto(referencia=aliado_ref)))
chk("sin referencia, deja pasar todo (no se sabe todavia)", con_filtro(f, arma_ref, F.Contexto()))

dos = next((d for d in TODAS if d.nombre == "Dos de cada uno"), None)
chk("'Dos de cada uno' existe", dos is not None)
if dos:
    # El texto corregido de #102 dice "del mismo TIPO", no "del mismo nombre".
    # Ninguna de las 302 cartas usa la construccion "mismo nombre" (si
    # "distinto nombre", en cuatro). El filtro se sigue probando, pero por su
    # comportamiento y no por una palabra que la carta ya no dice.
    chk("su texto pide 'del mismo TIPO', no 'del mismo nombre'",
        "mismo tipo" in texto(dos) and "mismo nombre" not in texto(dos), texto(dos)[:80])
cain = next(d for d in TODAS if d.nombre == "Cain")
otro_aliado = next(d for d in aliados if d.nombre != "Cain")
fm = F.mismo_nombre_que()
chk("con referencia Cain, solo Cain cumple", con_filtro(fm, cain, F.Contexto(referencia=cain)))
chk("con referencia Cain, otro Aliado NO cumple",
    not con_filtro(fm, otro_aliado, F.Contexto(referencia=cain)), otro_aliado.nombre)

# ------------------------------------------------------------------
hdr("F9  el registro por nombre cubre las 55 cartas")
nombres = sorted(F._REGISTRO)
chk("hay filtros registrados", len(nombres) >= 40, str(len(nombres)))
# cada filtro registrado debe funcionar con una carta real
for n in nombres:
    f = F.filtro_por_nombre(n)
    chk(f"  {n} se puede construir y evaluar", isinstance(con_filtro(f, TODAS[0]), bool), "")
# los nombres que usan las cartas concretas del analisis
for n in ["aliado", "arma", "totem", "oro", "talisman", "aliado_o_arma", "aliado_o_totem",
          "arma_o_totem", "no_oro", "no_aliado_ni_talisman", "coste_2_o_menos",
          "coste_3_o_mas", "sello", "mismo_tipo", "mismo_nombre",
          # Los arquetipos se registran con prefijo "nombre_" a proposito. Antes
          # "azi" era un filtro de RAZA (quegia de una clausula que no existe) y
          # ahora es un filtro de NOMBRE. Dejarlo como "azi" haria que un
          # programa de carta dijera "busca una carta azi" sin que se pudiera
          # saber si el autor pensaba en raza o en arquetipo.
          "nombre_azi", "nombre_titan", "nombre_bandido", "nombre_sello"]:
    chk(f"  el filtro {n!r} existe", n in F._REGISTRO, "falta")
try:
    F.filtro_por_nombre("filtro_que_no_existe")
    chk("un filtro desconocido debe fallar", False, "no fallo")
except KeyError as e:
    chk("un filtro desconocido falla con error util", "Registrados" in str(e), str(e)[:60])

# ------------------------------------------------------------------
hdr("F10  cartas_validas: filtra y RESPETA EL ORDEN (el jugador elige)")
import random  # noqa: E402

filas = [None]  # placeholder para aclarar tipos
# construir instancias falsas solo para el orden; el filtro mira el CardDef
class _Fila:
    def __init__(self, did, uid):
        self.def_id = did
        self.uid = uid


barajado = TODAS[:]
random.Random(7).shuffle(barajado)
filas = [_Fila(d.id, i + 1) for i, d in enumerate(barajado)]
resultado = F.cartas_validas(DB, filas, F.tipo("Oro"))
uids = [f.uid for f in resultado]
chk("devuelve solo Oros", all(DB.get(f.def_id).tipo is CardType.ORO for f in resultado), "")
chk("y en el MISMO orden de entrada (no los reordena)",
    uids == sorted(uids), f"{uids[:5]} vs {sorted(uids)[:5]}")
chk("filtra lo que no es Oro", len(resultado) < len(filas), "no filtro nada")
# el contexto se propaga
ctx = F.Contexto(referencia=por_tipo(CardType.ALIADO)[0])
r2 = F.cartas_validas(DB, filas, F.misma_clase_que(), ctx)
chk("el contexto llega al filtro", all(DB.get(f.def_id).tipo is CardType.ALIADO for f in r2), "")

# ------------------------------------------------------------------
hdr("F11  Filtros SOBRE EL CONJUNTO elegido (dictamen D2)")
# #099 Legión Demoniaca: "Busca tres cartas de DISTINTO NOMBRE en el Castillo
# oponente y Destiérralas" -> los nombres difieren ENTRE ELLOS.
# #102 Dos de cada uno: "Busca dos cartas del MISMO TIPO que no sean Talismán"
# -> comparten nombre ENTRE ELLOS. Son el espejo exacto, y confundirlos daria
# una carta que hace justo lo contrario de lo que dice.

cai = next(d for d in aliados if d.nombre == "Cain")
caam = next(d for d in aliados if d.nombre == "Canaán")
legion = next((d for d in TODAS if d.nombre == "Legión Demoniaca"), None)
chk("Legión Demoniaca existe", legion is not None)
if legion:
    chk("su texto pide 'tres cartas de distinto nombre'",
        "distinto nombre" in texto(legion), texto(legion)[:120])

f_distinto = F.distinto_de_las_elegidas()
ctx = F.Contexto(elegidas=[cai])
chk("con Cain ya elegida, Cain NO vuelve a pasar (mismo nombre)", not con_filtro(f_distinto, cain, ctx), "")
chk("pero otra carta si", con_filtro(f_distinto, caam, ctx), caam.nombre)
chk("con la lista vacia, cualquier carta pasa", con_filtro(f_distinto, cain, F.Contexto()), "")
ctx3 = F.Contexto(elegidas=[cai, caam])
chk("con dos elegidas, ambas quedan excluidas",
    not con_filtro(f_distinto, cain, ctx3) and not con_filtro(f_distinto, caam, ctx3), "")

f_mismo = F.mismo_nombre_entre_ellas()
chk("mismo_nombre: con la lista vacia, la primera carta pasa (define el nombre)",
    con_filtro(f_mismo, cain, F.Contexto()), "")
ctx = F.Contexto(elegidas=[cai])
chk("mismo_nombre: con Cain elegida, SOLO pasa otro Cain", con_filtro(f_mismo, cain, ctx), "")
chk("y otra carta NO", not con_filtro(f_mismo, caam, ctx), caam.nombre)
# y el espejo es real: con Cain elegida, "distinto" rechaza Cain y "mismo" lo acepta
chk("los dos filtros son espejo, no el mismo", con_filtro(f_mismo, cain, ctx)
    and not con_filtro(f_distinto, cain, ctx), "se comportan igual")

dos = next((d for d in TODAS if d.nombre == "Dos de cada uno"), None)
if dos:
    chk("Dos de cada uno pide 'del mismo tipo'", "mismo tipo" in texto(dos), texto(dos)[:80])
    chk("y 'que no sea Talisman' (singular, no 'no sean'), asi que el filtro "
        "deberia llevar un no_tipo encima",
        "que no sea Talism" in texto(dos), texto(dos)[:80])
    combo = F.y(F.mismo_nombre_entre_ellas(), F.no_tipo("Talismán"))
    tal = por_tipo(CardType.TALISMAN)[0]
    ctx = F.Contexto(elegidas=[cai])
    chk("combinado: acepta otra copia de Cain", con_filtro(combo, cain, ctx), "")
    chk("combinado: rechaza un Talisman aunque 'mismo nombre' lo permitiria",
        not con_filtro(combo, tal, ctx), tal.nombre)

hdr("F11b  mismo_tipo_entre_ellas (#102, parte de prevencion)")
f_mt = F.mismo_tipo_entre_ellas()
arma_r = por_tipo(CardType.ARMA)[0]
chk("con un Aliado elegida, solo Aliados pasan", con_filtro(f_mt, cain, F.Contexto(elegidas=[cai])))
chk("un Arma NO", not con_filtro(f_mt, arma_r, F.Contexto(elegidas=[cai])), arma_r.nombre)
chk("con la lista vacia, cualquiera pasa", con_filtro(f_mt, arma_r, F.Contexto()), "")

hdr("F11c  distinto_tipo_de_las_elegidas (el ejemplo del DAR, Glosario 'Hasta')")
f_dt = F.distinto_tipo_de_las_elegidas()
oro_r = por_tipo(CardType.ORO)[0]
chk("con un Aliado elegida, un Oro si pasa", con_filtro(f_dt, oro_r, F.Contexto(elegidas=[cai])), "")
chk("otro Aliado no", not con_filtro(f_dt, cain, F.Contexto(elegidas=[cai])), "")

# ------------------------------------------------------------------
hdr("F11d  aliado_caballero_portador_libre (raza + cupo de Arma)")
f_cpl = F.filtro_por_nombre("aliado_caballero_portador_libre")
cab = next(d for d in por_tipo(CardType.ALIADO)
           if "caballero" in F.razas_de(d))
no_cab = next(d for d in por_tipo(CardType.ALIADO)
              if "caballero" not in F.razas_de(d))
chk("acepta un Aliado Caballero", con_filtro(f_cpl, cab), cab.nombre)
chk("rechaza un Aliado no Caballero", not con_filtro(f_cpl, no_cab),
    no_cab.nombre)
chk("rechaza un Arma",
    not con_filtro(f_cpl, por_tipo(CardType.ARMA)[0]), "")

hdr("F11e  aliado_dragon y aliado_dragon_coste_3_o_mas")
f_dr = F.filtro_por_nombre("aliado_dragon")
f_dr3 = F.filtro_por_nombre("aliado_dragon_coste_3_o_mas")
dragon = next(d for d in por_tipo(CardType.ALIADO)
              if "dragon" in F.razas_de(d))
no_dragon = next(d for d in por_tipo(CardType.ALIADO)
                 if "dragon" not in F.razas_de(d))
chk("acepta un Aliado Dragón", con_filtro(f_dr, dragon), dragon.nombre)
chk("rechaza un Aliado no Dragón", not con_filtro(f_dr, no_dragon),
    no_dragon.nombre)
dragon_caro = next(d for d in por_tipo(CardType.ALIADO)
                   if "dragon" in F.razas_de(d)
                   and type(d.coste_oro) is int and d.coste_oro >= 3)
chk("acepta un Dragón de coste 3 o más", con_filtro(f_dr3, dragon_caro),
    dragon_caro.nombre)
chk("rechaza un Dragón de coste menor",
    not con_filtro(f_dr3, next(d for d in por_tipo(CardType.ALIADO)
                               if "dragon" in F.razas_de(d)
                               and type(d.coste_oro) is int
                               and d.coste_oro < 3)), "")

# ------------------------------------------------------------------
hdr("F12  el contexto guarda CardDef, no uids (lo necesitan nombre y tipo)")
ctx = F.Contexto()
chk("elegidas empieza vacio", ctx.elegidas == [], str(ctx.elegidas))
ctx.elegidas.append(cai)
chk("se puede consultar el nombre de la elegida", ctx.elegidas[0].nombre == "Cain", "")
chk("y su tipo", ctx.elegidas[0].tipo is CardType.ALIADO, "")
chk("ya no existe 'ya_elegidas' con uids (se cambio por CardDef)",
    not hasattr(ctx, "ya_elegidas"), "quedo el campo viejo por ahi")

# ------------------------------------------------------------------
hdr("F13  aliado_puede_declarar_ataque distingue mareo sin Furia")
f_atk = F.filtro_por_nombre("aliado_puede_declarar_ataque")
m_f = construir_mazo(DB, seed=1)
g_f = Game([m_f, m_f], DB, seed=1)
g_f.state.turno = 2
aliado_sin_furia = next(
    d for d in por_tipo(CardType.ALIADO)
    if not any("furia" in str(p).lower() for p in (d.palabras_clave or ()))
    and "furia" not in texto(d).lower()
)
inst_f = CardInst(
    uid=g_f.state.nuevo_uid(), def_id=aliado_sin_furia.id,
    owner=0, controller=0, zona=Zone.LINEA_DEFENSA, turno_entrada_juego=1,
)
g_f.state.jugadores[0].linea_defensa.append(inst_f)
chk("acepta Aliado en Defensa de turno anterior",
    con_filtro(f_atk, aliado_sin_furia, F.Contexto(game=g_f, instancia=inst_f)),
    aliado_sin_furia.nombre)
inst_f.turno_entrada_juego = g_f.state.turno
chk("rechaza Aliado entrado este turno sin Furia",
    not con_filtro(f_atk, aliado_sin_furia, F.Contexto(game=g_f, instancia=inst_f)),
    aliado_sin_furia.nombre)

# ------------------------------------------------------------------
print("\n" + "=" * 70)
print(f"{TOTAL} aserciones, {len(FALLOS)} fallos")
if FALLOS:
    for f in FALLOS:
        print("  - " + f)
    sys.exit(1)
print("OK: el mini-lenguaje de filtros funciona sobre las cartas reales")
