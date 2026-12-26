"""Datos impresos y enlaces públicos que ya se ven sobre la mesa."""
from myl.engine.cards import CardType, Zone, HABILIDAD_SIN, conversion_de, estado_temporal
from myl.engine.continuas import keywords_con_auras
from myl.engine.keywords import NOMBRE_FLAG, KW_FURIA, KW_IMBLOQUEABLE, KW_INDESTRUCTIBLE, KW_INDESTERRABLE
# Solo estas propiedades físicas de combate se calculan como vigentes en LAB.
_VISIBLES=KW_FURIA|KW_IMBLOQUEABLE|KW_INDESTRUCTIBLE|KW_INDESTERRABLE
def _palabras(bits):
    return [n for f,n in NOMBRE_FLAG.items() if bits & f]
def anotar_mesa_por_asiento(g,v):
    piezas={}
    for jugador in v.documento["jugadores"]:
        for ficha in (*jugador.get("mano",()),*jugador["mesa_y_zonas"]):
            uid=v.por_ref[ficha["ref"]]
            c=g._buscar_instancia(uid)
            if c is None or c.def_id<0:continue
            d=g.db.get(c.def_id)
            if d is None:continue
            impresas=_palabras(d.texto_flags)
            if impresas:ficha["palabras_clave_impresas"]=impresas
            if c.zona.en_juego:
                piezas[uid]=(c,ficha)
    for uid,(c,f) in piezas.items():
        if c.zona in (Zone.LINEA_DEFENSA,Zone.LINEA_ATAQUE) and g.state.tipo_efectivo(c) is CardType.ALIADO:
            f["palabras_de_combate_vigentes"]=_palabras(keywords_con_auras(g,c,registrar=False)&_VISIBLES)
            # Dos hechos de mesa vigentes en esta copia. No describen su
            # origen, plazo ni otras condiciones que puedan depender de ocultas.
            estados=[]
            conv=conversion_de(c)
            if conv is not None and conv.habilidad == HABILIDAD_SIN:
                estados.append("sin_habilidad_por_conversion")
            if estado_temporal(c,"no_bloquea"):
                estados.append("no_puede_bloquear_por_estado")
            if estados:
                f["estados_publicos_vigentes"]=estados
        if c.zona in (Zone.RESERVA_ORO,Zone.ORO_PAGADO) and g.state.tipo_efectivo(c) is CardType.ORO:
            # Conversión ya resuelta de una copia pública, no una inferencia
            # a partir de Mano, Castillo, ni del origen interno del efecto.
            conv=conversion_de(c)
            if conv is not None and conv.habilidad == HABILIDAD_SIN:
                f["estados_publicos_vigentes"]=["sin_habilidad_por_conversion"]
        if c.zona is not Zone.LINEA_APOYO or g.state.tipo_efectivo(c) is not CardType.ARMA:
            continue
        p=g._portador_de_arma(c)
        if p not in piezas:continue
        aliado,otra=piezas[p]
        if aliado.zona not in (Zone.LINEA_DEFENSA,Zone.LINEA_ATAQUE):continue
        assert f is not otra
        f["portador"]=otra["ref"]
        otra.setdefault("armas",[]).append(f["ref"])
