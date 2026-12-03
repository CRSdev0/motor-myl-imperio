# Mecánicas y reglas confusas

Fecha de registro: 2026-09-30.

Este documento conserva las aclaraciones del especialista aportadas por el usuario, sus diferencias con una lectura literal del DAR y las consecuencias para el proyecto. Registrar un criterio no significa que ya esté implementado o probado.

## 1. Buscar una carta ajena y llevarla a Mano

### Tensión reglamentaria

Las referencias aportadas por el especialista establecen:

- **Buscar:** el destino por defecto es la Mano del controlador del efecto, salvo que se especifique otro destino (Glosario: Buscar).
- **Dueño:** es quien comenzó con la carta en su Castillo; las cartas normalmente solo pueden ir a zonas fuera del juego de su dueño (Glosario: Dueño).
- **Mano:** es una zona fuera del juego y de información privada.
- **Regla de Oro:** una habilidad que contradice explícitamente una regla tiene prioridad sobre ella.

El controlador del efecto, el dueño de la carta y el jugador cuya Mano la contiene deben tratarse como conceptos separados.

### Destino implícito

Ejemplo hipotético: A controla una habilidad que dice «Busca un Aliado en el Castillo de tu oponente», sin indicar destino. Encuentra una carta propiedad de B.

Según el criterio del especialista:

1. A realiza la búsqueda en el Castillo de B.
2. El destino por defecto sería la Mano de A, pero la regla de pertenencia impide ese movimiento.
3. La carta permanece en el Castillo de B. No se redirige a la Mano de B.
4. El Castillo de B se baraja porque fue intervenido.
5. El resto del efecto continúa en la medida de lo posible, salvo que la partida haya terminado.

La definición por defecto del glosario no constituye una instrucción explícita de carta que active la excepción de Regla de Oro.

### Destino explícito

Ejemplo hipotético: «Busca un Aliado en el Castillo de tu oponente y ponlo en tu Mano».

Según el especialista, esa instrucción explícita permite que la carta de B entre en la Mano de A por Regla de Oro:

- B conserva la propiedad de la carta.
- Fuera del juego la carta no tiene controlador; en el contrato actual del motor, `controller` permanece en `None`.
- La excepción permite el movimiento indicado; no cambia globalmente las reglas de destino por dueño.
- Los movimientos posteriores se evalúan conforme a sus propias instrucciones y reglas.

Los ejemplos anteriores son hipotéticos y no se atribuyen a una carta concreta del catálogo.

### Precedentes citados por el especialista

- **Corromper #122:** su texto explícito intercambia cartas entre Manos oponentes.
- **Altar de Moloch #144:** contempla recuperar una carta propia que está bajo posesión o control oponente.
- **Guerrillero Rodríguez #274:** restringe poner cartas en juego desde la Mano de su dueño.

Estos precedentes fueron aportados por el especialista; este registro no constituye una verificación independiente de sus textos ni de todas sus interacciones.

### Implicaciones para Buscar

- Distinguir el destino implícito de una orden explícita de mover a la Mano del controlador.
- Separar el origen, quién decide, el dueño y el destinatario del movimiento.
- Conservar `owner` al permitir una excepción explícita.
- En el caso implícito imposible, cerrar la búsqueda y barajar el Castillo intervenido en lugar de abortar toda la habilidad mediante un error técnico.
- Añadir pruebas de ambos casos y de sus continuaciones.

### Criterio aplicado en el motor

El contrato de `buscar_castillo()` distingue el destino predeterminado de una autorización textual: `permitir_mano_ajena` es `False` por defecto y un programa debe declararlo `True` solo cuando su texto ordena expresamente poner la carta en la Mano del controlador. El motor no interpreta prosa ni convierte automáticamente todo `destino="mano"` en permiso.

- Sin autorización, si se elige una carta ajena con destino Mano implícito, la carta permanece en su origen. La búsqueda termina normalmente; el Castillo realmente intervenido se baraja una vez y los pasos exteriores continúan salvo derrota.
- Con autorización, `GameState.mover()` recibe el destinatario explícito de Mano. La carta queda en la colección física de ese jugador, conserva `owner` y mantiene `controller=None`.
- La prohibición vigente de poner cartas en Mano sigue aplicándose. Un filtro que exija demostrar legalidad revela la carta; sin filtro, las identidades de la búsqueda privada siguen ocultas.
- Los programas de catálogo revisados no necesitan esa bandera: Dagon #073 busca en su propio Castillo y El Bandido Egipcio #127 envía al Cementerio las cartas del Castillo rival. No se modificó el catálogo.

