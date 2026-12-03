# F3 etapa 8C-2 — #278/#295, #136, #228 y #192

Fecha: 2026-10-23. Criterio: [ECL-009](../criterios_provisionales/especialista_claude/ECL-009_exhumar_sin_coste_prevenir.md) D8 (punto 6), D9, D10 y [ECL-005](../criterios_provisionales/especialista_claude/ECL-005_anular.md) Q5/Q13, con su adopción en [F3_adopciones](F3_adopciones.md). Continúa [F3_etapa_8C1](F3_etapa_8C1.md). CP-084, CP-085, CP-086 y CP-087. Fragmento nuevo `datos/programas/F3_prevenir_8c2.json` (#192 va como `extensiones` de la entrada de `A4_destierro.json`; #295 la genera `generar_reimpresiones.py`).

## Alcance implementado

- **Buscar convertido (CP-087).** `buscar(destino="oro_pagado", convertir={"a": "oro", "sin_habilidad": true})`: la carta entra ya convertida (sin ETB propio; los observadores la ven como Oro). `Contexto.convertir_al_entrar` viaja por las continuaciones. `mano_de_su_dueno` («ponlo en la mano de su dueño»).
- **`no_desterrable_en: ["cementerio"]`** (`Game.no_desterrable_en_su_zona`, vía `_estado_destierro`: efectos y costes; el silencio la suprime).
- **Historial mínimo de ataques**: `PlayerState.ataco_este_turno`/`ataco_turno_anterior` (se desplazan en `registrar_inicio_turno_oro_virtual`), condición `ataco_turno_anterior`.
- **`inmunidades_condicionales`** fijadas en el Paso A (CP-086, `Game.inmunidades_condicionales_de`).
- **Verbo `barajar_todas`** + filtro `convertida_no_oro` (con candidatas ciertas en `acciones_previstas`; sin candidatas resolvería un 0 %: no se puede jugar).
- **Prevenir anular/cancelar (CP-084)**: eventos `anular`/`cancelar`, `Game._objetos_anular_cancelar_previstos`, `_prevencion_de_evento`; la parte «Anula/Cancela» prevenida falla (`motivo: prevenida`).
- **Escudo diferido (CP-085)**: verbo `prevenir_proximo_dano`, `PlayerState.escudos_dano`, `GameState._consumir_escudo_dano` (Botar de un efecto y daño de combate; no es una respuesta).
- **Talismán «Elige N»**: `resolucion_talisman.elige` + modos sin `respuesta` (campo `grupo`); la combinación `a+b` se elige en el Paso A.
- `_preparar_etb_lote` lee el tipo efectivo (salvo el Talismán convertido al resolver, CP-077, que conserva el de origen).

## Cartas

| Carta | Estado |
|---|---|
| #278 / #295 Duelo Espacial | **completas** (buscar y poner como Oro sin habilidad; no puede ser prevenido; en el Cementerio no desterrable y activada de Robar en tu Vigilia, una vez por turno) |
| #136 Fin de Travesía | **completa** |
| #192 Amanecer Oscuro | **completa** (modos: daño, buscar a mano / a Destierro de su dueño, barajar) |
| #228 Serafín | **parcial**: segunda frase hecha; falta «nombra una carta…» (D.NOMBRAR, oleada 3) |

## Pruebas

`tests/test_prevenir_8c2.py` (82, motor) y `tests/test_cartas_F3_prevenir_8c2.py` (79: `test_c278_*`, `test_c295_*`, `test_c136_*`, `test_c228_*`, `test_c192_*`). Adaptados: `tests/test_programas.py` (#278, #295, #136, #192 completas), `tests/test_cartas_A4.py` (#192 ya es jugable). Registradas en `tests/run_all.py`.

**Roja primero** (medida contra una copia de `HEAD` con las pruebas y el fragmento nuevos): `test_prevenir_8c2` 63 de 82 en rojo (7 fallos, 56 errores) y `test_cartas_F3_prevenir_8c2` 55 de 79 en rojo (3 fallos, 52 errores); el resto comprueba pureza o ausencia de oferta.

## Resultados

Ver el reporte final de la sesión (run_all, test_costes, unittest de criterios, validador y `--self-test` con 144 filas y 124 enlaces, py_compile, auditor, reimpresiones y métricas). Primera pasada completa: 150/151 (falló `ecl023` por mi lectura del tipo efectivo en `_preparar_etb_lote`; corregido y repetida la verificación). Huellas de referencia sin regenerar.

## DUDAS (conservador aplicado)

1. **#136 «atacaste»**: se aplica «declaró al menos un Aliado atacante» en su turno propio anterior (no que el ataque llegue a resolverse ni que haya sido bloqueado).
2. **#136 sin cartas convertidas** no es jugable (resolvería un 0 %).
3. **#192 duración del escudo**: el texto no la fija; hasta usarse. Un Botar de un efecto o una asignación de combate cuentan como un daño; los costes de Botar no.
4. **#192 «mano o Destierro, de su dueño»**: el destino se elige en el Paso A junto con el modo (más restrictivo que elegirlo al resolver) y es el de su dueño: buscar en el Castillo rival y pedir la mano da la carta al rival (lectura literal).
5. **#192 «Elige dos»**: solo se ofrecen modos con candidatas y efecto; si no hay dos modos distintos aplicables no se puede jugar; con una sola combinación no se pregunta.
6. **#192 «Baraja una carta de coste 2 o menos»**: carta en juego de cualquier controlador (carta sin zona = en juego), objetivo en el Paso A, un Oro no cuenta.
7. **#228**: objeto = la carta de la jugada/habilidad, de cualquier controlador y zona; origen cualquiera (también un anulador propio); las partes del anulador ligadas a la anulación no se tratan distinto (ECL-005 Q13.2 las omitiría).
8. **#278/#295 (CP-087, pendiente del Especialista)**: entra ya convertida y sin ETB propio; «En tu Cementerio» = en el Cementerio de su dueño; el límite de una vez por turno es por copia; la habilidad del Cementerio es prevenible (D10.3).
