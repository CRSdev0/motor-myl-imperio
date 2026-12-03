# CP-082 — Vía gratuita condicionada a la respuesta y Destierro (#023/#059 Fuego Purificador), F3 etapa 8C-1 (ECL-009 D7.6)

Versión documental: **2026-10-23**. Procedencia: Especialista Claude (sub agente de IA; [ECL-009](../especialista_claude/ECL-009_exhumar_sin_coste_prevenir.md), D7.6 y Q15, confianza media), adoptado provisionalmente por el director el 2026-10-07. Interpretación de IA; no ruling oficial.

## Escenario

P0 juega un efecto que va a afectar a un Oro que P1 controla. P1 tiene Fuego Purificador: «En respuesta a que un Oro que controles fuera a ser afectado por un efecto oponente, puedes jugar este Talismán sin pagar su coste y Destiérralo. Prevén que una carta que controles sea afectada por un efecto oponente.» ¿Qué es la primera frase y cuándo va al Destierro?

## DAR literal citado

- `08_glosario.md:109-120` y `247-248`: lo que el texto exige para jugar la carta («y Destiérralo») es una condición de juego y actúa como destino final.
- `08_glosario.md:180-186`: reducciones y vetos de «sin pagar su coste» (#174, #116, #208, #211).

## Interpretación adoptada

- **La vía gratuita es una jugada sin pagar su coste** (CP-066): cuenta para #116 (cupo), #208 (recargo de un Oro, B2), #211 (puede anularse), y la veta #174 (Mar de Azufre). Con #174 solo se juega pagando su coste (1 Oro).
- **Condición de la ventana**: la vía gratuita solo se ofrece si el marco respondido es de un oponente y, con la información disponible en el Paso D (acciones previstas con certeza), va a afectar a un Oro que controlas. La prevención sigue exigiendo una carta que controles afectada por un efecto oponente, que puede ser otra distinta del Oro.
- **«Y Destiérralo» pertenece a la primera cláusula**: solo por la vía gratuita la carta va al Destierro (también si se anula, ECL-005 Q8.2). Pagando su coste (1 Oro), en cualquier Paso D donde su prevención sea aplicable, va al Cementerio.

## Contrato técnico

Entrada en `datos/costes_alternativos.json` (`alternativo: {oro: 0}`, `condicion_ventana: ["oro_propio_afectado"]`, `destino_via_gratuita: "destierro"`); `Game._ventana_cumple_via_gratuita(c, d, marco, jugador)` (pura), `Game._destino_via_gratuita` y la sustitución de `destino_final`/`destino_si_anulado` en `_jugar_carta(sin_coste=True)`. La vía se ofrece como `Action.jugar(uid, sin_coste=True)`. Aviso `CP-082` (solo auditoría) una vez por jugada efectiva por la vía gratuita (además de CP-066).

## Ruta y pruebas

`_respuestas_legales_en_ambito` → `_ventana_cumple_via_gratuita` → `_acciones_sin_coste_alternativo` → `_responder` → `_jugar_carta(sin_coste=True)`. Pruebas: `tests/test_cartas_F3_respuestas.py` (`Fuego023`, `test_c023_*` y `test_c059_*`). Registro: [F3_etapa_8C1](../../jugabilidad/F3_etapa_8C1.md).

## Dudas abiertas

Qué cuenta como «Oro afectado» con certeza: solo los objetos de pasos con objetivo capturado en el Paso A o pasos globales (como el resto de prevenciones, ECL-009 Q16.2); un Oro afectado por un paso con elección en el Paso E no abre la vía gratuita (conservador).
