# CP-101 — Belfegor (#014/#047): «Botar tres cartas para jugarlo desde tu Cementerio pagando su coste» es Exhumar con un coste adicional de Botar; ese Botar no es daño (canoniza ECL-009 D2), F4 D.KWTEMP / ECL-030 C2

Versión documental: **2026-11-02**. Procedencia: Especialista Claude (sub agente de IA; [ECL-030](../especialista_claude/ECL-030_dudas_ecl028_ecl029_kwtemp.md), C2, que confirma ECL-009 D2: confianza media-alta); adoptado por el director por delegación el 2026-11-02 ([F4_adopciones](../../jugabilidad/F4_adopciones.md), «Adopciones de ECL-030»). Criterio interpretativo aportado por el especialista; no ruling oficial. Interpretación de IA; no ruling oficial.

## Escenario

#014/#047: «En tu Vigilia, puedes Botar tres cartas para jugarlo desde tu Cementerio pagando su coste». ¿Es una activada? ¿Cómo se paga el Botar? ¿Es daño?

## DAR literal citado

- `08:249-251`: plantilla de Exhumar. `08:235-239`: sin costes alternativos y con reducciones permitidas.
- `08:168-171`: un coste se paga entero o no se declara. `06` (Pasos A-E): el coste se paga en el Paso B.
- AGENTS §2: validación previa y atómica; el Botar de coste toma el tope legal e ignora las cartas protegidas.
- ECL-009 D2 (F3): se trata como Exhumar con un coste adicional, no como una activada.

## Decisión adoptada (criterio aportado por el Especialista; no es literal del DAR)

Es **Exhumar** (la carta cuenta como «carta con Exhumar», CP-054) con un **coste adicional** de Botar tres cartas, pagado en el Paso B junto con su Oro. «En tu Vigilia» es una restricción de momento (los tiempos normales de un Aliado). No es una activada: no abre Paso D propio ni se puede cancelar; es una jugada y si se Anula va al Cementerio y puede reintentarse pagando todo otra vez. Hay que poder pagarlo entero (al menos tres cartas elegibles del Castillo propio) y toda la validación precede al cobro del Oro. **El Botar del coste no es daño**: no registra `dano_hecho` ni `dano_recibido` (CP-091.3).

## Contrato técnico

Entrada con `exhumar_con_coste: {accion: "botar", n: 3, texto}`. `Game._coste_extra_exhumar` (pura), `Game._tiene_exhumar` (la cuenta como Exhumar mientras no esté silenciada), `Game._puede_pagar_exhumar_con_coste` (consulta pura: Oro B1 y Botar N con `puede_pagar_accion`; también filtra `_acciones_jugar`) y el pago de `_jugar_carta` por `pagar_accion` con un solo paquete (Oro y Botar atómicos).

## Emisor y audiencia

`Game._jugar_carta` (rama Exhumar con coste adicional), una vez por jugada pagada; `destinatarios=()`, `solo_auditoria=True`; nunca desde consultas ni al rechazar la acción.

## Pruebas

`tests/test_ecl030.py::C2Belfegor` (#014 y #047): se ofrece en la Vigilia propia, Oro y tres cartas del tope en orden, no es daño, menos de tres o sin Oro no se ofrece ni se cobra, fuera de la Vigilia propia no, silenciado no, cartas protegidas se omiten, aviso, es una jugada. Registro: [F4_ecl030](../../jugabilidad/F4_ecl030.md).

## Dudas abiertas

- Ninguna nueva: el criterio ya estaba adoptado (ECL-009 D2); este CP lo canoniza.