Verificado por `tests/test_auditoria_buscar.py` y `tests/test_cartas_ajenas_buscar_descartar.py`, incluidas las rutas interactiva, explícita, de elección de origen, prohibición, privacidad, movimiento de la última carta y detención por derrota. El criterio de este apartado es el aportado por el especialista del proyecto; no presenta la jurisprudencia alegada como verificada independientemente.

## 2. Descartar una carta ajena que está en tu Mano

### Texto literal y tensión

La definición de Descartar contiene estas dos condiciones, según la documentación aportada:

- Poner una carta de la Mano en el Cementerio de su dueño.
- Solo pueden descartarse cartas que físicamente se encuentren en la Mano de su dueño.

Si Corromper coloca una carta de B en la Mano de A, la segunda condición, leída literalmente, excluiría esa carta del descarte de A.

### Interpretaciones expuestas

**Lectura literal estricta:** una carta ajena en la Mano de A no es una candidata legal para su descarte. Un coste no puede pagarse con ella y un efecto puede quedar sin recursos elegibles.

**Interpretación armónica propuesta como criterio final por el especialista:** puede descartarse cualquier carta físicamente en la Mano del jugador que descarta, independientemente de su dueño. La referencia al dueño determina el Cementerio de destino.

Para el proyecto se conserva esta última interpretación como criterio del especialista aportado por el usuario:

| Caso | Origen legal | Destino |
| --- | --- | --- |
| Descarte por efecto | Mano física del jugador afectado | Cementerio del dueño de cada carta |
| Descarte como coste | Mano física del pagador, cumpliendo todo el coste y su filtro | Cementerio del dueño de cada carta |
| Descarte por límite de Mano | Mano física del jugador que debe reducirla | Cementerio del dueño de cada carta |

Ejemplo: A tiene una carta de B en su Mano y la descarta. La carta sale de la Mano de A y entra en el Cementerio de B; `owner` sigue siendo B.

Se conservan las demás reglas: Descartar no toma cartas de la mesa ni del Castillo; los costes exigen pago completo; los efectos se resuelven en la medida de lo posible; el límite de Mano exige la cantidad correspondiente.

### Alcance de la fuente

El especialista afirma que la interpretación armónica corresponde a jurisprudencia arbitral oficial y que la frase restrictiva pretendía impedir descartes desde otras zonas. No aportó una referencia verificable a un dictamen arbitral que confirme esa afirmación.

Por ello, este documento distingue el **texto literal del DAR** del **criterio interpretativo del especialista utilizado como referencia del proyecto**. No presenta la jurisprudencia alegada como una fuente oficial verificada independientemente.

### Implicaciones para Descartar

- Validar la presencia física en la Mano del jugador que descarta, no exigir que ese jugador sea también el dueño.
- Aplicar el mismo criterio a efectos, costes y descarte por límite.
- Mantener el destino al Cementerio del dueño original.
- Revisar la consulta de pagabilidad, las candidatas, la selección y la ruta común de descarte.
- Probar Manos mixtas y Manos compuestas únicamente por cartas ajenas, incluidos filtros, azar, costes y límite.
- Mantener la atribución del jugador que descarta separada de la propiedad de las cartas y de la fuente causal del efecto.

### Criterio aplicado en el motor

Las tres rutas de Descartar (efecto, pago de coste y límite de Mano) usan como origen la colección física de la Mano del jugador que descarta, sin exigir `carta.owner == jugador`. La ruta común mueve cada instancia al Cementerio de su dueño original, sin cambiar UID ni owner. El pago síncrono conserva selección explícita y filtro, exige el coste entero y valida antes de gastar Oro; la consulta de pagabilidad sigue siendo pura. Las elecciones privadas y la atribución de la notificación conservan por separado jugador afectado y fuente causal.

Verificado con Mano mixta y Mano solo de cartas ajenas creadas mediante la búsqueda autorizada, además de efectos, coste filtrado, coste insuficiente, límite exacto, localización física y unicidad de UID en `tests/test_cartas_ajenas_buscar_descartar.py`. La jurisprudencia arbitral alegada no se verificó independientemente; el proyecto implementa la interpretación armónica aportada por el especialista.

