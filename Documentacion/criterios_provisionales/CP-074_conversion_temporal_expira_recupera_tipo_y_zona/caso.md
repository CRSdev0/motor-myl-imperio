# CP-074 — Una conversión temporal expira: la carta recupera su tipo y vuelve a su zona, F3 etapa 7A (ECL-008 D4)

Versión documental: **2026-10-18**. Procedencia: Especialista Claude (sub agente de IA; ECL-008 D4, confianza media-alta), adoptado provisionalmente por el director por delegación del usuario (2026-10-07, `F3_adopciones.md`, «P2: se adopta»). Interpretación de IA; no ruling oficial.

## Escenario

Azi Demoniaco (#151) o Azi del Abismo (#152) se convierte «hasta tu próximo turno» en Oro y se pone en el Oro Pagado; una conversión «por el turno» (#143) convierte una carta hasta la Fase Final. Al vencer la duración, la carta debe volver a ser lo que era.

## DAR literal citado

- `docs/dar/secciones/08_glosario.md:135-141`: Convertir transforma el tipo u otra característica; el nuevo tipo reemplaza los anteriores.
- `docs/dar/secciones/05_fases.md` (Fase Final, paso c): los efectos «hasta el final del turno» terminan en ese paso; «hasta tu próximo turno» termina al comenzar el siguiente turno del beneficiario.
- El DAR no dice a qué zona va una carta cuyo tipo recuperado no coincide con la zona donde está al expirar la conversión.

## Interpretación adoptada

ECL-008 D4 (adoptado): convertir con cambio de zona no es entrar ni salir del juego y, si el texto no indica zona, la carta va a la zona de su nuevo tipo y **vuelve a la de su tipo al expirar** (P2). CP-074 aplica ese «volver» en la expiración:

- Al expirar la conversión, la carta recupera su tipo, su Fuerza base (impresa más los bonos que conservaba) y su caja de texto (el silencio que acompañaba a «sin habilidad» vence con ella).
- Si su zona no es una de las de su tipo recuperado, se reubica en la zona de su controlador que corresponde a ese tipo (Aliado a Línea de Defensa, Tótem y Arma a Línea de Apoyo, Oro a Reserva de Oro), sin ETB ni salida del juego (CP-071 en sentido inverso). Conserva su turno de entrada.
- Si recupera un tipo que no es Aliado, las Armas que portaba van al Cementerio.
- Si la carta ya salió del juego, el efecto se purgó al salir (ECL-008 P1) y no hay nada que expirar.
- Si quedaba otra conversión vigente (permanente o más larga), el tipo recuperado es el de esa otra.

## Contrato técnico

`GameState._expirar_efectos` (usado por `expirar_efectos_fin_turno`, paso c de la Fase Final, y `expirar_efectos_comienzo_turno`) compara el tipo efectivo antes y después de quitar los efectos vencidos; solo si cambia y la carta sigue en juego reubica (`_reubicar_tras_expirar_conversion`), registra `conversion_expira` y emite `criterio_provisional_aplicado` CP-074 (`destinatarios=()`, `solo_auditoria=True`), una vez por recuperación efectiva y nunca desde consultas.

## Ruta y pruebas

`efectos.convertir(duracion="fin_de_turno" | "proximo_turno")` → `GameState.convertir` → `efectos_temporales` → `GameState._expirar_efectos`. Cobertura: `tests/test_convertir_temporal.py` (fin de turno y próximo turno, #151, #152, silencio asociado, Oro a Aliado y Armas, flujo real de turnos, conversión permanente subyacente, sin cambio de tipo no avisa, purga al salir del juego y aviso solo de auditoría).

## Decisión pendiente

Ninguna adoptada nueva. Dudas abiertas para el Especialista en `Documentacion/jugabilidad/F3_etapa_7A.md` (expiración en pleno combate, recuperar el tipo en una zona que ya no admite la carta, duraciones condicionales).
