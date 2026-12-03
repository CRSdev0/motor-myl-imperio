# ECL-017 — Disparadas nacidas durante efectos y durante el pago de costes
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-12. Interpretación de IA; no ruling oficial.
Consulta origen: dudas 1, 3 y 4 de `Documentacion/jugabilidad/F3_ecl016.md` §3; nota del implementador sobre `solo_si_hay_respuesta` (ECL-016).

## Pregunta
1. ¿«Al terminar el efecto» (ECL-016 Q2 / CP-057) significa al terminar el verbo concreto que provocó la disparada o al terminar el programa completo de varios pasos?
2. Una disparada nacida al pagar un coste (p. ej. «Descarta una carta»), ¿cuándo se declara?
3. Dos disparadas del mismo evento en una sola carta, ¿forman un bloque que su controlador ordena?
4. Nota del implementador: ¿tiene implicaciones reglamentarias?

## Fuentes consultadas (archivo:líneas; texto de carta con número)
- `docs/dar/secciones/07_habilidades.md:4-14` (7.1), `:45-65` (7.3, pasos A-E), `:66-71` (7.4), `:83-88` (7.5).
- `docs/dar/secciones/06_jugar_cartas.md:9-39` (pasos A-E de jugar una carta).
- `docs/dar/secciones/05_fases.md:95-106` (C4.a-d).
- `docs/dar/secciones/08_glosario.md:572-599` (Anexo 2: Jaculus/Gran Khopesh; Bifrost/Rugido/Seiryu).
- Cartas: #009 y #027 Satanás («Cuando sea Descartado por un Aliado, cada jugador Bota tres cartas»); #072 Remiel («Cuando ataca, tu oponente Descarta una carta de su mano. Una vez por turno, cuando una carta sea Descartada, busca…»).
- Criterios: F3_adopciones (ECL-015 Q1/Q2, ECL-016 Q1/Q2), CP-057, CP-037, CP-038, CP-001, F1_adopciones (Q12, cada disparada con su Paso D), ECL-006 (contrato 4), ECL-004.

## DAR literal (citas breves)
- 7.3 / 6: «B. Pagar los posibles costes…»; «C. Se disparan y resuelven todas las habilidades disparadas del jugador activo… Luego… del jugador oponente» (`07:55-60`; `06:13-25`).
- 6: con «Juega un Aliado y Roba una carta», se roba «luego del paso E de jugar el Aliado» (`06:37-39`).
- Anexo 2, secuencia de habilidades: las disparadas por el uso de una habilidad se usan «en medio de la primera habilidad», en su paso C (`08:572-586`).
- Anexo 2, secuencia de cartas jugadas: Bifrost juega Rugido; Rugido juega Seiryu y luego destierra; «cuando se haya resuelto completamente el Talismán se termina de resolver Bifrost, Robando dos cartas…». «Finalmente, se dispara la habilidad de Seiryu por haber entrado en juego» (`08:589-599`).
- 7.4: el jugador activo «debe declarar todas las habilidades disparadas que utilizará… y utilizarlas en el orden que quiera» (`07:66-71`).
- 7.5: las habilidades se usan una vez por turno salvo indicación (`07:83-84`).

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)
- ECL-015 Q1 (usuario): declaración, APNAP, ORDEN con dos o más y un Paso D por disparada. **Se respeta.**
- ECL-016 Q1 (combate, C4.d): **se respeta.** Este dictamen no afecta al combate.
- ECL-016 Q2 (usuario) / CP-057, decisión: la nacida se declara «al terminar ese efecto» y se usa antes que las pendientes. **Se respeta.** Solo se precisa qué es «ese efecto».
- **CP-057, contrato técnico (nota «Alcance real: verbo»): conflicto.** Choca con el Anexo 2 y con la frontera de contenedor que ya aplican CP-037 y CP-038 (Mostrar/Buscar: ETB tras el cierre del contenedor, `08:591-599`). Hay que elevarlo.
- ECL-006, contrato 4: las disparadas por el propio uso van en el Paso C de esa tarea. **Se respeta** y se extiende a las nacidas del coste (Q2).