## 3. Fuentes y alcance del proyecto

- DAR local: `docs/dar/DAR_General_2026-04.txt`.
- Consulta y respuesta sobre Buscar en Castillo rival: aportadas por el usuario en esta conversación.
- Aclaración sobre Descartar cartas ajenas: `C:/Users/Zek/.codex/attachments/24c4394d-794c-408c-8c98-8b18169e4c8d/Texto pegado.txt`.
- Información inicial del especialista sobre Buscar: `C:/Users/Zek/.codex/attachments/8c7bd710-a788-4cf3-bcb0-bed85a2dc6f7/Texto pegado.txt`.
- Dictamen del especialista sobre cartas que están siendo jugadas: `C:\Users\Zek\.codex\attachments\96847a0a-ff62-4fd0-b6ab-8b083221428a\Texto pegado.txt`.

El usuario excluyó el Mazo Soporte del alcance actual del proyecto. Su ausencia no debe considerarse un requisito pendiente para cerrar Buscar dentro de ese alcance.

Este documento separa el criterio interpretativo aportado de las reglas leídas en el DAR. Las notas de estado se actualizaron para reflejar la implementación y pruebas de esta etapa; no se modificó el catálogo.

## 4. Cartas que se están jugando y permanecen en su origen (DAR 6.34-36 y dictamen del especialista)

### Regla literal del DAR
- **DAR 6.34-36:** Cuando una carta se juega desde una zona fuera del juego (o privada/pública), no se traslada anticipadamente a un limbo inexistente. Permanece físicamente en su zona de origen mientras resuelve su efecto.
- Al terminar la resolución, va a su destino final (normalmente Cementerio de su dueño, salvo que su efecto la mueva o declare otro destino).

### Duda reglamentaria
Si un Talismán se juega desde el Castillo y permanece allí físicamente mientras su efecto resuelve:
- ¿Qué ocurre si su programa ejecuta `robar` sobre su propio Castillo? ¿Se roba a sí mismo, se omite o es una combinación prohibida?
- ¿Qué ocurre si su programa ejecuta `buscar` sobre su propio Castillo? ¿Puede encontrarse a sí mismo?
- ¿Qué ocurre si el Castillo se queda sin cartas mientras el Talismán aún no ha ido al Cementerio?

