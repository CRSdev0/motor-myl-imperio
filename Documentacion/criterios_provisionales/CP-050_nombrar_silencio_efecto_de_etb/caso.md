# CP-050 — Nombrar para silenciar es un efecto de ETB con duración, no una continua (F3 etapa 2 / ECL-008 §B)

Versión documental: **2026-10-08**. Procedencia: Especialista Claude ([ECL-008](../especialista_claude/ECL-008_silencio_convertir_agrupar.md), §B y contrato técnico 2); adopción provisional del director por delegación del usuario (2026-10-07, [F3_adopciones.md](../../jugabilidad/F3_adopciones.md)). Interpretación de IA, no ruling oficial. Confianza del dictamen: media-alta.

## Escenario

#234 Alicia en Wonderland: «Cuando entra en juego, nombra una carta para que pierdan su habilidad en todas las Zonas mientras este Aliado esté en juego». Contraste: #191 Malleus Maleficarum: «Si está en tu Reserva, las cartas nombradas con este Oro pierden su habilidad» (continua condicionada).

## DAR literal citado

- DAR 7.2 (`07_habilidades.md:30-36`): las continuas funcionan mientras la carta tiene su habilidad; Glosario «Afectar»/alcance (`08_glosario.md:14-15`): sin zonas, solo cartas en juego, **salvo que el texto diga «en todas las Zonas»**.
- DAR 7.5 (`07_habilidades.md:83-88`): un efecto con duración, una vez originado, no es una nueva habilidad.

## Decisión adoptada

1. Alicia **registra** el nombre al entrar (efecto de ETB con duración «mientras esté en juego»): sigue vigente aunque Alicia pierda después su habilidad y se purga cuando sale del juego. Alcanza a las cartas de ese nombre en **todas las Zonas** (mano, Castillo, Cementerio, Destierro y juego).
2. Malleus solo **guarda** el nombre (efecto `nombre_elegido` en la fuente, que persiste mientras esté en juego); su silencio es una **continua** que solo actúa si está en la Reserva y si no ha perdido su habilidad. Mantiene el nombre registrado si pasa al Oro Pagado y vuelve.
3. El nombre se elige entre los nombres del catálogo (uno por nombre distinto); «que no sea Malleus Maleficarum» excluye el de la fuente. La elección y el nombre son públicos.

## Contrato técnico

Verbo `efectos.nombrar(efecto = silencio | elegido, excluir_fuente)` (elección `OPCION` con `paso_pendiente`); efectos de instancia `EFECTO_SILENCIO_NOMBRE` (Alicia) y `EFECTO_NOMBRE_ELEGIDO` (Malleus, leído por la continua con `ambito: "nombrada"`).

## Emisor y audiencia

`efectos.nombrar`, una vez por nombre registrado con `efecto="silencio"`. Escenario `NOMBRAR-SILENCIO-EFECTO-DE-ETB-CON-DURACION-NO-CONTINUA`; `destinatarios=()`, `solo_auditoria=True`. El evento público `nombrar` no lleva el criterio. No se emite en `efecto="elegido"` (Malleus), desde consultas ni si la fuente ya salió del juego al resolver.

## Pruebas

`tests/test_cartas_F3_silenciar.py` (`Alicia234`, `Malleus191`), `tests/test_silenciar.py` (`CriteriosProvisionales.test_cp050_*`).

## Fuera de alcance (no decidido)

Si el nombre de una carta con `nombre_efectivo` distinto (p. ej. Valefor convertido en «Azi») se compara por su nombre actual (así se hace) y la cláusula de Fase Final de Malleus (Desterrar **otra** carta del Cementerio para subirlo), pendiente del soporte de «otra» en los costes.

## Actualización ECL-013 (2026-10-08)

Procedencia añadida: Especialista Claude ([ECL-013](../especialista_claude/ECL-013_silenciar.md)), adoptado por el director por delegación; U1 y U2 decididos por el usuario (2026-10-08); detalle en [F3_adopciones.md](../../jugabilidad/F3_adopciones.md). Q5: la continua de Malleus (`ambito: nombrada`) silencia **solo cartas en juego**; la de Alicia sigue alcanzando a todas las Zonas. Test `test_c191_q5_solo_silencia_cartas_en_juego`.