## Interpretación y razonamiento
**Q1.** El ejemplo de Bifrost lo resuelve casi literalmente. Seiryu entra durante un efecto anidado (el de Rugido, dentro del de Bifrost). Después del verbo que lo hizo entrar todavía se resuelven otros pasos: el destierro de Rugido y el robo y la conversión de Bifrost. Solo «finalmente» se dispara Seiryu. Por tanto, la frontera no es el verbo, ni siquiera el efecto interior. Es el término completo del efecto en resolución más externo: el Paso E entero de la habilidad o de la carta (programa de varios pasos con «y luego», incluido el envío del Talismán al Cementerio). El ejemplo es de entrada (ETB). Extenderlo a salida, Botar o descarte es analogía, pero el Anexo lo presenta como la lógica general de las secuencias.
Se distinguen dos clases de disparadas:
- Las nacidas del **uso o la jugada** («cuando juegues/utilices», y por Q2 las del coste) se resuelven en el Paso C de esa jugada, aunque esté anidada.
- Las nacidas de **cambios de estado del efecto** (entrar, salir, Botar, Descartar por efecto) esperan al final del efecto más externo.
Con ello CP-057 se mantiene: si A es una disparada del bloque, «el efecto más externo» es el Paso E de A, y Z se usa al terminar A y antes que B.

**Q2.** El orden A-E es literal: el paso C llega después de pagar los costes en B y dispara «todas» las disparadas. Una observadora que nace al descartar como coste no puede declararse en mitad de B, porque los costes se cumplen «en su totalidad» (`07:9`) y no hay paso de disparo dentro de B. Se declara en el paso C de esa misma jugada o habilidad, en el mismo bloque APNAP que sus disparadas por uso, antes del Paso D y del efecto. Si quien paga es una disparada de un bloque, lo hace en el Paso C propio de esa disparada, anidado antes de la siguiente pendiente. Que «todas» incluya las nacidas del pago es una inferencia directa, no una mención expresa.

**Q3.** El 7.4 habla de habilidades, no de cartas, y la cuota de uso del 7.5 también va por habilidad. Dos habilidades disparadas de una carta por el mismo evento son dos disparadas simultáneas del mismo controlador: van en su bloque y él elige el orden. Si el texto es una sola habilidad con varias partes, no hay dos disparadas.

**Q4.** El orden daño al Castillo → salida coincide con C4.c → C4.d (`05:99-106`). Que cambie el `tp` registrado no tiene consecuencias reglamentarias. Sin dictamen.

## Respuesta
1. La disparada nacida durante un efecto (fuera del combate) se declara **al terminar el efecto completo en resolución más externo**: el Paso E entero de la habilidad o carta, con todos sus pasos y el cierre del Talismán. No se declara al terminar el verbo. En «Destruye X y luego roba 2», primero se roba y después se declara la salida de X. Las disparadas por uso o jugada de cartas anidadas siguen yendo en el Paso C de esa jugada. Dentro de un bloque, la nacida se usa al terminar el efecto de su disparada madre y antes que las pendientes (CP-057).
2. Se declara en el **paso C** de la jugada o habilidad cuyo coste se pagó: tras completar todo el pago (B), junto con las disparadas por el uso, en APNAP (cada una con su Paso D) y antes del Paso D y del efecto de la jugada. No se declara en mitad del pago.
3. **Sí.** Forman un bloque y su controlador los ordena (ORDEN). La cuota de uso es por habilidad.
4. Sin implicaciones.

## Confianza: Q1 media-alta (el ejemplo de Bifrost es expreso, la extensión a otros eventos es analogía); Q2 alta en el momento (orden A-E literal) y media en que «todas» incluya las nacidas del pago; Q3 alta; Q4 alta.

