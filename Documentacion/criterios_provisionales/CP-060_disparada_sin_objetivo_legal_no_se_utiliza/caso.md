# CP-060 — Una disparada con objetivo obligatorio sin objetivo legal en el Paso A no se utiliza (ECL-019 Q2)

Versión documental: **2026-10-12** (reescritura; ampliada el mismo día con los complementos (a) y (b) del director). Procedencia: decisión del usuario (2026-10-12) sobre el dictamen del Especialista Claude [ECL-019](../especialista_claude/ECL-019_objetivos_en_paso_a.md), Q2 (confianza **media-alta**). Sustituye la versión provisional del implementador (U1 / [ECL-013](../especialista_claude/ECL-013_silenciar.md) Q1), que la hacía utilizarse igualmente «en la medida de lo posible». Interpretación de IA, no ruling oficial.

## Escenario

#134 Azrael: «Cuando entra en juego, un Aliado oponente pierde su habilidad ... Busca un Aliado en cada Castillo ...». El oponente no controla ningún Aliado. El objetivo se elige en el Paso A de la disparada y no hay candidata. ¿La disparada se utiliza igualmente (abre Paso D y aplica el resto) o no se utiliza?

## DAR literal citado

- `07_habilidades.md:46-49`: para utilizar la habilidad de una carta «se debe cumplir que esta pueda resolver su efecto en alguna medida, más de un 0%. Además, las condiciones específicas de la carta deben cumplirse, por ejemplo, que existan los objetivos necesarios». No distingue activadas y disparadas.
- `07_habilidades.md:50-56` y `08_glosario.md:294-295`: los objetivos se eligen en el Paso A, antes de pagar los costes (Paso B). Esta elección en el Paso A es DAR literal y no crea CP (ECL-006 §18, ECL-013 Q1).
- `07_habilidades.md:69-70`: las disparadas se declaran «sólo si el estado de juego es el correcto para su posterior utilización».
- `08_glosario.md:632-635` y `:642-645` (Goetia): la resolución parcial exige haber cumplido «los objetivos»; «si no tienes objetivos no podrás jugarla» aunque pudieras robar.
- `08_glosario.md:646-651` y `00_cambios_recientes.md:7-10`: los objetivos fuera del juego se resuelven en la medida de lo posible.

## Decisión adoptada (usuario, 2026-10-12)

Una disparada obligatoria con una ranura de `objetivos_declaracion` **obligatoria y en juego** sin candidatas legales en su Paso A **no se utiliza**: no se declara a efectos de uso, no abre Paso D, no aplica el resto de la cláusula (Azrael sin Aliado oponente tampoco busca en los Castillos), no paga el coste y no cuenta como usada (el límite por turno y por copia queda intacto). «Obligatoria» significa que debe declararse **si es utilizable**, no que se fuerce su utilización.

Excepciones (la ranura no bloquea): la parte dice «hasta» (`minimo` 0); la ranura está fuera del juego (Cementerio, Destierro: se toma `min(n, candidatas)`); las candidatas con inmunidad parcial (Indestructible, Indesterrable) siguen siendo elegibles. La comprobación se hace en el Paso A **de cada disparada** del bloque APNAP: si una anterior elimina la única candidata, la siguiente no se utiliza. Si la candidata desaparece después de su Paso A, rige CP-041 (se omite solo esa parte).

## Contrato técnico

- `Game._disparar` consulta `Game._disparada_no_utilizable` (pura: `_ranuras_de_habilidad` + `_ranuras_satisfacibles`, y el umbral del 0 % de `_umbral_declaracion`) **antes** de comprometer el uso (CP-001 y marca por copia), de pagar y de abrir el Paso D. Si no hay objetivo legal: evento de log `disparada_no_utilizada` (`motivo="sin_objetivos"`), aviso CP-060 y se pasa a la siguiente disparada.
- Con objetivo legal el flujo no cambia: Paso A (`efectos._declarar_objetivos_op`) → pago → Paso D → Paso E con revalidación (CP-041).
- **Complemento (a) (director, 2026-10-12):** una disparada **opcional** que no se utilizaría no se ofrece en la declaración opcional del coordinador APNAP (`_preparar_declaracion_bloque` la filtra antes de preguntar; no pasa por `acciones_legales()`, que sigue pura). Se registra el mismo evento `disparada_no_utilizada` y el mismo aviso CP-060 que en una obligatoria, y no cuenta como usada.
- **Complemento (b) (director, 2026-10-12):** el umbral del 0 % de 07:46-48 (ECL-007 Q2) se aplica también a las disparadas. Si ninguna parte tendría efecto real (todos los objetivos son inmunes a su verbo y no hay otra parte efectiva, o los pasos son `robar`/`botar` con cantidad literal 0), la disparada no se utiliza: evento `disparada_no_utilizada` con `motivo="sin_efecto"` (frente a `sin_objetivos`) y el mismo aviso CP-060. Mismo criterio que las activadas (`_umbral_declaracion`: una ranura «hasta» sin elegidas cuenta como parte cumplida; un paso con fórmula, `si` o cualquier constructor cuenta como efectivo). El pago del coste (`pagar_coste_disparador`) no cuenta como efecto. No se aplica si el programa no tiene pasos reconocibles.
- **Modos en el Paso A:** en una disparada con `modos_declaracion` (#032 Cain) no se utiliza si ningún modo es ofrecible (sin objetivo legal o sin efecto); ver [F3_ecl019b](../../jugabilidad/F3_ecl019b.md).
- Activadas y Talismanes no cambian: sin candidatas no se ofrecen (consulta pura).

## Emisor y audiencia

`Game._avisar_cp060`, desde `Game._disparar`, una vez por disparada no utilizada. Escenario `DISPARADA-SIN-OBJETIVO-LEGAL-NO-SE-UTILIZA`; `destinatarios=()`, `solo_auditoria=True`. No se emite desde consultas, ni para activadas, ni cuando hay objetivo legal, ni para «hasta» o ranuras fuera del juego.

## Pruebas

`tests/test_ecl019.py` (`DisparadaSinObjetivoNoSeUtiliza`, `CastielPasoA`), `tests/test_ecl019b.py` (complementos (a) y (b) y modos), `tests/test_u1_objetivos.py` (`DisparadaPasoA`, `AvisoCP060`), `tests/test_cartas_F3_silenciar.py` (`test_c134_u1_sin_aliado_oponente_el_etb_no_se_utiliza`), `tests/test_cartas_oleada1_continuas.py` (`test_c249_u1_*`).
