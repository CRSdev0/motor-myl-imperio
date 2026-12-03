# CP-049 — «Entra en juego sin habilidad»: la pierde antes de capturar su ETB (F3 etapa 2 / ECL-008 §E)

Versión documental: **2026-10-08**. Procedencia: Especialista Claude ([ECL-008](../especialista_claude/ECL-008_silencio_convertir_agrupar.md), §E); adopción provisional del director por delegación del usuario (2026-10-07, [F3_adopciones.md](../../jugabilidad/F3_adopciones.md)). Interpretación de IA, no ruling oficial. Confianza del dictamen: media (el texto expreso prevalece sobre la regla de características de origen de «Copia»).

## Escenario

#193 Expulsar del Edén: «El próximo Aliado o Tótem que entre en juego bajo el control de tu oponente, entra en juego sin habilidad hasta el comienzo de su próximo turno». Mismo patrón en #260 Supremacía Kaiju (Oro por el turno), sin conectar.

## DAR literal citado

- Glosario «Copia» (`08_glosario.md:99-102`): para disparar habilidades de entrada o salida se consideran las características de la zona de origen.
- DAR 7.1 y 7.4 (ver CP-047). El texto de la carta («entra en juego sin habilidad») es expreso y por tanto prevalece sobre la regla general de «Copia».

## Decisión adoptada

1. El reemplazo se **registra** al resolver el Talismán y lo consume la primera carta del tipo y controlador indicados que entre en juego por cualquier vía (con todos los pendientes que la cubran); no caduca. Ver la actualización ECL-013.
2. La carta pierde su habilidad **antes** de que nadie capture su ETB: no dispara «cuando entra en juego» ni observadores de su entrada que dependan de su caja.
3. El silencio dura hasta el comienzo del próximo turno **de su controlador** (el plazo de CP-047, `proximo_turno`).

## Contrato técnico

`GameState.registrar_entrada_sin_habilidad` / `entradas_sin_habilidad` y el verbo `efectos.entrada_sin_habilidad(tipos, quien)`; `GameState.mover` llama a `_aplicar_entradas_sin_habilidad` justo tras renovar la identidad de la copia y antes del callback de entrada.

## Emisor y audiencia

`GameState._aplicar_entradas_sin_habilidad`, una vez por entrada efectiva. Escenario `ENTRA-SIN-HABILIDAD-ANTES-DE-CAPTURAR-SU-ETB`; `destinatarios=()`, `solo_auditoria=True`, `jugador_aplicacion` = controlador de la carta que entra. No se emite al registrar el reemplazo, desde consultas ni cuando la carta que entra no cumple tipo o controlador.

## Pruebas

`tests/test_silenciar.py` (`Etapa2Continuo.test_entra_sin_habilidad_*`, `CriteriosProvisionales.test_cp049_*`) y `tests/test_cartas_F3_silenciar.py` (`Expulsar193`).

## Fuera de alcance (no decidido)

Si el reemplazo debe caducar al terminar el turno (el texto no lo dice) y su interacción con Oros puestos desde la mano (#260).

## Actualización ECL-013 (2026-10-08)

Procedencia añadida: Especialista Claude ([ECL-013](../especialista_claude/ECL-013_silenciar.md)), adoptado por el director por delegación; U1 y U2 decididos por el usuario (2026-10-08); detalle en [F3_adopciones.md](../../jugabilidad/F3_adopciones.md). Q3 (#193): no caduca; afecta a la **próxima carta** que entre, una sola; si hay **dos** pendientes los consume la misma carta; cuenta el **tipo con que entra**; si la carta es inmune o está protegida, el efecto **se agota sin silenciarla** (evento `entra_sin_habilidad_agotada`, sin CP-049).
