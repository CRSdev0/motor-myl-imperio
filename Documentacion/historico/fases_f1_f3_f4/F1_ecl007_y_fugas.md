# F1 — Precisión ECL-007 de CP-041 y fugas de `jugandose`

Implementada el 2026-10-06 sobre `4a662c6`. Criterio: ECL-007 (adoptado provisionalmente por el director, `F1_adopciones.md`); interpretación de IA, no ruling oficial. Ficha: sección «Precisión ECL-007» de [CP-041](../criterios_provisionales/CP-041_objetivo_no_vigente_en_paso_e/caso.md).

## Parte A — ECL-007

- **Umbral del 0 %.** `Game._umbral_declaracion` (pura) evalúa la configuración declarada. Se aplica en tres sitios: oferta y rechazo de jugar (`_validar_resolucion_talisman`, optimista sobre las ranuras abiertas), validador de la elección de cada ranura (`_eleccion_objetivos_valida`: elegir el objetivo que condena la jugada se rechaza sin perder la elección) y al cerrar el Paso A, antes del pago. Candidatas inmunes elegibles; punto de extensión `Game._no_puede_ser_objetivo` (siempre falso hoy).
- **«Sin efecto».** `_resolucion_objetivos[uid] = {"cumplidas": n}`; `sin_efecto` ⇔ `cumplidas == 0`. Cuentan: paso con objetivo con al menos uno aplicado; ranura «hasta» (`minimo == 0`) con 0 elegidos; paso sin objetivo con resultado no nulo (`efectos._resultado_sin_cambio`, hook en `_aplicar_paso`).
- **`distinta_de`.** Campo opcional de ranura (lista de claves de ranuras anteriores; las posteriores o inexistentes se rechazan). Excluye las UID ya tomadas en el Paso A, en el validador y en `_validar_capturas_declaradas`. La oferta usa `_ranuras_satisfacibles` (búsqueda de asignación con tope defensivo de 20 000 combinaciones; al agotarlo se asume satisfacible).
- **Cementerio/Destierro.** Ranuras solo de zonas fuera del juego: `_minimo_efectivo_ranura = min(minimo, candidatas, n)`; ya no rechazan por faltar candidatas. Las ranuras en juego mantienen el rechazo (Goetia).
- Documentación: ficha CP-041, fila CP-041 de la matriz maestra, fila ECL-007 del índice del Especialista, `07_verbos.md`.

## Parte B — fugas de `jugandose`

Se quitó `limpiar_jugandose=False` de los tres cierres reportados (aborto del Paso C de un permanente, derrota tras el Paso C o antes del Paso E, carta fuera del origen) y de las ramas «carta no encontrada» (no-op). Además `_resolver_talisman_jugado` y `_resolver_entrada_jugada` no cerraban el marco si la partida ya estaba decidida al entrar: ahora lo cierran. Único uso restante del parámetro: `_descartar_marcos_huerfanos` (red de seguridad).

Equivalencia: `tests/paso_d_referencia.json` **no cambia** (la huella cubre log completo, ambos RNG, ganador, turno y fase; la diferencia es solo la bandera y los marcos).

## Pruebas

- `tests/test_talismanes_objetivos.py` (+23, 73 en total): `UmbralDeDeclaracion` (casos 4-7, 13 y 15 del dictamen, inmune con otra ranura, `_no_puede_ser_objetivo`), `DistintaDe` (casos 9 y 11, validación, misma carta en dos ranuras, ranura con N>1), `SinEfectoEcl007` (hasta 0 con otra parte fallida, paso libre sin cambio, caso 12), `RanurasFueraDelJuego` (caso 14 y variantes, en juego sigue exigiendo N).
- `tests/test_paso_d.py` (+10, 73 en total): `FugasDeJugandose`.
- **Roja** (pruebas nuevas contra el motor de `4a662c6`): Parte A, 10 de 23 rojas (8 fallos + 2 errores); las 13 restantes son comportamientos que ya se cumplían o rechazos por campo desconocido. Parte B, 7 de 10 rojas (el resto son guardas).

## Resultados

- `python tests/run_all.py`: 80/80 suites en 125,1 s.
- `python tests/test_costes.py`: 194 aserciones, 0 fallos.
- `python -m unittest tests.test_criterios_provisionales_eventos tests.test_trazabilidad_criterios`: 68 tests OK.
- Validador de la matriz y `--self-test`: OK. `py_compile`: OK.
- `python tools/auditar_partidas.py`: 600/600 partidas, sin hallazgos.

## Dudas no cubiertas (no decididas)

1. **Fórmulas en «roba tantas como…»:** el umbral solo reconoce cantidad literal 0; una fórmula que valga 0 (caso 13 del dictamen con Aliados) no se evalúa en A (haría falta una evaluación pura de `_resolver_cantidad_dinamica`, que hoy registra eventos).
2. **Heurística de «paso sin cambio»** en E: se basa en que `hecho` sea todo vacío; verbos con resultados atípicos se tratan como con cambio.
3. **Caso 10 del dictamen** (misma carta en dos ranuras donde la primera no la mueve): sin verbo de la lista cerrada que no mueva la carta; queda para cuando exista «pierde su habilidad».
4. **Umbral y partes de «hasta» con candidatas inmunes:** la parte vale 0 % salvo que se elija 0; no hay dictamen sobre «hasta» que apunta solo a inmunes con otra parte vacía.
5. **Marcos huérfanos** (`_descartar_marcos_huerfanos`) siguen sin limpiar `jugandose`: decisión conservadora de la etapa 4, no tocada.
6. Zonas privadas (Q1): se mantiene el rechazo; los pasos de E con elección privada y la revelación quedan para su etapa.
