# ECL-019 — Objetivos en el Paso A: partes sin objetivo, disparadas sin candidatas y objetivo que coincide con el coste
Especialista: Especialista Claude (sub agente de IA). Fecha: 2026-10-12. Interpretación de IA; no ruling oficial.
Consulta origen: `Documentacion/jugabilidad/F3_u1_objetivos.md`, «Dudas» 1, 2 y 4 (U1 / ECL-013 Q1; CP-060).

## Pregunta
1. #144 Magog: ¿se puede activar sin un Aliado legal para robar igualmente? ¿Influye «puedes» frente al imperativo? Regla general para habilidades con varias partes donde solo una tiene objetivo.
2. Disparada obligatoria sin candidatas en el Paso A (CP-060): ¿se utiliza igualmente (abre Paso D y aplica el resto) o no se utiliza? ¿Cambia si toda la habilidad depende del objetivo?
3. #233 Miguel Grau: ¿puede elegirse a sí misma como objetivo de «Destruir» si el coste la Baraja? Orden A (objetivos) → B (costes).

## Fuentes consultadas (archivo:líneas; texto de carta con número)
- `docs/dar/secciones/07_habilidades.md:8-14` (costes y condiciones en su totalidad; efectos en medida de lo posible), `:46-49` (requisitos para utilizar una habilidad), `:50-56` (Pasos A y B), `:65` (utilizada de A a E), `:67-71` (7.4, disparadas simultáneas).
- `docs/dar/secciones/08_glosario.md:101-103` (copia distinta al cambiar de zona), `:290-295` (Hasta; objetivos en A), `:375-386` (Mover; Objetivo), `:420-421` (Redirigir), `:630-651` (Resolver en la medida de lo posible: Mandjet, Goetia, caso particular fuera del juego).
- `docs/dar/secciones/00_cambios_recientes.md:7-10` (cambios de zona fuera del juego en medida de lo posible).
- Cartas (`myl_vigilantes.sqlite`): **#144 Magog** (Tótem, 3): «En tu Vigilia, una vez por turno, elige un Oro para que no pueda ser agrupado el próximo turno. / Una vez por turno, puedes Destruir un Aliado de coste 3 o menos y Robar una carta.» **#233 Miguel Grau** (Aliado, 1): «… / Puedes Barajarlo para Destruir una carta de coste 2 o menos. / …». **#134 Azrael** (Aliado, 1): «Cuando entra en juego, un Aliado oponente pierde su habilidad y no puede salir del juego hasta tu próximo turno. Busca un Aliado en cada Castillo y ponlo en el Cementerio. …». **#249 Ángel Samyaza**: «Cuando entra o sale del juego, Destierra una carta oponente que no sea Oro.» Sin fe de erratas para estas cartas.

## DAR literal (citas breves)
- `07:46-49`: «se debe cumplir que esta pueda resolver su efecto en alguna medida, más de un 0%. Además, las condiciones específicas de la carta deben cumplirse, por ejemplo, que existan los objetivos necesarios». Se refiere a «la habilidad de una carta», sin distinguir activadas y disparadas.
- `07:50-56`: A = declarar, «seleccionar los objetivos», verificar condiciones; B = «Pagar los posibles costes».
- `07:69-70`: las disparadas se declaran «sólo si el estado de juego es el correcto para su posterior utilización».
- `08:632-635`: la resolución parcial exige que «se hayan cumplido todas las condiciones, los objetivos, y pagado los costes».
- `08:639-641` (Mandjet): se puede «seleccionar una carta Indesterrable» si otra parte resuelve «más de un 0%».
- `08:642-645` (Goetia): «no podrás hacerlo aunque puedas robar cartas … si no tienes objetivos no podrás jugarla».
- `08:646-651` y `00:7-10`: el cambio de zona de cartas fuera del juego se resuelve en medida de lo posible «aunque haga objetivo».
- `08:101-103`: al cambiar de zona «se considera una copia distinta».
- El DAR no regula expresamente que un objetivo coincida con la carta que mueve el coste.

## Criterios del proyecto relacionados (IDs CP/D y si se respetan)
- **F1 Q6 / CP-041** (objetivo no vigente en E: se omite esa parte, sin sustitución): se respeta.
- **ECL-007 Q2 / F1** (umbral del 0 % con la configuración concreta; requisito Goetia de existencia de objetivos en juego; ranuras fuera del juego en medida de lo posible): se respeta y se aplica a las tres preguntas.
- **ECL-007 Q3.5** (una parte que previsiblemente vale 0 % no invalida la jugada si otra parte tiene efecto real): se respeta.
- **ECL-013 Q1 / U1** (objetivos de activadas y disparadas en el Paso A): se respeta.
- **ECL-006 §18** (7.3 se aplica igual a activadas y disparadas): se respeta.
- **CP-060** (disparada sin candidatas se utiliza igualmente y no exige el umbral del 0 %): **en conflicto con el DAR literal** (ver Q2). No lo sustituyo: lo elevo.

