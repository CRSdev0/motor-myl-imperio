# CP-080 — Prevenir un evento sin objeto carta (Oro puesto en juego, mirar la Mano, buscar), F3 etapa 8B (ECL-009 D8.1, D9)

Versión documental: **2026-10-19** (revisada por [ECL-024](../especialista_claude/ECL-024_prevenir.md); original 2026-10-18). Procedencia: Especialista Claude (sub agente de IA; [ECL-009](../especialista_claude/ECL-009_exhumar_sin_coste_prevenir.md), D8.1, D9.1 y D9.2, confianza media), adoptado provisionalmente por el director el 2026-10-07. Interpretación de IA; no ruling oficial.

## Escenario

P1 juega un efecto que pone un Oro en juego (Oro Pagado), mira la Mano de P0 o busca cartas. P0 tiene una respuesta «para prevenir que un Oro sea puesto en juego por un efecto oponente» (Lamec #131) o «prevén que tu oponente mire tu mano o busque cartas» (Colapso Global #276/#291). La acción no recae sobre una carta en juego: ¿qué se previene y cuándo?

## DAR literal citado

- `docs/dar/secciones/08_glosario.md:413-415`: prevenir es impedir una acción de juego en particular.
- `08_glosario.md:449-459`: se responde a que el oponente vaya a realizar una acción de juego; el efecto que la contiene es un marco con Paso D (D8.1: «puesto en juego por un efecto oponente» siempre procede de un marco; el Oro que se baja de la Mano por regla no es un efecto).
- `08_glosario.md:630-651`: resolver en la medida de lo posible.

## Interpretación adoptada

- Estas acciones proceden de un efecto (marco) y se previenen en el Paso D de ese marco; no hacen falta ventana de evento propia (ECL-009 D8.1). Bajar un Oro de la Mano por regla no abre ventana.
- La respuesta declara el evento (`respuesta.evento` ∈ `oro_puesto_en_juego`, `mirar_mano`, `buscar` o el grupo `mirar_mano_o_buscar`) y solo se ofrece contra el efecto de un oponente cuyo programa tiene un paso que realiza ese evento (nada previsto tras un `Luego`; sí lo previo a un `Luego`, solo para el Oro).
- **Se omite solo lo prevenido**: el resto del efecto se resuelve, sin anulación ni devolución de costes.
- **Revisión ECL-024 (decisiones 3 y 4 del usuario, 2026-10-19)**, que sustituye la versión del 2026-10-18 («cada prevención se gasta con la primera acción; un paso con varios Oros se omite entero»):
  - **«Un Oro»** (Lamec #131): se previene **un solo Oro**; el resto de los Oros del mismo paso entra. Si se previene parte de lo previo a un «Luego», lo anterior no se resolvió en su totalidad y lo posterior no se hace (`08_glosario.md:341-343`).
  - **Lamec contra «buscar un Oro y ponerlo en Oro Pagado»**: solo impide la **entrada**; la búsqueda y el barajado del Castillo ocurren (`08_glosario.md:71-72`) y el Oro se queda donde estaba (ni a la Mano ni al Oro Pagado).
  - **Colapso Global** (#276/#291, «mire tu mano o busque cartas»): previene **todas** las miradas de la Mano y **todas** las búsquedas del oponente en ese marco, en cualquier zona (ECL-010 E.COLAPSO). Mostrar la Mano no es mirarla (`08_glosario.md:351-353`). Una búsqueda prevenida no se realiza y por tanto no baraja. Sigue siendo solo frente a un efecto oponente y solo en ese marco.
  - La **vía gratuita** de Colapso (coste alternativo, «sin pagar su coste», CP-066) existe solo si el efecto respondido mira tu Mano o busca en un Castillo con la zona conocida en el Paso D; contra una búsqueda en otra zona, o con la zona por elegir después, solo se juega pagando su coste.

## Contrato técnico

`Game._eventos_de_paso` (pura) asigna eventos a los pasos `poner_en_oro_pagado`, `buscar` (y `buscar` con destino Oro Pagado) y `mirar` de la Mano rival; `Game.acciones_previstas` los lista con `objetos=()` (los `buscar` con zona fija en un Castillo llevan `castillo: True`; el Oro de `verbos_1` de un `Luego` también se prevé); `Prevencion(objeto_uid=None, evento, cupo)` con `cupo=1` para `oro_puesto_en_juego` y `None` (todas las acciones del marco) para `mirar_mano`, `buscar` y `mirar_mano_o_buscar` (`Game._GRUPOS_EVENTO`, `_cupo_de_evento`); verbo `prevenir` con `params.evento`. Dos ganchos: `efectos._evento_prevenido` en `_aplicar_paso` (mirar la Mano y buscar: se omite el paso entero) y `efectos._mover_a_oro_pagado_comun` (el Oro: el movimiento de **una** carta no ocurre, estado `prevenida`; `_mover_buscada` deja la carta en su origen y la búsqueda sigue su curso). `Game._prevencion_sin_objeto_vigente` (pura) elige la prevención vigente. Evento público `accion_prevenida` (sin objeto) y aviso `CP-080` (solo auditoría) por cada acción prevenida. La vía gratuita: `datos/costes_alternativos.json` (`condicion_ventana`), `Game._ventana_cumple_via_gratuita`, `Action.jugar(sin_coste=True, seleccion_coste=...)` con las cartas a Desterrar en `uids`.

## Ruta y pruebas

`_respuestas_legales_en_ambito` → `_respuesta_aplicable` → verbo `prevenir` (evento) → `Prevencion` → `_aplicar_paso` (`_evento_prevenido`) o `_mover_a_oro_pagado_comun`. Pruebas: `tests/test_prevenir_evento.py` (`Ecl024Oro`, `Ecl024Colapso`, `EventosSinObjeto`) y `tests/test_cartas_F3_prevenir.py` (#131, #276/#291). Registro de la revisión: [F3_ecl024](../../jugabilidad/F3_ecl024.md).

## Dudas abiertas

Ninguna del CP original (resueltas por ECL-024). Quedan: la zona de la búsqueda elegida en el Paso E entre Castillo y otra zona (solo se ofrece pagando 1, conservador; confianza media) y Lamec contra «buscar y poner» (confianza media-baja, decisión del usuario).
