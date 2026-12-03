# Lote 40 de Drácula — control en la conversión y restricciones por dueño

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1044 | Prisionero de Drácula | 3 | 6 |
| 1106 | Isla de Poveglia | 3 | 3 |

Balance: **2 completas nuevas**, **6 cláusulas** y **9 pruebas** en
`tests/test_lote_dracula_41.py`.

## Cambios de motor

- `Restriccion.propietario` (`propio`/`rival`): filtra por dueño, no por
  controlador.
- `objetivo_zona: "todas"`: una restricción puede alcanzar cartas de cualquier
  zona.
- `convertir` con referencia admite `control_si_hasta`, aplicado en el mismo
  paso de conversión.

## Cartas

- **#1044 Prisionero de Drácula:** convierte un Aliado de coste 3 o menos en
  Tótem sin habilidad, gana su control y roba dos. Mientras está en el
  Cementerio, las cartas sin habilidad de las que seas dueño no pueden ser
  barajadas ni cambiar de controlador.
- **#1106 Isla de Poveglia:** desde el Cementerio, Bota tres cartas para
  jugarla pagando su coste. Al entrar o salir, convierte el tope del Castillo
  elegido en Aliado de Fuerza 2 sin habilidad bajo su control.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_41
  Ran 9 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 125 completas | 0 parciales | 115 pendientes
  260 cláusulas | 475 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
  43/43 suites | pared 2,6 s

python tests/run_all.py --perfil lote --jobs 6
  358/358 suites | pared 320,7 s (EXIT=0)
```

**L4 obligatoria por cambios en `myl/engine/*`.** Resultado final: **359/359
suites**, EXIT=0, pared **1434,7 s** (suma 2433,3 s).
