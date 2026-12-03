# F3 etapa 5: jugar sin coste generalizado

Fecha: 2026-10-12. Plan: [F3_plan.md](F3_plan.md) (diseño «jugar sin coste» y etapa 5). Adopciones que mandan: ECL-009 D7 ([F3_adopciones](F3_adopciones.md)) y ECL-010 ([F4_adopciones](F4_adopciones.md)). Criterios aplicados en resolución efectiva: **CP-066** y **CP-067** (ECL-009 D7.4 y D7.2).

## Alcance

El verbo `jugar` pasa a ser propio (antes solo existía «Buscar y jugar»). Se generaliza la jugada «sin pagar su coste» y se completan las cartas que la observan. Criterio de cierre del plan: #116, #174 y #208 conviven con la consulta pura (`acciones_legales`, `puede_pagar_accion`) sin mutar estado, log ni RNG; probado en `tests/test_jugar_verbo.py` y `tests/test_jugar_sin_coste.py`.

## Cambios en el motor

- **Verbo `jugar`** (`efectos.jugar`, registrado en `EFECTOS`). Parámetros: `origen` (`mano`, `cementerio`, `destierro`, `cementerio_rival`, `destierro_rival`, `cementerios`, o lista), `filtro`, `sin_coste` («sin pagar su coste»; se pagan los costes adicionales), `opcional` («puedes»: admite elegir cero), `carta: "fuente"` y `portador`.
  - El jugador elige entre las candidatas que **puede jugar ahora** y la carta entra por la ruta común (`_jugar_carta`: Paso A a E, Paso D incluido, Armas con portador). Con una sola candidata y sin `opcional` no se pregunta.
  - Es una elección de efecto en el Paso E y no un objetivo del Paso A (DUDA 1).
  - Si el estado cambió entre la elección y la jugada, no se cobra nada y queda `jugar_no_realizada` en el log privado.
