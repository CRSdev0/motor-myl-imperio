# Lote B.5 — Correcciones finales de portar Armas

**Fecha:** 2026-11-08. **Base:** commits A/B `deb69b5` y `ea3e9b0`.
**Alcance:** B1, B3 y B2. **Lote C intacto.**

## A. Correcciones realizadas

### B1 — prohibición continua de portar

`_revalidar_armas` consulta ahora la prohibición efectiva del portador además
de los requisitos continuos y la capacidad. Si una fuente activa convierte al
Aliado en un portador inválido:

- el Arma deja de estar anexada;
- el Aliado permanece en su zona;
- el Arma va al Cementerio de su dueño;
- no se registra una Destrucción;
- no vuelve automáticamente si la prohibición desaparece después.

La comprobación usa el controlador efectivo del Aliado. Para no degradar el
rendimiento se añadió un filtro previo (`_hay_fuentes_prohibicion_portar`) que
evita construir todas las restricciones activas cuando no hay ninguna fuente
de `portar_arma` en juego.

### B3 — cambio de control y portador inválido

`_mover_control` fija el nuevo controlador y, antes de mover las Armas con el
portador, comprueba:

1. la prohibición de ganar el control del Arma que ya existía; y
2. la prohibición de portar Armas del nuevo controlador.

Si el Aliado deja de ser un portador válido, las Armas afectadas se desanexan
y van al Cementerio de sus respectivos dueños. Si no hay prohibición, el Arma
sigue al portador, conserva su dueño y toma el controlador del portador. No se
modificó la semántica de control del lote A.

### B2 — salida de Armas por pérdida de capacidad o requisito

`_soltar_arma` ya no mueve el Arma con `state.mover` directo. Usa
`GameState._enviar_arma_sin_portador`, que:

- desanexa el Arma;
- la mueve al Cementerio de su dueño;
- conserva el controlador previo;
- la encola en `salidas_armas_pendientes` para el despachador común de
  salidas.

No pasa por `Destruir`, no emite eventos de destrucción y no altera las reglas
generales de disparadas pendientes, silencio o último estado conocido.

## B. Archivos y funciones modificados

| Archivo | Función / cambio |
|---|---|
| `myl/engine/game.py` | `_soltar_arma`: usa la ruta común de salida |
| `myl/engine/game.py` | `_revalidar_armas`: comprueba prohibición continua |
| `myl/engine/game.py` | `_hay_fuentes_prohibicion_portar` y `_prohibicion_portar_arma(..., restricciones=...)` |
| `myl/engine/game.py` | `_mover_control`: valida portador tras el cambio de control |
| `myl/engine/state.py` | `_enviar_arma_sin_portador`: salida de una sola Arma |
| `tests/test_portar_armas_b5.py` | **10 pruebas** B1/B3/B2 |
| `tests/run_all.py` | registro de `portar_armas_b5` |

## C. Comportamiento anterior y nuevo

| Caso | Antes | Ahora |
|---|---|---|
| Sariel entra después de anexar | El Arma seguía anexada e ilegal | El Arma va al Cementerio de su dueño |
| Prohibición desaparece | El Arma podía quedar en un estado ambiguo | El Arma ya está en el Cementerio y no vuelve |
| Cambio de control con nuevo controlador prohibido | El Arma seguía al portador | El Arma va al Cementerio de su dueño |
| Pérdida de capacidad/requisito | `_soltar_arma` movía sin disparar salida | Usa la ruta común: «cuando salga» se procesa; «cuando sea destruida» no |
| Arma con dueño distinto | El destino dependía de la ruta | Siempre el Cementerio del dueño del Arma |

## D. Pruebas nuevas incorporadas

`tests/test_portar_armas_b5.py`:

1. Sariel sobrevenida envía el Arma al dueño.
2. La prohibición desaparecida no reanexa.
3. La prohibición no alcanza a los Aliados del controlador.
4. Prohibición sobrevenida con múltiples Armas y dueños distintos.
5. Sariel jugada realmente revalida tras la acción.
6. Prohibición activa antes de portar no ejecuta.
7. B3 con #051: el Arma va al Cementerio de su dueño.
8. B3 sin prohibición: conserva Arma, dueño y controlador.
9. B2: salida por capacidad, controlador previo y una sola disparada.
10. B2: «cuando sea destruida» no se dispara por pérdida de portador, sí por
    `Destruir`.

Además se ejecutaron las suites de portar Armas, control, salida,
destrucción/desterrado, conversión, costes, capacidad y referencias.

## E. Resultados de suites

```text
test_portar_armas_ab                 27/27 OK
test_portar_armas_b5                 10/10 OK
test_buscar_jugar_armas              30/30 OK
test_control_ganar                   58/58 OK
test_auditoria_destruir              25/25 OK
test_auditoria_desterrar             29/29 OK
test_convertir                       38/38 OK
test_coste_poner_en_castillo         61/61 OK
test_poner_en_juego_etapa5           35/35 OK
test_verificacion_fc274ea             8/8  OK
test_paso_d                          73/73 OK
L3 (309 suites, jobs 6)             309/309 EXIT=0 · 1187,4 s
```

L4 completa, auditoría semántica y métricas estrictas se ejecutan al cierre de
este informe.

## F. Catálogo

```text
metricas_catalogo --estricto: EXIT=0
302 cartas con entrada
294 cartas con completo_carta=true
```

No se añadieron cartas ni se modificó ningún archivo de `datos/programas/`.
El catálogo sigue limitado a Ángeles y Demonios.

## G. Regresiones encontradas y corregidas

No se detectaron regresiones en L3. Las pruebas dirigidas de salida,
destrucción/desterrado, conversión, control y costes pasan. `paso_d_referencia`
no cambió.

## H. Casos bloqueados por el lote C

Ninguna de las tres correcciones necesita cambiar las reglas congeladas:

- no se tocaron disparadas pendientes;
- no se tocó el orden general de disparadas;
- no se tocó el tratamiento de fuentes silenciadas;
- no se tocó el último estado conocido;
- no se tocó el caso 17.

La salida de B2 reutiliza el despachador de salidas existente; no decide por sí
misma si una disparada pendiente o una fuente silenciada debe cancelarse.

## I. Commits

Commit B.5: `816e168` (motor, pruebas y este informe).

## J. Confirmación de lote C

> No se modificaron reglas, criterios, implementaciones ni pruebas del lote C.
> Las correcciones se limitan a B1, B3 y B2 y no fijan decisiones nuevas de las
> materias congeladas.
