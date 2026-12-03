# CP-059 — «Descartado por un Aliado» incluye el coste de una habilidad o jugada de un Aliado (F3 / ECL-018 R1)

Versión documental: **2026-10-12**. Procedencia: Especialista Claude ([ECL-018](../especialista_claude/ECL-018_descartado_por_un_aliado.md), confianza **media**; baja en el coste impreso al jugar el Aliado y en los costes impuestos por otra carta); decisiones del usuario P1 y P2 el 2026-10-12 ([F3_adopciones.md](../../jugabilidad/F3_adopciones.md), «Adopciones de ECL-018»). Interpretación de IA, no ruling oficial.

## Escenario

#009/#027 Satanás: «Cuando sea Descartado por un Aliado, cada jugador Bota tres cartas». ¿Cuenta el descarte pagado como **coste** de la habilidad de un Aliado (p. ej. #008 Lucifer, #246 Arcanistas) o como coste impreso al jugar el propio Aliado (#068 Baphomet)? El texto no dice «por efecto de un Aliado».

## DAR literal citado

- `07_habilidades.md:3-10` y `:55,65`: la habilidad se compone de Condición, Coste y Efecto, y se considera «siendo utilizada» de A a E; el coste se paga en el paso B.
- `08_glosario.md:222-224`: Efecto es «la acción producida por una habilidad resuelta o un Talismán resuelto».
- `08_glosario.md:160-164` (Coste Adicional) y `:133-134` (controlador de un efecto).

El DAR no define «por un Aliado» ni la «fuente» de un descarte pagado como coste: es criterio aportado.

## Decisión adoptada

R1: «[acción] por un X», sin la palabra «efecto», se cumple si la acción la produce el coste (paso B) o el efecto (paso E) de una habilidad de una carta de tipo X, o el coste impreso al jugar esa carta X (P2, usuario). R2: «por efecto(s) de X» cubre solo el efecto. R3: las acciones de regla no tienen fuente. P1 (usuario): un coste adicional impuesto por otra carta sobre la acción de un Aliado tiene como fuente al Aliado. No cuentan los costes de Oros y Armas (aunque los porte un Aliado) ni los efectos de Talismanes.

## Contrato técnico

- La fuente del descarte pagado es la carta cuya habilidad o jugada se paga (`pagar_accion(..., fuente=carta)`): `_activar_habilidad_en_marco`, el Paso B de una disparada con coste y el coste alternativo de `_cobrar_jugada_sin_coste` (la carta que se juega).
- El tipo de la fuente se fija en `Game.descartar_varias` con `GameState.tipo_efectivo(fuente)` (conversión vigente; el impreso fuera de juego), no con el tipo impreso. `requiere_fuente_tipo` se compara con ese tipo; el exceso de Mano y la fuente nula nunca coinciden.
- Hoy el motor no modela costes **no Oro** impuestos por otra carta (#254/#292, #045): no hay camino que ejercitar; cuando existan deberán pagarse con `fuente=` la carta cuya acción se paga (P1).

## Emisor y audiencia

`Game._avisar_cp059`, desde el despacho de la tarea de descarte (`_continuar_disparadores_entrada`), justo tras registrar la cabecera `descarte_dispara`, solo cuando el descarte tiene `origen="coste"` y el observador declara `requiere_fuente_tipo`. Escenario `DESCARTADO-POR-UN-ALIADO-INCLUYE-EL-COSTE`; `destinatarios=()`, `solo_auditoria=True`; una vez por observadora que dispara por esa causa. No se emite desde consultas, con un efecto como causa, en el exceso de Mano, ni cuando el tipo de la fuente no coincide.

## Pruebas

`tests/test_ecl018.py` (casos 1 a 8 del dictamen, más Arcanistas real, el coste impreso de un Talismán, Oro convertido en Aliado y Aliado convertido en Oro).
