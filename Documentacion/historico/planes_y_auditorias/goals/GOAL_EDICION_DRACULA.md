# GOAL — Implementar la edición Drácula en el motor MyL

> **Goal operativo simple para un agente:** `Documentacion/goals/GOAL_DRACULA_AGENTE.md`.
> Este documento queda como referencia ampliada (contexto, riesgos y criterios).

## Objetivo

Implementar en el motor las **240 cartas** de la edición Drácula, por lotes de
8–10 cartas, con una prueba por cláusula, sin modificar el catálogo de Ángeles y
Demonios ni sus 302 cartas.

## Estado de partida

El terreno de datos ya está preparado:

- Fuente: `Edicion Dracula/dracula_maestro.json`.
- Base: `myl_dracula.sqlite` (240 cartas, edición 167, números 1001..1240).
- Catálogo esqueleto: `datos/programas_dracula/dracula.json` (240 entradas,
  todas `completo_carta: false`).
- Catálogo común: `datos/programas_dracula/_comun.json`.
- Helpers: `tests/plantilla_dracula.py`.
- Test de terreno: `tests/test_dracula_terreno.py`.
- Motor: `CardDb` ya expone `edicion_id`/`ediciones`/`by_edition`; `Game`
  acepta `programas_dir=`.

Documentación de datos: `Documentacion/EDICION_DRACULA_TERRENO.md`.

## Alcance

1. Implementar `programa`, `continuas`, `restricciones`, `activadas`,
   `resolucion_talisman`, `coste_propio`, `limites`, etc. de cada carta en
   `datos/programas_dracula/dracula.json`.
2. Añadir una prueba por cláusula en `tests/test_lote_dracula_XX.py`.
3. Actualizar `completo_carta`/`completo` solo cuando **todas** las cláusulas
   estén implementadas y probadas.
4. Mantener `pendiente` con lo que falte, de forma exacta.
5. Registrar cada suite en `tests/run_all.py`.
6. Ejecutar las pruebas del lote, las suites dirigidas y la regresión L3/L4
   cuando corresponda.

## Fuera de alcance

- No modificar `myl_vigilantes.sqlite`, `datos/programas/` ni las 302 cartas de
  Ángeles y Demonios.
- No añadir cartas de otras ediciones.
- No reescribir el motor a Rust.
- No cambiar reglas para hacer pasar una carta.
- No inventar cláusulas que no estén en el texto.
- No usar `skip` silenciosos.
- No implementar la UI ni el deckbuilder visual.

## Convenciones de datos

- Números globales: **1001..1240**. El número impreso está en
  `codigo_coleccion`.
- Edición: `edicion_id = 167`, slug `dracula`.
- Multiraza: `raza`/`raza_slug` separadas por `/` sin espacios.
- Rarezas: `Ultra Real` y `Mega Real` (no `Ultrareal`/`Megareal`).
- Nombres repetidos: se conservan; son copias del mismo nombre.
- Las 50 cartas `INMDRAC` no coinciden por nombre con AyD; probablemente
  vienen de otra edición/Inmortal. Se tratan como cartas de la edición Dracula
  hasta confirmar su procedencia.
- El JSON tiene **240 cartas**, no 300. Si el objetivo real son 300, faltan 60:
  documentarlo, no inventarlas.

## Estrategia por lotes

- Tamaño: 8–10 cartas.
- 240 cartas ⇒ aproximadamente 24 lotes.
- Un archivo `tests/test_lote_dracula_01.py` por lote.
- Nombres de test:
  `test_c1001_<clausula>_valido`, `_invalido`, `_limite`.
- Reutilizar fixtures de `plantilla_cartas` y `plantilla_dracula`.
- Para cartas simples, una prueba válida y una negativa; para límites, añadir
  borde.
- Si una carta es muy compleja, separarla en su propio archivo.

### Orden sugerido

1. Un lote de calibración con 8–10 cartas simples (Oros/Tótems/Aliados sin
   cláusulas encadenadas).