## Alternativas descartadas y riesgo si fueran las correctas
- **Q1, verbo (contrato actual de CP-057):** contradice que Seiryu se dispare después del robo de Bifrost. Si fuera la correcta, CP-037 y CP-038 serían incoherentes con ella.
- **Q1, efecto interior y no el más externo:** el ejemplo lo descarta, porque Seiryu espera también al resto de Bifrost.
- **Q2, en mitad del pago:** rompe la atomicidad del coste (7.1, AGENTS §2.2) y no tiene paso que la ampare.
- **Q2, tras el efecto (Paso E):** contradice que el paso C esté antes que D y E.

## Contrato técnico sugerido para el motor (no normativo)
- **Q1 (el motor debe cambiar):** las salidas (y los futuros Botar, descarte por efecto y entrada al Cementerio) que nacen en un Paso E se capturan en el alcance del contenedor más externo en resolución. Para ello se reutiliza el mecanismo de `_alcance_mostrar_diferido` / `_preparar_etb_lote` (CP-037/038) en lugar de despachar al cerrar `_lote_salidas_destruccion`. Se despachan en un bloque APNAP al cerrar ese contenedor: fin de programa y Talismán ya en el Cementerio. Si el contenedor es una disparada del bloque, el despacho va antes de la siguiente tarea pendiente. Las salidas y los ETB nacidos en el mismo efecto van en un único bloque. La derrota (D17) corta todo, sin despacho. Hay que actualizar el contrato de CP-057 y sus pruebas.
- **Q2 (el motor debe cambiar):** durante el pago (Paso B, `pagar_coste…`) las observadoras de `descarte` se capturan sin despacharse. En el Paso C de la jugada o habilidad se unen a las disparadas por uso en un solo bloque APNAP con ORDEN, y luego se abre el Paso D de la jugada. La consulta sigue siendo pura. Un fallo posterior no devuelve el coste.
- **Q3:** no requiere cambios (es el comportamiento actual).

## Casos de prueba sugeridos (entrada → resultado esperado)
1. Programa «Destruye X; luego roba 2». X tiene salida «Roba 1» → orden del log: destruir, robo ×2, `salida_dispara` de X, robo 1.
2. Talismán «Destierra X y Baraja Y». X e Y tienen salida → ambas en un solo bloque tras el cierre del Talismán (que ya está en el Cementerio), con ORDEN si son del mismo controlador.
3. Bloque A, B. El efecto de A destruye Z (salida) y luego roba → A termina entero, después Z y después B (CP-057).
4. Jugada anidada en un programa (estilo Bifrost): el ETB de la carta anidada se declara tras el último paso del programa exterior.
5. Habilidad con coste «Descarta una carta». Se descarta una carta con observadora #072 → la observadora se declara después de completar el pago y antes de la ventana o Paso D de la habilidad. Ningún evento de la observadora queda entre los eventos del pago.
6. Igual que el 5, con observadoras de ambos jugadores → APNAP en ese Paso C, y luego el Paso D de la habilidad.
7. Un coste con descarte de dos cartas que activan dos observadoras del mismo jugador → una sola ORDEN después del pago completo.
8. Una carta sintética con dos habilidades «cuando ataca» → ORDEN para su controlador, con un Paso D cada una.
9. Remiel ataca. Su disparada de ataque hace descartar al oponente → la observadora de descarte de Remiel se declara al terminar ese efecto, antes de las demás disparadas de ataque pendientes.

## Preguntas que solo el usuario puede decidir (si las hay)
1. **Conflicto:** el contrato de CP-057 («efecto = verbo») frente a este dictamen y CP-037/038 («contenedor completo»). ¿Se cambia CP-057 a la frontera de contenedor? Es un cambio estructural del despacho de salidas.
2. Q2 cambia el momento de despacho de las observadoras de descarte durante un coste (paso C en vez de en el momento del descarte). ¿Se adopta?
3. Observación fuera de consulta: si un descarte como coste de la habilidad de un Aliado cuenta como «Descartado por un Aliado» (#009/#027). No se dictamina aquí.
