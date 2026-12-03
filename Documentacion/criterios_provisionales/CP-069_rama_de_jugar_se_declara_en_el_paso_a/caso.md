# CP-069 — La rama «de tu mano o de un Cementerio» se declara en el Paso A, F3 ECL-021

Versión documental: **2026-10-12**. Procedencia: Especialista Claude (ECL-021, rama mixta (baja)); decidido por el usuario (2026-10-12) ([ECL-021](../especialista_claude/ECL-021_jugar_sin_coste.md)); adoptado el 2026-10-12 ([F3_adopciones.md](../../jugabilidad/F3_adopciones.md)). Criterio aportado por el usuario; interpretación de IA, no ruling oficial.

## Escenario

#247 Nefandos: «puedes jugar un Aliado de coste 2 o menos desde tu mano o Cementerio sin pagar su coste». ¿Dónde se decide la rama?

## DAR literal citado

- `07_habilidades.md:50-53`: modos y objetivos se eligen en el Paso A.
- `08_glosario.md:377-386`: lo elegido entre opciones es Objetivo.

## Decisión adoptada

La rama (Mano o Cementerio) se declara en el Paso A junto con su objetivo si es Cementerio. Una rama sin candidata jugable en el Cementerio no se ofrece (umbral del 0 %).

## Contrato técnico

- Activadas: `opciones` con una opción por origen. Disparadas: `modos_declaracion` con un modo por origen (`jugar` con `origen: mano`, o `carta: {ref}` con ranura `jugable`).
- #001/#015/#028 no se conectan: falta «reduciendo su coste en un Oro» en el verbo `jugar`.

## Emisor y audiencia

`efectos.avisar_rama_jugar`: al activar una activada con `rama_jugar` (Paso A) o al aplicar el modo elegido de una disparada con al menos dos modos que juegan. Escenario `RAMA-DE-JUGAR-SE-DECLARA-EN-EL-PASO-A`; `destinatarios=()`, `solo_auditoria=True`. Una vez por aplicación efectiva.

## Pruebas

tests.test_ecl021; tests.test_cartas_F3_jugar. Registro: [F3_ecl021.md](../../jugabilidad/F3_ecl021.md).

## Revisión menor (2026-11-01, ECL-028 S2; #259 Golpe Solar)

La regla «una rama sin candidata jugable en el Cementerio no se ofrece» se aplica también a los modos de un Talismán «Elige uno» (Golpe Solar, `elige: 1`): el modo cuya ranura obligatoria es de una zona fuera del juego solo se ofrece si hay al menos una candidata que cumpla la cota del Paso A (`Game._modo_con_candidata_fuera_del_juego`, en `_combos_modos_talisman`); con candidata el objetivo es obligatorio. El modo Mano siempre se ofrece; si solo queda uno, no se pregunta. Sin aviso nuevo. Pruebas: `tests/test_ecl028.py::S2GolpeSolar`.