- **Consultas puras**: `Game.puede_jugar_por_efecto`, `Game.jugables_por_efecto` y `Game.puede_sin_coste_alternativo`.
- **Azazel como acción**: `acciones_legales` ofrece `Action.jugar(uid, sin_coste=True)` si el coste alternativo es pagable y legal (sin veto de #174, con cupo de #116 y recargo de #208). `Action.key()` incluye ahora `sin_coste`: antes `jugar(uid)` y `jugar(uid, sin_coste=True)` eran la misma acción para la deduplicación y la igualdad.
- **`MarcoJugada.sin_pagar_coste`** vale `True` también con el coste alternativo (CP-066). Era `False` y #211/#272 no habrían visto a Azazel.
- **Prevalidación**: la jugada por coste alternativo comprueba veto de #174 y cupo de #116 **antes de declarar** (antes lo hacía en el Paso B, con la carta ya declarada y contada para «un Azazel por turno»).
- **Recargo B2 de #208**: `coste_adicional_total(..., sin_pagar_coste=)`; el modificador de coste admite `jugada: "sin_pagar_coste"` y `zonas` de la fuente.
- **Disparada de #116**: `jugador_que_juega: "rival"` («cuando tu oponente juegue…»; antes saltaba también con las jugadas gratis propias). Una jugada por `Action.jugar(sin_coste=True)` suspende la jugada ante la declaración opcional del Paso C (antes la carta entraba y el ETB se capturaba con la declaración aún abierta).
- **Respuesta `sin_pagar_coste`** en activadas y Talismanes de respuesta `anular` (#211).
- **Activadas desde fuera del juego con coste de acción** (#094): la consulta usaba `inst.controller` (siempre `None` en el Cementerio); ahora el titular.

## Cartas conectadas (`datos/programas/F3_jugar.json`)

| Carta | Estado | Notas |
|---|---|---|
| #133 Azazel | completa | coste alternativo, límite «un Azazel por turno» (`jugar_por_turno`) y ETB |
| #116 Tablas del Juramento | completa | disparada opcional (solo jugadas del rival) y las dos restricciones |
| #208 Camino del Inca | completa | una copia; recargo de 1 Oro a toda jugada sin pagar su coste, para cada jugador, mientras esté en la Reserva |
| #211 Santa Diestra | completa | activada de respuesta; coste: Desterrar este Oro |
| #094 Juramento | completa | ver DUDA 2 |
| #247 Nefandos | parcial | solo el ETB; faltan las dos continuas (no Desterrados; daño al Destierro) |
| #245 Custodios | parcial | solo el ETB; falta Prevenir (etapa 8) |
| #174 Mar de Azufre | completa (`F3_jugar.json`, extensión de `base.json`) | sus tres prohibiciones y la inmunidad paraguas; desde 2026-11-04 añade `momentos_jugar: ["cualquier_fase"]` y la protección frente a anular/cancelar/perder habilidad de una fuente en juego. Suite `test_mar_de_azufre.py`; AMB-137/AMB-138 |

## Pendiente (no cabe en esta etapa)

- **#095 Orden Restaurado**: «Ese Aliado no puede ser Anulado y entra con Furia» exige que `buscar` con destino `jugar` acepte `inmunidades_fijadas` y una palabra clave de entrada; además la activada desde el Cementerio.
- **#105 Conocimiento Prohibido**: buscar dos Talismanes, jugar uno y Desterrar el otro (elección entre cartas buscadas).
- **#177 Lahmu Inmortal**: la disparada «cuando un Aliado entre en juego desde tu Cementerio» necesita el origen de la entrada como condición; además «hace daño de combate».
- **#272/#290 Sacrificio Solar**: «Anula o cancela» (dos categorías) y «jugada sin pagar su coste este turno» sobre una carta ya jugada antes en el turno.
- **#276/#291 Colapso Global** (E.COLAPSO) y **E.ALTAR / E.ESCRITURA / E.JUGAR2**: dependen de Prevenir, de cartas mostradas dinámicas y de filtros de coste sustituidos; siguen para F4/etapa 8.
- `jugar` desde cartas **mostradas** no está: ninguna carta conectada lo usa todavía.

## Criterios aplicados

- **CP-066** (ECL-009 D7.4): el coste alternativo de Azazel es una jugada sin pagar su coste. Emitido en `_jugar_carta`.
- **CP-067** (ECL-009 D7.2): jugar desde el Cementerio por un efecto no es Exhumar. Emitido en el verbo `jugar` si la carta tiene Exhumar.
- Sin CP: el recargo de #208 afecta a «cada jugador» por el Glosario (`08_glosario.md:230-232`, mismo criterio ya adoptado para #174 y #116).

## Pruebas

- `tests/test_jugar_verbo.py` (24): verbo, pureza, marco, recargo, Azazel en `acciones_legales`, CP-067.
- `tests/test_cartas_F3_jugar.py` (39): un test por cláusula de #133, #116, #208, #211, #094, #247 y #245.
- Ajustes de fixtures por contrato nuevo (no por retirar cartas): `test_jugar_sin_coste.py` y `test_poner_en_oro_pagado.py` (Azazel ya tiene límite propio y #116 es «puedes»: la declaración se responde), `test_programas.py` y `test_cartas_A3.py` (cartas completas), `test_regresion.py` (el invariante de 50 cartas cuenta por **dueño**: #094 puede jugar una carta del Cementerio rival, que vive en las zonas de su controlador).
- Herramienta: `tools/auditar_partidas.py` (R19) reconoce `carta_jugada.sin_pagar_coste` y que jugar desde el Cementerio/Destierro por un efecto es una copia nueva. El evento `carta_jugada` lleva `sin_pagar_coste` solo cuando vale `True`.
- **Huellas** `tests/paso_d_referencia.json` (`partidas` 3 de 60, `regresion` 2 de 40, clave `recalculadas_f3_etapa_5`). Método: con `Game.puede_sin_coste_alternativo` desactivado las 100 huellas coinciden con la referencia previa, así que la diferencia se debe solo a que Azazel se ofrece ahora como `Action.jugar(sin_coste=True)` (su coste alternativo es dato global y actúa también con el catálogo congelado); después se regeneraron `partidas` y `regresion` (los `escenarios` no cambian).
- **Roja resumida**: sin el verbo ni los cambios del marco y del recargo, 11 fallos y 6 errores en `test_jugar_verbo.py` (el verbo caía en `sin_implementar` y no movía nada); con las cartas sin conectar fallaban sus tests de catálogo.

## Resultados

Verificación completa al cierre: ver la línea de este encargo en el §5 de [TRASPASO_ARQUITECTO](../TRASPASO_ARQUITECTO.md).

## Dudas para el Especialista

1. **Elección de la carta de `jugar` como objetivo.** «Juega un Aliado desde tu Cementerio» se resuelve con una elección en el Paso E, igual que Buscar, y no como objetivo del Paso A (U1/ECL-019 Q1). Si fuera objetivo, un Talismán o una disparada sin Aliado jugable no podría utilizarse (umbral del 0 %). Aplicado lo conservador: no se declara objetivo.
2. **#094 «Puedes Desterrarlo de tu Cementerio».** Se lee «Desterrarlo» como el propio Juramento (concuerda en género); la otra lectura (el Aliado recién jugado) no tiene sentido porque ya no está en el Cementerio.
3. **#208 «cuesta un Oro adicional» para ambos jugadores** (sin sujeto en el texto; Glosario 08:230-232). Coherente con #174 y #116 pero sin dictamen específico.
4. **«Un Cementerio» en #094**: se permite elegir la carta de cualquiera de los dos Cementerios (una sola carta, así que ECL-011 P1 no restringe).
