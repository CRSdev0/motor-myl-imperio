# CP-077 — Un Talismán que se convierte al resolverse queda en la zona de su nuevo tipo como entrada en juego con características de origen, F3 etapa 7C (ECL-008 D4, ECL-023 U1/U2)

Versión documental: **2026-10-18**, reescrita por ECL-023 (U1 y U2 decididos por el usuario el 2026-10-18; el identificador `...-SIN-ETB` se conserva por compatibilidad: significa «sin ETB propio», no «sin entrada»). Procedencia: Especialista Claude (sub agente de IA; ECL-008 D4, «convertir con cambio de zona», confianza media) con ECL-005 Q8 y F1 (#275 «cuando se resuelva»), adoptados provisionalmente por el director. La aplicación al Talismán que se convierte a sí mismo es extensión conservadora del director en la etapa 7C, sin dictamen específico. Interpretación de IA; no ruling oficial.

## Escenario

Aniquilar Titanes (#275): «Cuando se resuelva, conviértelo en un Oro sin habilidad y ponlo en tu Oro Pagado.» Los Olvidados (#289): «Cuando se resuelva, conviértelo en un Tótem sin habilidad y ponlo en tu Línea de Apoyo.» ¿Dónde queda el Talismán, cuenta como entrar en juego, y qué pasa si se anula, se exhuma o su efecto falla?

## DAR literal citado

- `docs/dar/secciones/08_glosario.md:135-142`: Convertir cambia el tipo u otra característica de una carta; no se dice nada de entrar o salir del juego.
- `docs/dar/secciones/06_jugar_cartas.md:30-33`: un Talismán «resuelve su efecto y es puesto en el Cementerio de su dueño a menos que indique lo contrario»; el DAR no detalla la zona ni el control de quien lo convierte.
- `docs/dar/secciones/08_glosario.md:241-242`: «Exhumar … Si es un Talismán, destiérralo».

## Interpretación adoptada

- ECL-008 D4: una carta convertida cambia de zona a la de su nuevo tipo (Aliado→Defensa, Tótem→Apoyo, Oro→Reserva, o la que indique el texto). CP-071 (convertir en juego no entra ni sale) sigue valiendo para cartas que ya estaban en juego; **este caso es distinto**: el Talismán sale de una zona fuera del juego (donde estaba siendo jugado, `06_jugar_cartas.md:34-36`) y entra bajo el control de quien lo jugó (`08_glosario.md:129-131`).
- **Es una entrada en juego (ECL-023 U1, usuario).** Cuenta para «sólo puedes poner en juego un X por turno» (por nombre, ECL-012 Q9) y fija `turno_entrada_juego` (ECL-022 U2). Las disparadas de entrada de **otras** cartas leen las características **de origen** (`08_glosario.md:99-101`), es decir, un Talismán: no se disparan las que exigen otro tipo (#179 «un Oro», #193 «Aliado o Tótem», #260 «Oro»), pero sí una sin filtro de tipo (p. ej. #300 desde el Cementerio). El Talismán no tiene ETB propio ni consume «entra sin habilidad» de otro tipo (#193).
- **Cuándo se convierte (ECL-023 U2, usuario).** Si el Talismán se resolvió: también «sin efecto» (ECL-005 Q8 / F1) y tras un **aborto reglamentario** del efecto (resolver «en medida de lo posible», 7.1). No se convierte si es anulado o hay derrota; con **error técnico** del motor va al Cementerio. Exhumado: Destierro (ECL-009, `08_glosario.md:241-248`).
- Las prohibiciones de convertir del catálogo (#114, #238, #046) no afectan al Talismán que se convierte a sí mismo. El Talismán queda bajo el control de quien lo jugó; al salir del juego va a la zona de su dueño.

## Contrato técnico

`resolucion_talisman.destino_final` (o `destino_final` de carta) admite, además de `cementerio`/`destierro`, `{"convertir": {"a": "aliado"|"totem"|"oro", "sin_habilidad": bool, "fuerza": int, "raza": str, "zona": "oro_pagado"}}` (`efectos._params_destino_convertir`; validado por `game.validar_destino_final`). `Game._finalizar_talisman_jugado` llama a `efectos.convertir_talisman_al_resolver` (`mover` con `cierre_jugada=True`, que ya registra límites y antigüedad; luego `_convertir_cartas(forzar=True)`) y, tras `_cerrar_marco`, despacha las disparadas de entrada ajenas con `_registrar_y_disparar_etb(..., con_etb_propio=False)` (diferidas si hay un efecto en curso). Emite `criterio_provisional_aplicado` CP-077 (`destinatarios=()`, `solo_auditoria=True`) una vez por conversión efectiva y nunca desde consultas.

## Ruta y pruebas

`_resolver_talisman_jugado` → `talisman_jugada_finalizar` → `_finalizar_talisman_jugado` → `convertir_talisman_al_resolver`. Cobertura: `tests/test_convertir_al_resolver.py` (motor, #275 por fixture), `tests/test_cartas_F3_convertir_resolver.py` (#289 conectada) y `tests/test_ecl023.py` (`U1EntradaEnJuego`, `U2Abortos`).

## Decisión pendiente

Ninguna adoptada nueva. Resuelto por ECL-023 (U1, U2). Sin verificar: elecciones pendientes (orden/Paso D) de una disparada de entrada ajena dentro del cierre de un Talismán; ver `F3_ecl023.md`.
