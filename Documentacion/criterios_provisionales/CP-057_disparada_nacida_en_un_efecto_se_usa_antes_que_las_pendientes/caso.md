# CP-057 — Una disparada nacida durante un efecto se usa antes que las pendientes del bloque (F3 / ECL-016 Q2)

Versión documental: **2026-10-12** (contrato técnico revisado; decisión original 2026-10-11). Procedencia: Especialista Claude ([ECL-016](../especialista_claude/ECL-016_salida_en_combate.md), Q2, confianza **media**: es inferencia desde el Anexo 2; y [ECL-017](../especialista_claude/ECL-017_disparadas_durante_efectos_y_costes.md), Q1, confianza **media-alta**, que precisa qué es «ese efecto»); decisiones del usuario el 2026-10-11 y el 2026-10-12 ([F3_adopciones.md](../../jugabilidad/F3_adopciones.md), «Adopciones de ECL-016» y «Adopciones de ECL-017»). Interpretación de IA, no ruling oficial.

## Escenario

Dentro de un bloque APNAP de disparadas hay tareas pendientes (p. ej. la salida de A y la salida de B). Al resolverse el efecto de A, este destruye una carta Z que tiene su propia salida: Z nace durante el efecto de A. ¿Cuándo se declara y se usa Z respecto de B, que ya estaba pendiente?

## DAR literal citado

- `08_glosario.md:572-577` y `:599` (Anexo 2): una disparada nacida mientras se resuelve un efecto se dispara «Finalmente», cuando ese efecto termina de resolverse (ejemplo Bifrost / Seiryu).
- `07_habilidades.md:66-71`: las disparadas simultáneas forman un bloque APNAP.

El DAR no dice expresamente cómo se ordena una disparada nacida en el efecto de otra frente a las que ya estaban pendientes de un bloque anterior: es la inferencia del Especialista.

## Decisión adoptada

Fuera del combate, una disparada que nace durante un efecto se declara al terminar **el efecto completo más externo** (todo el Paso E de la carta o habilidad, con sus pasos y el cierre del Talismán; nunca al terminar el verbo ni entre una carta y otra del mismo efecto, ECL-017 Q1) y se usa **antes** que las disparadas que ya estaban pendientes del bloque. En el ejemplo: A (entera), luego Z, luego B. «Destruye X y luego roba 2»: primero se roba y después se declara la salida de X.

## Contrato técnico

- **Procedencia ECL-017 Q1 (revisa el contrato de 2026-10-11, que entendía «efecto» como el verbo).** Una salida (o un descarte hecho por un efecto, o el ETB de una carta jugada dentro de un efecto) que nace mientras hay un contenedor de efecto en resolución **no se despacha al terminar el verbo**: `Game.disparar_salidas_lote` (y `disparar_descarte` con `origen != "coste"`/`"exceso_mano"`, y `_registrar_y_disparar_etb_lote` con `diferible`) guardan un paso de despacho (`salidas_despachar_diferidas`, `descarte_despachar_diferido`, `etb_despachar_diferido`) en el estado del contenedor más externo, el mismo mecanismo que el ETB diferido de Mostrar/Buscar (`_alcance_mostrar_diferido`, CP-037/CP-038). Al cerrar el contenedor (`_finalizar_contenedor_mostrar`, o el paso `mostrar_despachar_capturadas` si el efecto quedó suspendido) se despachan: fin de programa y Talismán ya en el Cementerio. Las salidas y los ETB (`poner_en_juego`, `poner_en_oro_pagado`, ETB de una jugada anidada) nacidos en el mismo efecto forman un único bloque APNAP (`nacidas_despachar_diferidas`, `Game._despachar_nacidas`). CP-057 se emite también para la observadora de descarte nacida del efecto de otra disparada (ECL-017 duda 4); no se emite para un Talismán ni para el coste. La derrota corta el despacho.
- Cada disparada se ejecuta en su propio contenedor (el de su `aplicar_programa`): lo nacido en el efecto de A espera a que termine A entero, y se usa antes que la siguiente tarea pendiente del bloque. Si A queda suspendido (ventana de respuesta, elección), `_encadenar_restante` coloca el corte (`_cortar_diferidas_del_efecto`) antes de los pasos exteriores que la coordinación le encadena, de modo que el despacho de lo nacido sigue yendo antes que el resto del bloque; como red de seguridad, `Game._resolver_eleccion` despacha lo que quede diferido si ya no hay elecciones.
- Sin contenedor en resolución (llamada directa a `destruir_varias`, límite de Mano, etc.) se despacha al momento, como antes.
- Dentro del combate no aplica: las disparadas nacidas en C4.c se declaran todas en C4.d (ECL-016 Q1, DAR literal `05_fases.md:99-106`, sin CP; `disparar_salidas_lote(..., diferible=False)` desde el cierre del lote del combate).
- Las disparadas nacidas al pagar un coste siguen otra regla: se declaran en el paso C ([CP-058](../CP-058_disparada_nacida_del_pago_se_declara_en_el_paso_c/caso.md)).

## Emisor y audiencia

`Game._avisar_cp057`, desde `Game.disparar_salidas_lote`, al despachar efectivamente un lote de salidas con tareas que nació mientras otra disparada ejecutaba su efecto (`_disparadas_en_linea` o un Paso E abierto: `_paso_e_disparada_en_curso`, de `disparada_paso_e` a `disparada_fin`; la condición se anota al diferir el lote y se aplica al despacharlo). Escenario `DISPARADA-NACIDA-EN-UN-EFECTO-SE-USA-ANTES-QUE-LAS-PENDIENTES`; `destinatarios=()`, `solo_auditoria=True`; una vez por lote despachado. No se emite en el combate (C4.d), con salidas sin tareas ni desde consultas (`acciones_legales`).

## Pruebas

`tests/test_ecl016.py`, clase `Q2DisparadaNacidaEnUnEfecto`: la nacida se usa antes que la pendiente del bloque (con ventana y sin ella), un aviso por aplicación efectiva, ninguno sin disparada anidada y ninguno desde consultas. `tests/test_ecl017.py`, clase `Q1HastaElFinalDelEfecto`: casos 1 a 4 del dictamen (Talismán «destruye y luego roba», dos salidas en un bloque tras el cierre del Talismán, A entero y luego la nacida y luego B, ETB de la jugada anidada), la salida de un verbo suelto sigue siendo inmediata, un aviso por aplicación efectiva y consultas puras.
