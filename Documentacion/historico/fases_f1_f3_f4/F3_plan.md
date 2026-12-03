# F3: mecánicas faltantes (plan)

Plan elaborado por un sub agente planificador sobre `4a662c6` y adoptado por el director el 2026-10-06. Las líneas citadas son aproximadas.

## Hallazgos previos

- **Referencias mal etiquetadas.** El «D11» que algunos documentos citan para silenciar no corresponde: D11 en `02_decisiones.md:216` trata de verbos desconocidos. Las reglas de silenciar son `DICTAMEN_02` D13.1–13.5, y D11.1 (Bandido Egipcio) solo sirve como plantilla de infraestructura. CP-025 cita «Behemot Colosal #052», pero es #067; la #052 es Beleth.
- **Defecto latente.** `GameState.agrupar` ignora «no puede ser agrupado» (#082, #108, #144). Contradice DAR `08_glosario.md:3-8`.
- **Accesos dispersos.** El tipo de carta se lee de `CardDef` en unos 110 sitios y las keywords de `texto_flags` en unos 14. Para no tocar todos, se introducen accesores centralizados: `tipo_efectivo` y `keywords_efectivas`.

## Diseño

- **Infraestructura común:** `CardInst.efectos_temporales` (clave, fuente, expiración, datos). Se purga en `mover` y expira en los mismos puntos de turno que el Oro virtual.
- **perder_habilidad:**
  - `continuas.silenciada()` combina los efectos de la instancia con las declaraciones continuas que la silencian.
  - La consultan `puede_activar_habilidades`, `puede_disparar_habilidades`, `auras_de`, `restricciones_activas` y `keywords_efectivas`.
  - Un control anti-bucle sigue DAR 7.2, usando `identidad_copia` como orden de entrada.
  - Una carta que «entra sin habilidad» la pierde antes de capturar su ETB.
- **convertir:**
  - `CardInst.conversion` guarda el nuevo tipo, la Fuerza (por defecto se conserva, CP-025), la habilidad (conserva, sin habilidad o concedida), la raza y la expiración.
  - `tipo_efectivo` se usa solo en juego. `CardDef` nunca se muta.
  - Se agrega el filtro `sin_habilidad`.
  - «Convertir al resolver» se modela como `destino_final` del Talismán.
- **exhumar:**
  - `exhumables(jugador)` se ofrece en `_acciones_jugar` con `via_exhumar`, que no relaja los tiempos de juego.
  - El marco lleva `MarcoJugada.exhumada`: un Talismán exhumado va a Destierro, incluso si fue anulado.
  - No admite coste alternativo.
- **jugar sin coste:**
  - Verbo `jugar` independiente de Buscar.
  - Azazel se ofrece como `Action.jugar(sin_coste=True)`.
  - El marco lleva `MarcoJugada.sin_coste_impreso`.
- **agrupar:**
  - `agrupar_carta(inst)` agrupa una carta concreta.
  - El bucle de agrupación respeta «no agrupable».
  - Verbo `agrupar` por efecto.
- **prevenir:**
  - Se habilita la categoría de respuesta `prevenir`, con su lista de eventos.
  - El marco lleva `prevenciones`. En el Paso E se omite solo la parte prevenida, como en CP-041.
  - «No puede ser prevenido» funciona como inmunidad del marco.

## Etapas

| Etapa | Alcance | Criterio de cierre |
| --- | --- | --- |
| 0 | `efectos_temporales`, `keywords_efectivas` | Equivalencia por huella al 100 % |
| 1 | Silenciar una instancia (#212, #134, #138) | Pasan D13.2 y D13.4 |
| 2 | Silencio continuo, anti-bucle y entrar sin habilidad (#202, #191, #234, #193) | El ejemplo de DAR 7.2 se resuelve bien |
| 3 | Agrupar por efecto y «no agrupable» | La Agrupación natural respeta el bloqueo |
| 4 | Exhumar | Un Talismán exhumado y anulado va a Destierro; sin coste alternativo; tiempos normales |
| 5 | Jugar sin coste generalizado y Azazel | #116, #174 y #208 conviven; la consulta es pura. **Hecha** (2026-10-12, [F3_etapa_5](F3_etapa_5.md)) |
| 6 | Convertir en juego y `sin_habilidad` | Se cumple CP-025; `CardDef` intacto. **Hecha** (2026-10-12, [F3_etapa_6](F3_etapa_6.md)) |
| 7 | Convertir con habilidad concedida, temporal o al resolver | Expira correctamente; la carta queda en la zona correcta |
| 8 | Prevenir (requiere F1 completo) | Prevención parcial por objetivo, consulta pura |
| 9 | Cierre: fuzz, auditor y trazabilidad | Todo en verde |

## Dudas enviadas al Especialista Claude

- **ECL-008:** D1, D4, D5, D6 y D11 (silenciar, convertir y agrupar).
- **ECL-009:** D2, D3, D7, D8, D9 y D10 (exhumar, jugar sin coste y prevenir), más F1 Q14–Q16.

## Cartas de prueba por etapa

| Etapa | Cartas |
| --- | --- |
| 1 | #212, #134, #138 |
| 2 | #202, #191, #234, #193, #063 |
| 3 | #124, #206, #144, #082, #061 |
| 4 | #068, #242, #241, #277/#293, #135, #096, #190, #240, #121, #264 |
| 5 | #133, #116, #174, #208, #094, #095, #247, #245, #177, #105, #211, #272/#290 |
| 6 | #181, #232, #180, #143, #097, #090, #067 |
| 7 | #151, #152, #288, #289, #275, #263, #087, #136 |
| 8 | #041, #280, #023/#059, #276/#291, #008/#017/#035, #022/#044, #131, #268, #228, #088, #278/#295 |
