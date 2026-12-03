# CP-001 — Decisión del usuario sobre uso por turno

Fecha: 2026-10-04. Procedencia: mensaje explícito del usuario, complementario al análisis del Especialista C. No se atribuye este mensaje a C como nueva autoría acreditada.

## Decisión recibida

Paladín NO consume su uso por turno si fue declarado en el bloque simultáneo pero, antes de comenzar su Paso A individual, ya no puede cumplir condiciones o pagar su coste. Declarada no equivale a utilizada: la declaración colectiva de 7.4 es previa a utilizar cada habilidad por su proceso A–E.

La cuota se consume al iniciar efectivamente ese proceso individual. Una falta de legalidad previa impide iniciarlo; no emite un evento de utilización como si hubiese comenzado. Esto no define por sí mismo el momento de cada notificación reactiva ni implementa respuestas generales.

La oportunidad del evento original se termina: no se reintenta Paladín más tarde por esa misma entrada. Otro evento legítimo del mismo turno puede disparar una nueva oportunidad, con cuota disponible y respetando reglas de copia, condiciones y costes. La mera recuperación de una carta en Mano no genera un nuevo ETB.

Ejemplo adoptado: Mano 1 → declaración Lamec + Paladín → Lamec destierra la carta → Mano 0 → Paladín no comienza A → no utiliza ni consume cuota.

## Evidencia comprobada y límites

- DAR local 7.3: utilización en curso desde A hasta E. DAR 7.4: declaración de las habilidades a utilizar y utilización ordenada. Ambos textos respaldan la distinción, pero no contienen un ruling expreso de este caso.
- [Banlist y cambios formato Imperio](https://blog.myl.cl/banlist-y-cambios-formato-imperio/), sección «Actualización del DAR», consultada el 2026-10-04. El artículo confirma el periodo de utilización A–E y distingue la referencia en pasado después de E. Publicado 02/08/2024 y con actualización indicada del 12/06/2025. Esa aclaración general no determina por sí sola cuándo se marca el límite por turno de Paladín ante pérdida del coste.
- El usuario aportó también [DAR septiembre 2025 en Scribd](https://es.scribd.com/document/1015755389/DAR-SEPTIEMBRE-2025-Imperio). Se conserva como referencia aportada, no como fuente oficial independientemente verificada ni sustituto del DAR local de abril 2026.

Confiabilidad: **interpretación derivada adoptada como contrato provisional**, apoyada por fuente oficial general verificada; sin ruling exacto. No equivale a confirmar reglamentariamente la conclusión particular. No exigir completar con éxito el efecto para marcar utilización iniciada, ni trasladar la cuota al final E por confundirla con la expresión en pasado.

## Estado y evidencia de implementación

Adoptado por el usuario e implementado bajo el contrato CP-001. Evidencia: `test_33_dos_costes_declarables_comparten_recurso_y_segundo_se_descarta` verifica que la tarea que pierde coste no obtiene uso ni beneficio; `test_31_opcional_unica_puede_omitirse_sin_iniciar_tarea` verifica omisión y nueva oportunidad solo ante otro evento; `test_34_modo_se_decide_antes_del_coste_y_pago_suspendido_reanuda_una_vez` verifica compromiso al iniciar A y pago/efecto una sola vez; `test_36_fallo_posterior_conserva_pago_y_corta_el_exterior` verifica que un fallo posterior conserva el pago y corta el exterior; `test_40_observador_una_vez_por_turno_se_compromete_al_iniciar` comprueba el límite del observador. Son pruebas del contrato técnico, no un ruling oficial exacto.