### Criterio interpretativo recibido del especialista
Aportado por el usuario (no constituye verificación arbitral independiente oficial):
1. La carta que se está jugando (`jugandose=True`) está protegida frente a interacciones ordinarias (DAR 6.34-36).
2. Si está en el tope del Castillo y debe Robar: no se roba a sí misma, se omite y se toma la siguiente carta legal en orden sin extraer ni reordenar la protegida.
3. Una búsqueda ordinaria no puede encontrarla ni seleccionarla mientras se está jugando (excluida de candidatas, selecciones explícitas y revalidaciones).
4. Sigue contando físicamente para comprobar si el Castillo está vacío. Si es la única carta, Robar intenta ejecutarse y obtiene 0 cartas sin causar derrota inmediata en ese momento.
5. Al finalizar y completar la jugada, el Talismán es trasladado físicamente a su destino reglamentario (Cementerio/Destierro). Si en ese instante el Castillo queda físicamente en 0 cartas, se declara la derrota inmediata.
6. La protección es a nivel de instancia (`puede_interactuar()`): movimientos ordinarios se rechazan, pero el cierre reglamentario (`cierre_jugada=True`) o efectos con autorización expresa (`autorizar_siendo_jugada=True`) pueden interactuar con ella.
7. Los demás verbos que operan sobre el Castillo (`botar`, `mirar`, `mostrar`, `barajar`, `desterrar`, `mover_castillo`) conservan su bloqueo preventivo en la prevalidación hasta contar con dictámenes reglamentarios específicos. *Actualización 2026-10-06:* para `mostrar` el bloqueo se levanta por [ECL-002](criterios_provisionales/especialista_claude/ECL-002_mostrar_recorrido_carta_protegida.md) / [CP-039](criterios_provisionales/CP-039_mostrar_omite_protegidas_baraja_en_huecos/caso.md) (dictamen de IA adoptado provisionalmente por el director por delegación del usuario; no es criterio del especialista histórico).
8. En todas las rutas de costes (`desterrar`, `descartar`, `destruir`, `barajar`, `botar`), las cartas protegidas por estar siendo jugadas no pueden ser seleccionadas, no cuentan para verificar si un coste es pagable y son excluidas de las candidatas tanto en la consulta pura (`puede_pagar_accion()`) como en el pago (`pagar_accion()`). El cobro de Oro ocurre siempre después de validar la legalidad íntegra de la acción de coste (DAR 7.1).
9. **Costes de Barajar de Mano:** Exigen validación estricta de `Coste.seleccion` (`_seleccionar_barajar`). No sustituyen cartas inválidas ni protegidas mediante azar (RNG). Una selección explícita inválida o protegida invalida todo el pago y previene el débito de Oro.
10. **Dictamen del especialista sobre Costes desde el tope del Castillo (`botar` y `desterrar`, DAR 6 y 8):**
    - **Inmunidad de la carta «siendo jugada» (DAR 6.34-36 y Glosario 08_glosario.md:334-338):** Una carta que se está jugando desde el Castillo (`jugandose=True`) permanece en su zona de origen sin ser interactuable. «Interactuar» incluye expresamente utilizarla como coste o condición para realizar una acción. Por tanto, no es un recurso consumible para pagar desterrar o botar.
    - **Tope Físico vs. Tope Legal Disponible (La regla del recurso, DAR 08_glosario.md:146-148):** El Castillo es una reserva de recursos. Las acciones de sistema que operan sobre el tope (Robar, Botar, Desterrar del tope) no evalúan la carta protegida, sino la primera carta elegible y disponible de dicha zona. La presencia física de la carta protegida no congela la zona ni actúa como una barrera.
    - **Paralelismo con la Mano:** Análogamente a cuando se juega un Talismán desde la Mano con coste adicional de descartar de Mano (donde el Talismán no puede descartarse a sí mismo pero la Mano no está bloqueada para descartar otra carta legal), en el Castillo el coste salta la carta protegida y toma las cartas subsiguientes.
    - **Cálculo de pagabilidad (DAR 07_habilidades.md:8-10 y 08_glosario.md:168-171):** Si el Castillo tiene $C$ cartas físicas (incluyendo la protegida), las disponibles son $C - 1$.
      - Si $C - 1 \ge N$: el coste es totalmente pagable. Se omite la carta protegida y se botan/destierran las $N$ cartas siguientes del Castillo.
      - Si $C - 1 < N$: el coste es impagable (los costes no admiten pago parcial) y la acción se rechaza íntegramente antes de cobrar recursos o debitar Oro.
    - Criterio registrado como dictamen aportado por el usuario; no se le atribuye verificación oficial independiente. Implementado en D27 y verificado en `tests/test_costes.py` (C15).
11. **Costes de Botar desde el Castillo y validación de `Coste.seleccion`:**
    - Botar consume obligatoriamente las primeras $N$ cartas legalmente disponibles del tope del Castillo (DAR Glosario: «Botar»).
    - La selección explícita (`Coste.seleccion`) no es un mecanismo de elección libre ni puede reordenar las cartas del mazo:
      - Si `Coste.seleccion` es `None`: el motor determina y consume automáticamente las $N$ primeras cartas disponibles en orden del Castillo.
      - Si `Coste.seleccion` se suministra: debe contener exactamente $N$ UIDs enteros estrictos (sin coerción de tipos), sin duplicados, y su conjunto debe coincidir exactamente con los UIDs de las $N$ cartas del tope legal disponible. Cualquier discrepancia (UID duplicado, omisión de una carta del tope, inclusión de una carta más profunda, carta protegida o inexistente) invalida íntegramente el pago antes de debitar Oro.
      - El traslado físico al Cementerio preserva siempre el orden físico original del Castillo, independientemente del orden de los UIDs suministrados en `Coste.seleccion`.
      - Verificado en `tests/test_costes.py` (C16).


## Registro retrospectivo de procedencia (2026-10-05)

Por instrucción del usuario, las consultas e interpretaciones anteriores se atribuyen retrospectivamente al Especialista A y se incorporan al [registro maestro](criterios_provisionales/README.md) y sus fichas. No se aportó un informe de fuentes dedicado para esta incorporación; referencias y adjuntos históricos de este documento se conservan. Los casos CP-001–003 mantienen la autoría del Especialista C. Este inventario documental no modifica reglas del motor ni certifica pruebas nuevas.
