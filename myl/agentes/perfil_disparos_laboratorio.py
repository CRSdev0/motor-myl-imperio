"""Declarar un ETB propio singular; solo identidad y efecto publicos auditados."""
from myl.engine.actions import Action, ActionType as A
from myl.engine.cards import Zone
from .perfil_sombra import impresion

# Descripciones fijas y verificadas; no usar candidatas_etiquetas,
# que es una interfaz de humano local con UIDs/identidades del motor.
_ETB = {
    (("dracula","1073"),"etb:lucy_convierte_sombra_y_controla"):
        "Puedes convertir una carta en juego de coste 1 o menos en un Aliado Sombra de Fuerza 0 y sin habilidad, y ganar su control.",
    (("ayd_vigilantes","90"),"etb:juan_desterrar_para_convertir"):
        "Puedes Desterrar una carta de tu Mano para convertir un Oro o carta de coste 2 o menos en el mismo tipo sin habilidad y Robar una carta.",
    (("titanes","4067"),"etb:xv_zeus_buscar_aliado_y_totem"):
        "Puedes Buscar un Aliado y un Totem en tu Castillo y ponerlos en tu Mano.",
    (("titanes","4075"),"etb:agentes_killbird_busca_aliado_y_talisman"):
        "Puedes Buscar un Aliado y un Talisman de coste 2 o mas en tu Castillo y ponerlos en tu Mano.",
    (("ayd_vigilantes","131"),"etb:lamec_cada_jugador_destierra_dos"):
        "Puedes hacer que cada jugador Destierre dos cartas de su Mano.",
    (("dracula","1091"),"etb:el_dracul_mostrar_oro_y_aliado"):
        "Puedes Mostrar hasta ver un Oro y un Aliado. Ponlos en tu Mano; Baraja el resto.",
}
_DANO = {
    (("titanes","4038"),"dc:daikaiju_renacido_barajar_o_buscar"):
        "Puedes Barajar una carta de coste 2 o menos en juego o Buscar un Aliado en tu Castillo y ponerlo en tu Mano.",
}

def disparo_opcional_propio(g,j,vista,acciones):
    if not g.elecciones:
        return None
    p=g.elecciones[0]
    if (p.jugador != j or p.parametro != "declaracion_disparadores"
            or p.tipo.value != "cartas" or p.minimo != 0 or p.maximo != 1
            or p.eleccion_uids or p.jugador_programa != j):
        return None
    testigo=p.declaracion_etb_propio
    tabla,tipo=_ETB,"disparo_opcional_al_entrar"
    if testigo is None and p.clave==f"dano_combate:declarar_entrada:P{j}":
        testigo=p.declaracion_dano_propio
        tabla,tipo=_DANO,"disparo_opcional_al_hacer_dano"
    if not isinstance(testigo,tuple) or len(testigo)!=4:
        return None
    token,uid,copia,regla=testigo
    if p.candidatos!=(token,) or type(token) is not int or token>=0 or copia is None:
        return None
    c=g._buscar_instancia(uid)
    if (c is None or c.zona not in (Zone.LINEA_DEFENSA,Zone.LINEA_ATAQUE)
            or c.jugador_de_juego!=j or c.identidad_copia!=copia
            or uid not in vista.por_uid):
        return None
    texto=tabla.get((impresion(g,c),regla))
    if tabla is _DANO and c.zona is not Zone.LINEA_ATAQUE:
        return None
    if texto is None:
        return None
    si,no=Action.elegir_cartas((token,)),Action.elegir_cartas(())
    if len(acciones)!=2 or any(a.tipo is not A.ELEGIR_CARTAS for a in acciones):
        return None
    if si not in acciones or no not in acciones:
        return None
    ref=vista.por_uid[uid]
    ctx={"tipo":tipo,"fuente":ref,
         "efecto":texto,"momento":"antes_de_objetivos_y_costes"}
    forzar = "declarar_disparo_opcional"
    return ctx,[
        (si,{"tipo":forzar,"carta":ref,"modo":"aceptar"}),
        (no,{"tipo":forzar,"carta":ref,"modo":"declinar"}),
    ]
