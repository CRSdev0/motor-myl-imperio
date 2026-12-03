# CP-058 — Una disparada nacida al pagar un coste se declara en el paso C, tras el pago completo (F3 / ECL-017 Q2)

Versión documental: **2026-10-12**. Procedencia: Especialista Claude ([ECL-017](../especialista_claude/ECL-017_disparadas_durante_efectos_y_costes.md), Q2, confianza **alta** en el momento y **media** en que «todas» incluya las nacidas del pago); decisión del usuario el 2026-10-12 ([F3_adopciones.md](../../jugabilidad/F3_adopciones.md), «Adopciones de ECL-017»). Interpretación de IA, no ruling oficial.

## Escenario

Una habilidad activada o disparada tiene un coste «Descarta una carta» (o cualquier otra acción de coste que haga nacer una disparada: Descartar con #009/#027 Satanás o #072 Remiel de observadoras, la salida de una carta que se Destruye o Destierra como coste, etc.). ¿Cuándo se declara la disparada de la observadora: en el momento del descarte, en mitad del pago, o después?

## DAR literal citado

- `07_habilidades.md:55-60` y `06_jugar_cartas.md:13-25`: «B. Pagar los posibles costes…»; «C. Se disparan y resuelven todas las habilidades disparadas del jugador activo… Luego… del jugador oponente». El orden A-E es literal: el paso C llega después de pagar B y antes del Paso D y del efecto.
- `07_habilidades.md:9`: los costes se cumplen «en su totalidad»; no hay paso de disparo dentro de B.

Lo que el DAR no dice expresamente es que el paso C («todas») incluya las disparadas nacidas del propio pago: es la inferencia directa del Especialista (de ahí que sea un criterio y no DAR literal).

## Decisión adoptada

Las disparadas que nacen al pagar un coste se declaran en el paso C de esa jugada o habilidad, tras el pago completo (paso B), en el mismo bloque APNAP que las disparadas por uso, con un Paso D por disparada y antes del Paso D y del efecto de la habilidad que pagó. Nunca en mitad del pago. Un fallo posterior no devuelve el coste.

## Contrato técnico

- Mientras se paga el coste (`Game._pago_con_paso_c`, que envuelve a `pagar_accion` en la activación genérica de `_activar_habilidad_en_marco` y en el Paso B de una disparada con coste, `_aplicar_pago_coste_disparador`) las observadoras de `descarte` (`disparar_descarte`, `origen="coste"`) y las salidas (`disparar_salidas_lote`) ya capturadas **no se despachan**: se guardan como pasos de despacho (`descarte_despachar_diferido`, `salidas_despachar_diferidas`). La validación previa al pago y el cobro no cambian (invariantes de costes de AGENTS.md §2): la consulta `puede_pagar_accion` sigue siendo pura y un rechazo previo no deja nada en cola.
- Completo el pago, `Game._despachar_paso_c` los despacha por el coordinador APNAP común (activo primero, ORDEN si un jugador tiene dos o más, un Paso D por disparada). En la activada, tras registrar `habilidad_activada` (paso C) y antes de su Paso D; si el despacho abre elecciones, la habilidad se reanuda con el paso `habilidad_activada_paso_c_continuar` (Paso D y Paso E). En la disparada con coste, el despacho ocurre al terminar el paso `pagar_coste_disparador`, antes de su Paso D.
- Cobertura ampliada (2026-10-12): también los costes de **Subir** y **Poner en Castillo** de una activada envuelven su pago en `_pago_con_paso_c`; sus salidas se declaran en el paso C tras `habilidad_activada`. Un fallo (error, aborto, derrota) del despacho conserva el coste, cierra su registro `coste_*_resolucion` con `pagado_fallido`/`pagado_abortado`/`pagado_derrota` y corta el efecto; si el despacho abre elecciones, el fallo tardío se cierra igual (`registrar_coste_subir_interrumpido`). Los demás usos de `pagar_accion` solo cobran Oro (coste adicional de Buscar) y no hacen nacer disparadas; el límite de Mano sigue inmediato.
- Las jugadas de cartas (Paso B de `_jugar_carta`) solo pagan Oro o un coste alternativo cuya acción hoy no hace nacer disparadas (Azazel #133: Botar). Un coste alternativo de Descartar (sin carta conectada) se despacharía al momento: DUDA anotada en [F3_ecl017.md](../../jugabilidad/F3_ecl017.md).
- «Descartado por un Aliado» y el coste: resuelto por ECL-018 / [CP-059](../CP-059_descartado_por_un_aliado_incluye_el_coste/caso.md).

## Emisor y audiencia

`Game._avisar_cp058`, desde `Game._despachar_paso_c`, al despachar efectivamente (con al menos un observador que va a disparar) las disparadas nacidas del pago. Escenario `DISPARADA-NACIDA-DEL-PAGO-SE-DECLARA-EN-EL-PASO-C`; `destinatarios=()`, `solo_auditoria=True`; una vez por paso C despachado. No se emite desde consultas (`acciones_legales`, `puede_pagar_accion`), sin observadores, con un descarte hecho como efecto ni en el límite de Mano.

## Pruebas

`tests/test_ecl017.py`, clase `Q2PasoCTrasElPago`: la observadora se declara tras el pago completo y antes del efecto de la habilidad (casos 5 a 7 del dictamen), APNAP con ambos jugadores, una sola ORDEN para el descarte de dos cartas, el coste de una disparada, una vez por aplicación efectiva, ninguna con Descartar como efecto, un pago rechazado no deja nada diferido y las consultas con el paso C pendiente son puras.
