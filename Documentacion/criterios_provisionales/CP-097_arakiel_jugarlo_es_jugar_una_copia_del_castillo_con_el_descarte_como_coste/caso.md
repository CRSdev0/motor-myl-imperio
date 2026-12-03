# CP-097 — Arakiel (#126): «Descartar una carta para jugarlo sin pagar su coste» = jugar una copia de Arakiel del Castillo, F4 D.TRIGMOV / ECL-029 P3

Versión documental: **2026-11-01**. Procedencia: Especialista Claude (sub agente de IA; [ECL-029](../especialista_claude/ECL-029_trigmov.md), D3: confianza media-baja); decidido por el usuario el 2026-11-01 según la recomendación ([F4_adopciones](../../jugabilidad/F4_adopciones.md), «Adopciones de ECL-029»). Interpretación de IA; no ruling oficial.

## Escenario

#126: «Cuando sea Barajado desde tu mano, puedes Barajar hasta tres cartas de los Cementerios, o Descartar una carta para jugarlo sin pagar su coste». Tras Barajarse, la carta está en un Castillo barajado, zona privada donde no se puede identificar.

## DAR literal citado

- `08:102-105`: en una zona privada se considera cualquier copia de la carta. `07:17-18`: la habilidad prevalece si contradice una regla. `08:37-39`: intervenir el Castillo obliga a barajarlo. `07:6`: probar la legalidad mostrando la carta.
- ECL-021 Q2 (#094): «Descartar una carta para [efecto]» es coste → efecto.

## Decisión adoptada (criterio aportado por el Especialista y decidido por el usuario; no es literal del DAR)

«Jugarlo» = jugar **una copia de Arakiel** de tu Castillo: se busca por nombre, se juega sin pagar su coste (los recargos B2 siguen vigentes; cuenta como jugada sin pagar su coste) y se baraja el Castillo. El modo («Barajar hasta tres» o «Descartar para jugarlo») se elige en el Paso A; el Descarte es el coste de ese modo, se paga en el Paso B y no se devuelve si la jugada se anula; si en el Paso E ya no queda ningún Arakiel en el Castillo, esa parte se resuelve al 0 % y el coste queda pagado. Un modo con coste no pagable (mano vacía) no se ofrece.

## Contrato técnico

`modos_declaracion` de una disparada admite por modo `coste` (declaración común de `_normalizar_coste_disparador`) y `criterio` (`[CP, versión, escenario]`, se emite al elegir el modo). `Game._modo_ofrecible` exige que el coste sea pagable (consulta pura). `efectos.programa_con_modos` añade un `pagar_coste_disparador` con `coste_por_modo` antes del Paso D (`programa_tiene_pago` decide dónde va el Paso D) y `Game._aplicar_pago_coste_disparador` paga el coste del modo elegido (los demás modos no pagan). El modo 2 de #126 es `buscar` con `origen: castillo_propio`, `destino: jugar`, `filtro: copia_de_arakiel` (nuevo, `filtros.con_nombre`), `autorizar_jugar_desde_origen` y `sin_pagar_coste_impreso`.

## Emisor y audiencia

`efectos._declarar_objetivos_op` emite el aviso CP-097 con `solo_auditoria=True` y `destinatarios=()`, una vez al elegir el modo 2 en el Paso A; nunca desde consultas.

## Pruebas

`tests/test_ecl029.py::P3Arakiel`: los dos modos en el Paso A, jugar sin pagar, barajado tras la búsqueda, descarte antes del Paso D, el descarte no se devuelve sin copia, mano vacía, modo de Cementerios intacto, cualquier copia, recargo vigente, aviso. Registro: [F4_ecl029](../../jugabilidad/F4_ecl029.md).

## Dudas abiertas

- Confianza media-baja: la lectura descansa en la Regla de Oro y en `08:102-105`, sin ejemplo en el DAR.