## Interpretación y razonamiento
**Q1.** En Magog, «puedes» abre toda la cláusula («puedes Destruir … y Robar»). Marca que la activación es voluntaria, como en cualquier activada; no hace opcional solo la parte con objetivo. «Un Aliado de coste 3 o menos» es un objetivo en juego (`08:378-382`). Por `07:46-49` y Goetia (`08:642-645`, la misma estructura: destruir con objetivo + robar), sin un Aliado elegible la habilidad **no se puede activar**, aunque el robo pudiera resolverse. El imperativo («Destruye un Aliado … y Roba») da el mismo resultado. Distinto sería que «puedes» abarcara solo la parte con objetivo («Roba una carta y puedes Destruir un Aliado») o «hasta un Aliado» (`08:290-293`): esa parte se cumple con 0 y la habilidad se puede activar sin candidatas. Un Aliado Indestructible **sí** es elegible: es objetivo existente (Mandjet) y el Robar da más del 0 %.

Regla general: en una habilidad con varias partes unidas por «y», cada ranura **obligatoria en juego** (sin «hasta» ni «puedes» propio) debe tener al menos `n` candidatas para declarar la habilidad. Las ranuras **fuera del juego** (Cementerio, Destierro) toman `min(n, candidatas)` y no bloquean. Después se exige el umbral del 0 % con la configuración concreta.

**Q2.** `07:46-49` no exime a las disparadas, y `07:69-70` solo permite declarar las que el estado de juego deja utilizar. Una disparada obligatoria con una ranura obligatoria en juego sin candidatas **no se utiliza**: no se declara, no se paga, no abre Paso D, no aplica el resto ni cuenta como utilizada. Que sea obligatoria significa que debe declararse **si es utilizable**, no que se fuerce su utilización. Con Azrael sin Aliado oponente, tampoco se aplica «Busca un Aliado en cada Castillo». Es contraintuitivo, pero es la lectura literal y coincide con Goetia. Si toda la habilidad depende del objetivo, el resultado es el mismo. Además, en ese caso falla también el umbral del 0 % (`07:46-48`), que CP-060 declara expresamente no exigible: ese segundo punto choca con el DAR con más claridad todavía. Excepciones: las ranuras fuera del juego, «hasta» y las candidatas inmunes (elegibles; cuentan para el umbral). La comprobación se hace en el Paso A **de cada disparada** del bloque APNAP: si una anterior elimina la única candidata, la siguiente no se utiliza. Si la candidata desaparece después de su Paso A, rige CP-041.

**Q3.** El orden A → B es literal (`07:50-56`). Ninguna regla literal prohíbe elegir la propia fuente: las únicas restricciones de elección son las de Mover y Redirigir (`08:375-376`, `08:420-421`), y Miguel Grau en juego cumple «coste 2 o menos». Sin embargo, el coste «Barajarlo» la mueve en B a una copia distinta (`08:101-103`), así que el Destruir **valdrá 0 % con certeza**. Su única parte de efecto es esa, y la configuración declarada no supera el umbral (`07:46-48`; ECL-007 Q2, «configuración concreta»). La declaración es **ilegal en A**: Miguel Grau no puede ser su propio objetivo. Generalización prudente: una candidata que el coste fijo de la misma habilidad sacará de su zona vale 0 % para esa parte. Solo invalida la configuración si no queda otra parte con efecto real (por analogía con ECL-007 Q3.5).

## Respuesta
1. **Magog sin Aliado legal: no se puede activar** (ni con «puedes» de cláusula ni con imperativo). Sí se puede con un Aliado Indestructible (se roba y el Destruir falla en E). La parte con objetivo solo deja de bloquear si es «hasta», si su «puedes» la abarca solo a ella, o si su ranura está fuera del juego.
2. **Disparada obligatoria sin candidatas obligatorias en juego: no se utiliza** (no hay Paso D ni se aplica el resto). Igual si toda la habilidad depende del objetivo; en ese caso falla además el umbral del 0 %. Esto **contradice CP-060**.
3. **El orden es A → B.** Elegir la propia Miguel Grau como objetivo es una configuración del 0 % y se rechaza en A. Debe elegirse otra carta de coste 2 o menos; si no la hay, la activada no se ofrece.

## Confianza: media-alta — Q1 alta (Goetia es el caso exacto); Q2 media-alta (literal claro en `07:46-49` y `07:69-70`, pero choca con un criterio adoptado y las disparadas obligatorias no tienen ejemplo propio); Q3 media (inferencia del umbral; el DAR no trata el caso).

