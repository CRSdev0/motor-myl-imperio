# CP-051 — Agrupar por efecto: solo se agrupa una carta que cambia de zona (F3 etapa 3 / ECL-008 D11)

Versión documental: **2026-10-08**. Procedencia: Especialista Claude ([ECL-008](../especialista_claude/ECL-008_silencio_convertir_agrupar.md), D11); adopción provisional del director por delegación del usuario (2026-10-07, [F3_adopciones.md](../../jugabilidad/F3_adopciones.md)). Interpretación de IA, no ruling oficial. Confianza del dictamen: **alta** en «no cuenta si no cambia», media en las ventanas temporales.

## Escenario

#124 Castiel y #206 Tumba de la Esperanza («… para agrupar un Oro») y, como fixture, #061 Sexto Sello («Si es Anulado agrupa dos Oros»): ¿puede «agrupar» elegir o contar un Oro que ya está en la Reserva (o un Aliado que ya está en la Línea de Defensa)?

## DAR literal citado

- Glosario, «Agrupar» (`08_glosario.md:3-8`): «Mover las cartas de Aliado que están en Línea de Ataque a la Línea de Defensa y las cartas de Oro en la Zona de Oro Pagado a la Reserva de Oro por efecto de habilidades que permitan Agrupar cartas o durante la Fase de Agrupación».
- Glosario, «Mover» (`08_glosario.md:371-376`): no se puede elegir como objetivo una carta que ya está en la zona de destino.
- 7.1 y 7.3 (`07_habilidades.md:9-11`, `:47-48`): los costes y condiciones se cumplen al 100 % y una habilidad que no resolvería más de un 0 % no se utiliza.

## Decisión adoptada

1. Agrupar *es* el movimiento Línea de Ataque → Defensa u Oro Pagado → Reserva. Una carta que no cambiaría de zona (Oro en Reserva, Aliado en Defensa) **no cuenta como agrupada** y no puede ser objetivo de «agrupar».
2. «Agrupar un Oro» (#124, #206) admite un Oro **propio o rival** del Oro Pagado (decisión del usuario, 2026-10-09, [ECL-014](../especialista_claude/ECL-014_agrupar_exhumar.md) Q1; criterio interpretativo, no literal del DAR: `08:4-6` no menciona al propietario y `08:372-374` mantiene el movimiento dentro de las zonas del controlador). El Oro rival va a la Reserva de su controlador y, al ser un cambio de zona, es afectar la carta: se respetan las inmunidades frente a la fuente. Con un Oro propio y uno rival el jugador elige por UID. Sin ningún Oro agrupable, la habilidad no se declara y no se paga su coste (consulta pura, condición `oro_agrupable`). El choque entre ECL-005 Q10 («cualesquiera») y ECL-010 E.ANULADO («de su Oro Pagado») se resuelve así: cada uno vale para la carta cuyo texto lo dice; sin indicación, propio o rival. Los Aliados siguen siendo solo propios.
3. «Agrupa dos Oros» (#061) agrupa los que pueda hasta dos; un Oro de la Reserva no cuenta para completar la cantidad.
4. La Agrupación natural tampoco genera evento por las cartas que no se mueven: el evento `agrupar` solo lista las cartas efectivamente movidas.

## Contrato técnico

- `GameState.puede_agruparse(inst, por_efecto)` (pura) y `GameState.agrupar_carta(inst, por_efecto)`: exigen `inst.zona in (LINEA_ATAQUE, ORO_PAGADO)`.
- Verbo `agrupar` (`efectos.agrupar`): candidatas = Oros del Oro Pagado de ambos jugadores agrupables y no inmunes a la fuente (Aliados: solo la Línea de Ataque propia); con tantas candidatas como `n` o menos se agrupan todas sin elegir; con más, el jugador elige exactamente `n` y cada elegida se revalida al resolver (misma copia, sigue en su zona, no bloqueada, no inmune).
- No crea copia a efectos de entrada o salida ni dispara ETB (ECL-008 P1); renueva `identidad_copia` como la Agrupación natural.

## Emisor y audiencia

`efectos.agrupar`, al resolver el verbo cuando las cartas elegibles son **menos que `n`** y existe al menos una carta del tipo ya en la zona de destino (el criterio la excluye). Escenario `AGRUPAR-SOLO-CARTAS-QUE-CAMBIAN-DE-ZONA`; `destinatarios=()`, `solo_auditoria=True`; una vez por resolución. No se emite desde consultas (`oro_agrupable`, `puede_agruparse`) ni cuando las candidatas bastan.

## Pruebas

`tests/test_agrupar_efecto.py` (`VerboAgrupar`: Oro rival candidato único, elección entre propio y rival, inmunidad del Oro rival, Aliados solo propios, Oro de Reserva no es candidato, «agrupa los que pueda hasta N», CP-051 una vez y solo auditoría, no desde consultas) y `tests/test_cartas_F3_agrupar_exhumar.py` (#124 y #206: la habilidad exige un Oro que cambie de zona y agrupa un Oro rival).

## Fuera de alcance (no decidido)

Efecto de agrupar sobre Aliados (verbo preparado con `tipo: "aliado"`, sin carta que lo use).
