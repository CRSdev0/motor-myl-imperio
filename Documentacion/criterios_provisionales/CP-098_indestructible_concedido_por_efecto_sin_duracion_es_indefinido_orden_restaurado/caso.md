# CP-098 — Orden Restaurado (#095): «para que una carta no pueda ser afectada por efectos oponentes este turno y gane Indestructible» — Indestructible es indefinido y «este turno» acota solo la inmunidad, F4 D.KWTEMP / ECL-030 C1

Versión documental: **2026-11-02**. Procedencia: Especialista Claude (sub agente de IA; [ECL-030](../especialista_claude/ECL-030_dudas_ecl028_ecl029_kwtemp.md), C1: confianza media-alta); decidido por el usuario el 2026-11-02 según la recomendación ([F4_adopciones](../../jugabilidad/F4_adopciones.md), «Adopciones de ECL-030»). Interpretación de IA; no ruling oficial.

## Escenario

#095: «Puedes Desterrarla de tu Cementerio para que una carta no pueda ser afectada por efectos oponentes este turno y gane Indestructible». ¿«este turno» alcanza también a Indestructible?

## DAR literal citado

- `07_habilidades.md` (7.5): un efecto sin duración expresa es indefinido; la Fuerza de un Aliado por el turno es la excepción.
- Glosario «Indestructible»: es una palabra clave que se puede ganar por efecto.

## Decisión adoptada (criterio aportado por el Especialista; no es literal del DAR)

Indestructible, concedido sin duración propia, es **indefinido**: dura mientras la carta siga en juego. «Este turno» acota **solo** la inmunidad a efectos oponentes (la oración «no pueda ser afectada … este turno»). Lectura literal del DAR 7.5, decidida por el usuario; sustituye a la lectura conservadora aplicada en D.KWTEMP.

## Contrato técnico

`#095` activada del Cementerio: `conceder_estado` (`inmune_oponentes`, `duracion: turno`) y `conceder_keyword` (`indestructible`, `duracion: permanente`, con `criterio`). `efectos.conceder_keyword` y la ruta con objetivo del Paso A (`_aplicar_paso_con_objetivo`) aceptan `criterio` `[CP, versión, escenario]` y emiten el aviso una vez si la palabra clave llegó a concederse.

## Emisor y audiencia

`efectos.conceder_keyword` / `efectos._aplicar_paso_con_objetivo`, una vez por aplicación efectiva; `destinatarios=()`, `solo_auditoria=True`; nunca desde consultas ni si la carta no pudo recibir la palabra clave (inmune).

## Pruebas

`tests/test_ecl030.py::C1OrdenRestaurado`: Indestructible sobrevive al fin de turno y a los comienzos de turno, la inmunidad expira al fin del turno, se pierde al salir del juego, aviso una sola vez y sin consultas. Registro: [F4_ecl030](../../jugabilidad/F4_ecl030.md).

## Dudas abiertas

- Ninguna: decisión del usuario.