## Alternativas descartadas y riesgo si fueran las correctas
- **Partes independientes (motor actual de Magog; CP-060):** «en la medida de lo posible» (`07:11`) cubriría la ausencia de objetivo. Se descarta porque `08:632-635` exige haber cumplido «los objetivos» antes de resolver parcialmente, y Goetia lo ilustra. Si fuera la correcta, Magog robaría sin Aliado y Azrael buscaría sin Aliado oponente: hoy ya es así, sin daño adicional.
- **«Puedes» por partes en Magog:** gramaticalmente forzado. Si fuera correcta, Magog sería activable sin Aliado (comportamiento actual).
- **Miguel Grau como objetivo legal pero inútil (motor actual):** solo serviría para Barajarla sin efecto, usando la habilidad por su coste. `07:46-48` lo impide. El riesgo de equivocarse es bajo: es un caso raro.

## Contrato técnico sugerido para el motor (no normativo)
- **Q1 (cambio):** migrar la 2.ª activada de #144 a `objetivos_declaracion` (ranura `carta`, en juego, `de: ambos`, filtro Aliado de coste ≤3 con `pasa_filtro_coste`, `n=1`, `minimo=1`), con `destruir` `{"ref": ...}` seguido de `robar`. `_evaluar_activacion` ya no la ofrece sin candidatas. Reescribir el test que roba sin Aliado.
- **Q2 (cambio solo si el usuario lo adopta):** en `_avanzar_declaracion_habilidad(..., blanda=True)`, si una ranura obligatoria en juego tiene menos candidatas que su `minimo`, abortar la disparada antes de pagar y de abrir el Paso D. No contar el uso; registrar un evento de auditoría (p. ej. `disparada_no_utilizable`, motivo `sin_objetivos`) y retirar o reescribir CP-060. Aplicar también el umbral del 0 % a las disparadas. Las ranuras fuera del juego siguen siendo blandas (`min(n, candidatas)`). Si el usuario mantiene CP-060, al menos no utilizar la disparada cuando no queda ninguna parte con efecto real.
- **Q3 (cambio):** en el cálculo de candidatas o del umbral de la activada, una carta que el coste fijo de la misma habilidad mueve (`barajar` de la fuente) vale 0 % para la parte que la usa. Para #233 equivale a excluir la fuente de la ranura. El aviso de auditoría no lleva CP propio si se adopta como aplicación del umbral ECL-007 Q2 (decisión del director).

## Casos de prueba sugeridos (entrada → resultado esperado)
1. Magog sin Aliados en juego (ningún jugador) → activada no ofrecida; sin cambios de estado, log ni RNG (consulta pura).
2. Magog con un Aliado oponente de coste 3 → se ofrece; Paso A elige ese Aliado; E: destruido y roba 1.
3. Magog con solo un Aliado Indestructible → se ofrece; E: el Aliado sigue en juego (CP-041) y roba 1.
4. Magog con un Aliado propio de coste ≤3 como único candidato → se ofrece (sin «oponente»).
5. Magog: el Aliado elegido sale en el Paso D → E: robo sí, destrucción omitida (`objetivo_no_vigente`).
6. Azrael ETB sin Aliado oponente → (si se adopta Q2) disparada no utilizada: sin Paso D, sin Buscar, uso no consumido.
7. Samyaza #249 ETB sin cartas oponentes que no sean Oro en juego → no utilizada; sin Paso D.
8. Bloque APNAP: la 1.ª disparada destruye la única candidata de la 2.ª antes de su Paso A → la 2.ª no se utiliza.
9. Disparada con ranura de Cementerio vacía + Robar → se utiliza; roba (medida de lo posible).
10. Miguel Grau sola como candidata de coste ≤2 → la activada no se ofrece.
11. Miguel Grau con otra carta de coste ≤2 → el Paso A no ofrece a Miguel Grau; elegir la otra → B Baraja a Miguel Grau → E destruye la elegida.
12. Selección explícita de Miguel Grau como objetivo de su activada → rechazo antes del pago, sin mutación ni eventos.

## Preguntas que solo el usuario puede decidir (si las hay)
- **U-ECL019-1 (conflicto con CP-060):** ¿se sustituye CP-060 por la lectura literal (una disparada sin objetivos obligatorios en juego no se utiliza: sin Paso D ni resto), o se mantiene CP-060 como excepción? Como mínimo, una disparada sin ninguna parte con efecto real no debería utilizarse (umbral `07:46-48`).
- **U-ECL019-2 (Magog):** cambiar el comportamiento de una carta ya `completo_carta: true` (#144) para que sin Aliado no se pueda activar. Requiere reescribir su test existente.
- La decisión de Q3 (umbral con el coste de la propia habilidad) puede adoptarla el director: no es estructural.
