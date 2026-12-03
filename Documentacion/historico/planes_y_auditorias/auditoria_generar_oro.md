# Auditoría final de Generar Oro

Fecha: 2026-10-02. Alcance: cláusulas de generación de Oro transcritas en `myl_vigilantes_cards.csv` para la edición local AyD Vigilantes, y la cobertura del recurso genérico. Los fragmentos de carta de esta matriz son texto local, no texto del DAR. No se conectan programas ni se altera `completo_carta`.

## Criterio de clasificación

- **A — Recurso:** compatibilidad de gasto o duración del crédito virtual.
- **B — Disparador/condición:** evento, ventana, modo o requisito que decide cuándo se genera.
- **C — Integración:** ejecución de una habilidad concreta del catálogo.

Una carencia B o C no significa que falte la representación del recurso A. `datos/habilidades_6b.json` clasifica habilidades y no demuestra ejecución. En `datos/programas_6b.json` no hay programas positivos que invoquen `generar_oro`; sí existe la prohibición de generación de Mar de Azufre (#174).

## Inventario de cláusulas locales

| Carta(s) | Texto local relevante | Restricción del crédito | Duración | Representación y prueba | Carencia o duda |
|---|---|---|---|---|---|
| Chamuel #005/#078 | «generar un Oro para jugar Tótem» | Tipo `Tótems` | `fin_turno` | Etiqueta histórica por tipo; `test_generar_oro.py`, juego ordinario | **B/C:** modo alternativo tras Robar y condición de Vigilia/una vez por turno no están conectados como habilidad de estas cartas. |
| Lucifer #008/#017/#035 | «generar un Oro para Aliados» | Tipo `Aliados` | `fin_turno` | Tipo y filtro de pago; `test_generar_oro.py` | **B/C:** elección alternativa con Descartar y límite de uso son programa de carta pendiente. |
| Satanás #009/#027 | «genera un Oro para Aliados por el turno» | Tipo `Aliados` | `fin_turno` (duración ordinaria) | Tipo y expiración ordinaria; suites `test_generar_oro.py` y `test_generar_oro_expiracion.py` | **B/C:** secuencia alternativa tras Subir/Botar/Robar y condición de turno no están conectadas. El texto «por el turno» local no se presenta como duración adicional al vencimiento ordinario. |
| Asmodeus #013/#093 | «genera un Oro» | Oro libre | `fin_turno` | Oro libre; `test_generar_oro.py` | **B/C:** ventana de activación y Desterrar cartas son efectos concretos pendientes. |
| Juicio de Vigilantes #037 | «Si es Anulado, genera dos Oros» | Dos unidades de Oro libre | `fin_turno` | Cantidad por lote y veto; `test_generar_oro.py` | **B/C:** disparo por Anulación y secuencia de Robar no conectados. |
| Sariel #051 | «genera un Oro para jugar Aliados. Puedes usar ese Oro hasta el comienzo de tu próximo turno» | Tipo `Aliados` | `comienzo_proximo_turno` | Contexto de tipo y vencimiento local del beneficiario; `test_generar_oro_expiracion.py` | **B/C:** límite «una vez por turno» y habilidad de Sariel no conectados. El texto es referencia local, no evidencia normativa independiente. |
| Clamor de los Justos #098 | «Armas y/o Caballeros de coste 2 o más» | OR entre tipo `Armas` y raza impresa `Caballero`, AND coste impreso mínimo 2 | `fin_turno` | `cualquiera_de` con alternativas singleton tipo/raza y límite AND; `test_generar_oro_auditoria_final.py::test_oro_armeria_o_caballero_combina_alternativas_con_coste` | **B/C:** elección de modos condicionada por raza controlada e integración de Clamor no conectadas. La lectura de Caballero como raza impresa se basa en la transcripción y el campo de raza del catálogo; no se convierte en tipo de carta. |
| Legión Demoníaca #099 | «jugar Aliados de coste 3 o más» | Tipo `Aliados` AND coste impreso mínimo 3 | `fin_turno` | Restricción compuesta y contexto impreso/efectivo separados; `test_generar_oro.py::test_restriccion_compuesta_usa_tipo_y_coste_impreso_con_and` y suite de auditoría final | **B/C:** elección según Dragón controlado y resolución de modos no conectadas. |
| Legión Celestial #100 | «jugar Tótem» | Tipo `Tótems` | `fin_turno` | Restricción por tipo; `test_generar_oro.py` | **B/C:** elección según Eterno controlado y modos alternativos no conectados. |
| Cetro Demoníaco #109 | «genera un Oro» | Oro libre | `fin_turno` | Oro libre y consumo compatible; `test_generar_oro.py` | **B/C:** activación y efectos simultáneos de Cetro no conectados. |
| Ángel Raziel #123 | «generar un Oro para Tótem de coste 2 o más» | Tipo `Tótems` AND coste impreso mínimo 2 | `fin_turno` | Restricción compuesta; `test_generar_oro.py` | **B/C:** elección frente a Buscar y límite de uso no conectados. |
| Puerta del Firmamento #143 | «generar un Oro para Tótem de coste 2 o más» | Tipo `Tótems` AND coste impreso mínimo 2 | `fin_turno` | Restricción compuesta y contexto a través de Buscar → jugar; `test_generar_oro.py` y `test_generar_oro_auditoria_final.py` | **B/C:** ventana de Vigilia, alternativa de Buscar y límite de uso no conectados. |
| La Última Bestia #250 | «si no lo jugaste desde tu mano, genera un Oro para jugar Aliados» | Tipo `Aliados` | `fin_turno` | Tipo; la restricción no se infiere de dónde entró la fuente; suite de auditoría final comprueba que habilidades no heredan contexto desde la fuente | **B/C:** condición de entrada desde zona distinta de Mano e integración del ETB no conectadas. |
| Acabar la Esperanza #277/#293 | «Si es Anulado, genera un Oro» | Oro libre | `fin_turno` | Oro libre y cobro; `test_generar_oro.py` | **B/C:** disparador de Anulación y efecto de Robar no conectados. |
| Mar de Azufre #174 | «No se puede generar Oros» | No genera crédito; es un veto a la acción positiva | No aplica | Prohibición registrada; `test_generar_oro.py::test_bloqueo_positivo_valido_no_agrega_credito` y no-op `n=0` | El veto no equivale a una restricción de uso del crédito. La auditoría no expande las otras prohibiciones de Mar de Azufre. |

El inventario agrupa 14 diseños que generan Oro y una carta con veto, incluidos los números de impresión indicados. Trono del Cielo #025/#065 aparece en el texto local al referirse a que el oponente «generó o puso en juego» Oro; no genera Oro y por eso no es una fila positiva.

## Contrato genérico certificado

El recurso admite Oro libre, tipos individuales o alternativos, restricciones de coste impreso y el OR declarativo de tipo/raza impresa. `cualquiera_de` acepta una lista no vacía de objetos singleton `{"tipo": ...}` o `{"raza": ...}`; los miembros son alternativas OR, y cada límite de coste presente se combina con ese conjunto usando AND. Solo se aceptan tipos y razas impresas registrados. Raza no es tipo, y una raza de la fuente de una habilidad no aporta contexto al coste.

La consulta de pagabilidad, el pago, la asignación interactiva, el juego ordinario, Buscar → jugar, la activación y el componente de Oro de Subir propagan categoría, coste impreso y raza impresa de la carta efectivamente jugada. El coste impreso decide compatibilidad; el coste efectivo decide el importe. Se comprobó compatibilidad estratégica, créditos equivalentes sin elección artificial, elección entre restricciones distintas, expiración antes/después del vencimiento, Oro virtual prioritario, consulta pura y validación previa a cobro.

La detección de unicidad/ambigüedad busca como máximo dos asignaciones completas, sin enumerar el espacio combinatorio entero. La elección interactiva conserva las asignaciones estratégicas legales que debe ofrecer al jugador; no ordena ni escoge estratégicamente en su lugar.

## Resultado y límites

**A:** no se encontró una restricción de recurso o duración en las cláusulas locales positivas que falte en el contrato implementado. Se cubren `fin_turno` y `comienzo_proximo_turno`; otras duraciones no están certificadas. La gramática cubre las restricciones que aparecen en el inventario, no relaciones futuras arbitrarias.

**B:** siguen pendientes ventanas, eventos, condiciones de entrada/Anulación, elecciones modales y condiciones como «según la raza que controles». No se derivan de clasificadores.

**C:** no se conectó ninguna de las habilidades positivas listadas ni se modificó `completo_carta`. El recurso genérico se cierra bajo la gramática y duraciones declaradas; las habilidades del catálogo, sus ventanas y la alineación universal del motor con el DAR siguen fuera de ese cierre.

La interpretación de «Armas y/o Caballeros» como tipo `Armas` OR raza impresa `Caballero`, con coste impreso >=2 aplicado a ambas alternativas, es una representación de la cláusula local a partir del catálogo y los filtros existentes. No se presenta como dictamen oficial independiente.
