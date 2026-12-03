# CP-078 — Prevenir omite solo lo prevenido; «no puede ser prevenido» es inmunidad del marco; la respuesta de prevención exige una acción prevenible, F3 etapa 8 (ECL-009 D8-D10, Q15-Q16)

Versión documental: **2026-10-18**. Procedencia: Especialista Claude (sub agente de IA; [ECL-009](../especialista_claude/ECL-009_exhumar_sin_coste_prevenir.md), D8/D9/D10, Q15 y Q16, confianza media), adoptado provisionalmente por el director el 2026-10-07 (ventana de evento, alcance mínimo de #280/#245 y «hasta N» exige elegir al menos un objeto). Interpretación de IA; no ruling oficial.

## Escenario

P1 juega un efecto que afecta a un Aliado de P0 (destruir, desterrar, barajar…). P0 tiene una respuesta «para prevenir que una carta sea afectada por un efecto oponente» (Hijo de la bestia #128, El Arca #022, Lucifer #008, Custodios #245). ¿Cuándo se ofrece, qué cubre y qué pasa con el resto del efecto, con los costes y con «no puede ser prevenido» (#278, #136)?

## DAR literal citado

- `docs/dar/secciones/08_glosario.md:413-415`: prevenir es «impedir que se realice una acción de juego en particular»; en general se juega en respuesta, pero también puede ser una habilidad continua.
- `08_glosario.md:8-20`: «afectar» (por defecto solo cartas en juego).
- `08_glosario.md:445-466` (Respuesta): la acción debe ir a ocurrir no más allá del Paso E con la información disponible; no vale si el estado no permite la parte de respuesta aunque otra parte se resuelva.
- `08_glosario.md:630-651`: resolver en la medida de lo posible.

## Interpretación adoptada

- La respuesta `prevenir` se ofrece en el Paso D de un marco (jugada de Talismán, activada o disparada) cuando su parte de prevención es aplicable: marco del oponente, no «no prevenible», con al menos una acción prevista sobre una carta en juego que el jugador puede proteger (filtro y controlador de la ranura). Las demás partes no cuentan. Con «hasta N» hay que elegir al menos un objeto.
- El objeto se elige en el Paso A de la respuesta (ranura `accion_prevenible`, pública para el rival).
- **Se omite solo lo prevenido**: la protección vale para el objeto elegido frente a todas las acciones del marco prevenido y solo frente a él. El resto del efecto se resuelve; si se previene todo, el marco se resuelve sin efecto (no anulado) y los costes pagados no se devuelven. Una copia nueva del objeto no hereda la prevención (`prevencion_sin_efecto`, CP-041).
- «No puede ser prevenido» (`inmunidades: ["prevenir"]`) es inmunidad del marco, fijada en su Paso A: la respuesta no se ofrece.
- **Alcance mínimo** de «un efecto que fuera a afectar una de tus cartas» (#245) y «prevén un efecto que fuera a afectarte» (#280): el efecto no afecta a esa carta; el resto se resuelve (adoptado).

## Contrato técnico

`Game.acciones_previstas(marco)` (pura) predice los objetos con certeza (objetivos del Paso A de pasos con `ref` y `destruir_en` sin `n`; nada tras un `luego`). `Game.puede_prevenir_marco`, clase de ranura `accion_prevenible`, verbo `prevenir` (que añade una `Prevencion` al marco). La prevención actúa en el Paso E de ese marco a través de `Game.puede_ser_afectado` (hook único), emitiendo el evento público `accion_prevenida` y el aviso `criterio_provisional_aplicado` CP-078 (`destinatarios=()`, `solo_auditoria=True`) una vez por objeto prevenido; nunca desde consultas.

## Ruta y pruebas

`_respuestas_legales_en_ambito` → ranura → verbo `prevenir` → `Prevencion` → `puede_ser_afectado`. Pruebas: `tests/test_prevenir.py` (motor) y `tests/test_cartas_F3_prevenir.py` (#128, #008/#017/#035, #022/#044, #245).

## Decisión pendiente

Ventana de evento para acciones sin marco (daño de combate #088, #268; Buscar/Mirar #276; Oro puesto en juego #131; anular/cancelar #228) y prevenciones diferidas (#192): no implementadas; ver [F3_etapa_8](../../jugabilidad/F3_etapa_8.md).