2. Lotes por número, o por tipo/rareza.
3. Dejar para el final las Legendarias/Extra con muchas cláusulas, salvo que el
   agente prefiera empezar por ellas.

## Requisitos de prueba

Cada lote debe incluir:

- pruebas por cláusula: efecto válido, caso inválido y límite cuando exista;
- prueba de entrada del catálogo: nombre, texto y número;
- smoke de la carta: ponerla/jugarla en un escenario mínimo sin excepción;
- pruebas de interacción si toca Armas, silencio, control, conversión,
  capacidades múltiples o triggers;
- actualización de `completo_carta` solo con cobertura real.

Archivos de referencia:

- `tests/test_dracula_terreno.py`
- `tests/test_dracula_cobertura.py` (manifiesto de las 240 cartas)
- `tools/manifiesto_cobertura_dracula.py`
- `tests/test_md_pa_interacciones.py`
- `tests/test_armas_silencio_p1.py`
- `tests/test_portar_armas_ab.py`, `test_portar_armas_b5.py`
- `tests/test_control_ganar.py`
- `tests/test_catalogo_fragmentos.py`

## Comandos de verificación

```text
python -B -m unittest tests.test_dracula_terreno tests.test_dracula_cobertura
python -B -m unittest tests.test_lote_dracula_XX
python -B -m unittest tests.test_programas tests.test_catalogo_fragmentos
python tools/manifiesto_cobertura_dracula.py
python tools/manifiesto_cobertura_dracula.py --check-actualizado
python tests/run_all.py --perfil nuevo --jobs 6
python tests/run_all.py --perfil lote --jobs 6
python tests/run_all.py --perfil completo --jobs 10
```

- L3 al cerrar cada bloque de ~50 cartas.
- L4 al cerrar las 240.
- Si un lote toca el núcleo, L3/L4 inmediatas.
- `--perfil nuevo` ejecuta solo las suites de Drácula y agrupa las pequeñas.
- El manifiesto se regenera al cerrar cada lote; `test_dracula_cobertura`
  falla si queda desactualizado.

## Criterios de aceptación

1. Las 240 cartas tienen entrada en `datos/programas_dracula/dracula.json`.
2. Cada carta tiene al menos una prueba de contrato y una por cláusula.
3. `completo_carta: true` solo si todas sus cláusulas están implementadas y
   probadas.
4. No hay `skip` sin motivo documentado.
5. `test_dracula_terreno` sigue verde.
6. Las suites de los lotes están registradas en `run_all.py`.
7. L3/L4 verdes al cierre.
8. No hay regresiones en las 302 cartas de Ángeles y Demonios.
9. No se modificó `myl_vigilantes.sqlite` ni `datos/programas/`.
10. `DRACULA_COBERTURA.json`/`.md` están al día y
    `tools/manifiesto_cobertura_dracula.py --check` sale 0.

## Entregables

- Programas y declaraciones de las 240 cartas.
- Suites `test_lote_dracula_XX.py`.
- Informe de cobertura: carta → cláusulas → tests → estado.
- Informe de ambigüedades y cartas bloqueadas.
- Commits por lote o por bloque.
- Registro de tiempos L3/L4.

## Riesgos y puntos de detención

- **240 vs 300:** confirmar si faltan 60 cartas.
- **Cartas INMDRAC:** confirmar procedencia y si cuentan como edición propia o
  solo como cartas de otra procedencia.
- **Nombres repetidos:** validar la regla de copias/Única.
- **Multiraza:** validar filtros y mazos raciales.
- **Verbos no soportados:** documentar y detenerse; no inventar mecánicas.
- **Reglas ambiguas:** registrar la interpretación y no forzar el motor.
- **Rendimiento:** medir cada lote; si una suite crece demasiado, dividirla.

## Definición de “terminado”

La edición Drácula está terminada cuando:

- las 240 cartas tienen programa o una declaración explícita de “sin
  habilidad”;
- cada cláusula tiene prueba;
- `completo_carta` refleja la realidad;
- L4 está verde;
- el informe de cobertura está actualizado;
- no se tocó el catálogo de Ángeles y Demonios.
