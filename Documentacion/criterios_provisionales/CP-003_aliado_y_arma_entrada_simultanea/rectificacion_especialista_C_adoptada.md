# CP-003 — Rectificación del Especialista C adoptada por el usuario

Fecha: 2026-10-04. Estado: **criterio provisional final adoptado para el proyecto**; no ruling oficial específico. «Final» fija la decisión actual y no impide revisarla ante nueva evidencia normativa. La implementación y las regresiones se registran al final de este documento y en la matriz de corrección.

## Rectificación recibida

El Especialista C corrige su respuesta anterior de P + W: si nunca existió un Portador válido, el Arma no inicia el intento de portarse y permanece en su origen. El envío al Cementerio se aplica si el intento comenzó legalmente y después perdió al Portador válido. El usuario pidió registrar y adoptar esta rectificación como provisional final.

| Caso | Estado previo | Resultado adoptado |
| --- | --- | --- |
| A | W sola en Mano, sin Portador válido | W permanece en Mano; no inicia intento ni dispara entrada. |
| B | P y W en Mano, mismo lote y ningún otro Portador válido en juego | P entra en Defensa y W permanece en Mano, siempre que la instrucción admita resolución parcial, con o sin designación explícita `portador=P.uid`. P no puede habilitar retroactivamente a W en ese lote. |
| C | P ya era Portador válido y se inició legalmente el intento; P desaparece o pierde legalidad antes de completar la entrada | W va al Cementerio de su dueño; no entra ni dispara ETB. |

## Contrato operativo

1. **Validación previa al intento:** debe existir un Portador válido en el estado previo al lote. Un Aliado que todavía está en Mano no satisface esa condición. Si falta, no comienza el movimiento del Arma y esta permanece en su origen; indicar su UID como `portador` no cambia la legalidad ni transforma el caso en una pérdida posterior.
2. **Pérdida posterior:** si hubo un inicio legal con Portador válido y este pierde legalidad antes de completar la entrada, el Arma se envía al Cementerio de su dueño.
3. El caso B no convierte un lote simultáneo en una secuencia P y después W. La entrada posterior de P no habilita un segundo intento de W por la misma instrucción.
4. La resolución parcial indicada para B es una condición del ejemplo, no autorización universal para cualquier coste o instrucción indivisible. Los costes siguen exigiendo cumplimiento íntegro.
5. Esta rectificación no decide de nuevo CP-002 (dos Armas compitiendo por un cupo existente), ni equipara una referencia técnica obsoleta con pérdida reglamentaria de Portador.

## Fundamento y confiabilidad

El DAR local, Glosario Portar, exige Portador válido para intentar portar desde fuera del juego y contempla el envío al Cementerio cuando el Arma queda sin Portador. La distinción «nunca válido» frente a «válido y perdido» es la interpretación adoptada; el DAR no define formalmente esta frontera para P + W simultáneos.

Fuente aportada y consultada: [Aclaraciones oficiales de Imperio](https://blog.myl.cl/ultimas-aclaraciones-de-interacciones-para-el-formato-imperio/), consultada el 2026-10-04. Arturo Prat–SP considera ilegal un intercambio de Arma sin Portador válido. Argos deja en origen una carta cuyo coste adicional de entrada no puede pagarse. Don de Amma/Fuente de la Juventud deja en Castillo el Oro que no puede entrar por falta de pago adicional. Estos precedentes respaldan aspectos del razonamiento, **no resuelven expresamente P + W simultáneos ni prueban por sí solos todo el contrato**. Los precedentes Abu Simbel y Levisterio fueron invocados por C para pérdida posterior de Portador/capacidad; tampoco son un ruling exacto de C.

Procedencia: rectificación del **Especialista C**, transmitida y adoptada explícitamente por el usuario. Confianza: interpretación coherente con el criterio anterior y con apoyo oficial parcial; sin confirmación oficial del escenario exacto. No se asigna porcentaje de certeza.

## Historial y verificación

La respuesta anterior «P entra y W va al Cementerio» queda **sustituida**, conservada como antecedente en `caso.md`. Esta decisión resuelve la discrepancia documental CP-003. El motor se corrigió para que `portador=P.uid` no cree un Portador futuro y la regresión ampliada de P5-33 verifica el criterio; la evidencia está en la matriz de corrección.

## Implementación posterior

La regresión inicial de `test_12_aliado_y_arma_del_mismo_lote_no_crean_portador_futuro` falló en las cuatro variantes con Portador explícito (P0/P1, órdenes P,W y W,P): W iba al Cementerio. Tras retirar la clasificación `portador_futuro`, P entra y W permanece en Mano tanto con como sin designación. Se añadieron comprobaciones de ETB suspendido y de otra entrada legal independiente. Los resultados completos y su estado están en [matriz de corrección de etapa 5](matriz_correccion_etapa5.md). Esta verificación técnica no transforma el criterio provisional en ruling oficial ni cierra `poner_en_juego`.
