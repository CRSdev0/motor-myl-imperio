# Lote 60 de Drácula — Vâlva Apei

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1092 | Vâlva Apei | 2 | 9 |

Balance: **1 completa nueva**, **2 cláusulas** y **9 pruebas** en
`tests/test_lote_dracula_60.py`, con **un cambio de motor acotado**.

## Implementación

- **Activada:** una vez por turno, con dos o más Tótems propios. `convertir`
  con `filtro: "coste_2_o_menos"`, `de: "cualquiera"`, `a: "totem"`,
  `sin_habilidad: true`, `duracion: "permanente"` y `control_si_hasta: 1`.
  La carta convertida se reubica en la Línea de Apoyo del nuevo controlador;
  el dueño se conserva.
- **Salida:** `ganar_control` con `todas: true`, `de: "cualquiera"`,
  `a: "dueno"` y `filtro: "no_oro"`.
- **Motor:** `ganar_control(todas=True)` acepta `filtro` y busca un portador
  legal del nuevo controlador cuando devuelve un Arma; sin portador, el Arma
  no se mueve y se registra el motivo.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_60
  Ran 9 tests ... OK

Dirigidas (#1092, ganar_control, #1090 y cobertura)
  Ran 90 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 151 completas | 0 parciales | 89 pendientes
  313 cláusulas | 668 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  62/62 suites | pared 2,3 s

python tests/run_all.py --perfil lote --jobs 6
  377/377 suites | pared 305,2 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  378/378 suites | suma 2250,8 s | pared 1407,4 s (EXIT=0)
```

L4 obligatoria por el cambio en `myl/engine/efectos.py`; sin avisos de
tiempos.
