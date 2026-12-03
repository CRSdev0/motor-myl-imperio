# CP-046 — Activada con opciones de coste propio: la opción se elige en el Paso A y su coste se paga en el B (F4 / ECL-012 Q7)

Versión documental: **2026-10-07**. Procedencia: Especialista Claude ([ECL-012](../especialista_claude/ECL-012_dudas_oleada1.md), Q7); adopción provisional del director por delegación del usuario (2026-10-07, [F4_adopciones.md](../../jugabilidad/F4_adopciones.md)). Interpretación de IA, no ruling oficial. Confianza del dictamen: alta (literal de 7.3 y 7.1).

## Escenario

Habilidades del tipo «puedes Descartar una carta para A, o pagar un Oro para B» (#258 Ciudad de los Césares, #002/#030 Ángel Gabriel): cada alternativa lleva su propio coste. Todavía no hay carta real conectada; se prueba con fixtures sobre definiciones reales.

## DAR literal citado

- 7.3, Paso A (`07_habilidades.md:50-53`): «se selecciona el efecto que se quiere utilizar en caso de que la habilidad te permita elegir»; Paso B (`:55-56`): se pagan los costes.
- 7.1 y Glosario «Coste» (`07_habilidades.md:9-10`, `08_glosario.md:168-171`): los costes deben poder cumplirse en su totalidad para utilizar la habilidad.
- 7.5: el límite de uso es por habilidad.

## Decisión adoptada

1. La opción se elige en el **Paso A**: cada opción es una acción distinta de `acciones_legales`.
2. Su coste se paga en el **Paso B**, con las reglas de costes de siempre (consulta pura, validación previa, UIDs explícitas cuando hay alternativas).
3. Una opción **impagable** o **sin efecto** (todos sus pasos nulos) **no se ofrece**; si se fuerza, se rechaza antes de cobrar y sin mutar estado, log ni RNG.
4. Todas las opciones **comparten** la clave de habilidad y por tanto el límite por turno.
5. Una opción con `respuesta` solo vale en el Paso D (F1 Q3).
6. Un coste común en la activada más un coste en una opción no está soportado (la declaración se rechaza).

## Contrato técnico

- Declaración `activadas[{clave, una_vez_por_turno, opciones: [{id, coste?, programa, respuesta?, momentos?, condiciones?}]}]`.
- `game._expandir_opciones_activada` la convierte en una declaración virtual por opción (misma `clave`, campo `opcion`); `Game._activadas_de` las cachea para conservar la identidad. `_evaluar_activacion` rechaza una opción sin efecto (`_programa_tiene_efecto`). El cargador rechaza declaraciones mal formadas.
- El evento público `habilidad_activada` lleva `opcion`.

## Emisor y audiencia

`Game._avisar_cp046`, al comprometer la activación de una opción (junto a `habilidad_activada`). Escenario `ACTIVADA-OPCION-ELEGIDA-EN-A-COSTE-PROPIO-EN-B`; `destinatarios=()`, `solo_auditoria=True`; una vez por activación efectiva. No se emite desde consultas ni en rechazos previos al pago.

## Pruebas

`tests/test_ecl012_adopciones.py` (`OpcionesConCoste`): una acción por opción pagable, opciones impagables y sin efecto no se ofrecen, la consulta es pura, solo se paga el coste de la opción elegida, límite compartido, rechazo atómico de una opción forzada, opción de respuesta fuera del Paso D, coste duplicado inválido y CP-046 una vez y solo auditoría. `tests/test_costes.py` sigue pasando.

## Fuera de alcance (no decidido)

Carta real con opciones (#258, #002/#030), que además necesitan el verbo Anular con coste por opción en el Paso D, y el coste común más coste de opción.
