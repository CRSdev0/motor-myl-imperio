# CP-073 — Convertir a otro tipo retira al Aliado del combate, F3 ECL-022 Q3/U1

Versión documental: **2026-10-17**. Procedencia: Especialista Claude (sub agente de IA; ECL-022 Q3, confianza baja). El usuario decidió U1 el 2026-10-13. Interpretación de IA adoptada por el usuario; no ruling oficial.

## Escenario

Durante la Batalla, un efecto convierte a otro tipo un Aliado atacante o bloqueador antes de asignar daño. El DAR no contiene una regla literal que equipare conversión a salida del juego; el caso implementa la interpretación ya adoptada en ECL-022 Q3/U1.

## DAR literal citado

- `docs/dar/secciones/02_zonas.md:27-32`: durante la Batalla, los Aliados declarados atacantes pasan a la Línea de Ataque; esa zona los identifica como atacantes y no pueden bloquear.
- `docs/dar/secciones/05_fases.md:62-67`: el bloqueo es uno a uno y, literalmente, «si un bloqueador sale del juego antes de la asignación de daño, el daño hecho por el Aliado al que bloqueaba pasará completo como si no hubiera sido bloqueado».
- `docs/dar/secciones/08_glosario.md:135-141`: Convertir transforma el tipo u otra característica; al convertirse a otro tipo, el nuevo tipo reemplaza los anteriores.

La condición literal del párrafo de daño es que el bloqueador salga del juego. Este criterio no afirma que convertir sea salir del juego: CP-071 establece que una conversión dentro del juego no causa entrada ni salida.

## Interpretación adoptada

ECL-022 Q3 fue emitido por Especialista Claude con confianza baja; el usuario adoptó su resultado como U1 el 2026-10-13:

- Si un atacante o bloqueador deja de ser Aliado por conversión, sale de las estructuras del combate sin ser destruido ni hacer daño.
- Si deja el combate un bloqueador, se elimina su asignación y el Aliado atacante hace el daño completo.
- No se dispara una salida del juego por esta retirada. Se conserva CP-071 y no se añaden otras reglas de combate.

## Contrato técnico

- Tras convertir efectivamente un Aliado a otro tipo, retirar su UID de `Game.atacantes` y quitar de `Game.bloqueos` cualquier asignación donde sea bloqueador o atacante.
- La asignación de daño posterior trata como no bloqueado al atacante cuyo bloqueador convertido fue retirado; un atacante convertido no asigna daño.
- La conversión conserva la carta en su destino reglamentario sin destruirla ni emitir salida del juego.
- Emitir `criterio_provisional_aplicado` CP-073 solo cuando una conversión efectiva retire al menos un combatiente. El evento es interno (`destinatarios=()`, `solo_auditoria=True`); no se emite desde consultas.

## Ruta y pruebas

`efectos._convertir_cartas` llama a `Game._retirar_de_combate_por_conversion`; `Game._asignar_dano` resuelve luego el combate. Cobertura: `tests.test_ecl022::SaleDelCombatePorConversion.test_atacante_convertido_sale_y_no_hace_dano_ni_es_destruido`, `test_bloqueador_convertido_deja_al_atacante_hacer_dano_completo` y `test_conversion_fuera_del_combate_no_emite_cp073`. Las pruebas comprueban que el aviso audit-only no llega a vistas públicas ni de jugadores.

## Decisión pendiente

No hay decisión de usuario pendiente en este alcance; U1 ya fue adoptada. ECL-023 continúa disponible y no se inicia aquí.
