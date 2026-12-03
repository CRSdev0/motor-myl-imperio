# CP-045 — Buscar varias cartas con orígenes alternativos: una sola búsqueda en un solo origen elegido (F4 / ECL-012 Q6)

Versión documental: **2026-10-07**. Procedencia: Especialista Claude ([ECL-012](../especialista_claude/ECL-012_dudas_oleada1.md), Q6); adopción provisional del director por delegación del usuario (2026-10-07, [F4_adopciones.md](../../jugabilidad/F4_adopciones.md)). Interpretación de IA, no ruling oficial. Confianza del dictamen: media (contraste léxico «o» frente a «y/o» de la edición).

## Escenario

#072 Remiel: «Una vez por turno, cuando una carta sea Descartada, busca en tu Castillo o Cementerio un Aliado y un Arma y ponlas en tu mano». La primera implementación hacía dos búsquedas, cada una con su origen (podía traer el Aliado del Cementerio y el Arma del Castillo).

## DAR literal citado

- Glosario, «Buscar» (`08_glosario.md:58-72`): en zona privada no hace objetivo, se puede fallar y el Castillo buscado se baraja; en zona pública hay que elegir objetivos.
- El DAR no resuelve el «o» entre zonas. La edición usa «y/o» cuando permite combinarlas (#178 Arturo: «en tu Castillo y/o Cementerio»); el dictamen aplica la misma lectura estricta que ECL-011 P1 y P5 (ramas).

## Decisión adoptada

1. «Busca en tu Castillo o Cementerio un Aliado y un Arma» es **una sola búsqueda en una sola zona elegida** para las dos cartas; no se combinan zonas.
2. En el Castillo (zona privada) se puede fallar voluntariamente y se baraja una vez. En el Cementerio (zona pública) se eligen como objetivos las cartas y se resuelve en la medida de lo posible (un Aliado y un Arma como máximo; con solo uno de los dos tipos, se sube ese).
3. La rama del Cementerio sin Aliado ni Arma se sigue ofreciendo y se resuelve sin efecto (el motor no poda orígenes vacíos; duda registrada en `F4_ecl012.md`).

## Contrato técnico

- `buscar` con `n = 2`, `origenes: ["castillo_propio", "cementerio_propio"]` y el filtro registrado `aliado_y_arma_distintos` (`filtros.tipos_distintos_entre_ellas`: solo Aliado o Arma, un representante de cada tipo).
- `efectos.buscar_castillo` abre la elección de origen (`buscar_origen`) y, si `n >= 2`, emite CP-045; la selección posterior solo ve las candidatas de ese origen.

## Emisor y audiencia

`efectos.buscar_castillo`, al abrir la elección de origen de una búsqueda de dos o más cartas. Escenario `BUSCAR-VARIAS-CARTAS-UN-SOLO-ORIGEN-ELEGIDO`; `destinatarios=()`, `solo_auditoria=True`; una vez por búsqueda. No se emite con `n = 1` (#150), con un solo origen ni desde consultas.

## Pruebas

`tests/test_cartas_oleada1_turno.py` (#072: una sola búsqueda en Castillo o en Cementerio, sin mezclar zonas, a lo sumo un Aliado y un Arma, fallo voluntario con barajado, una vez por turno; CP-045 una vez y solo auditoría) y `tests/test_ecl012_adopciones.py` (`BusquedaUnOrigen`: se emite con `n >= 2`, no con `n = 1` ni con un solo origen).

## Fuera de alcance (no decidido)

«Y/o» entre zonas (#178 Arturo, #119 Paladín de la Esperanza) y la poda de orígenes sin candidatas.
