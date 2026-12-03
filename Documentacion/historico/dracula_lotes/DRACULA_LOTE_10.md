# Lote 10 de Drácula — fuerza, control y tipos nombrados

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1239 | Snagov | 3 | 5 |
| 1217 | Atacar al Vampiro | 1 | 3 |
| 1238 | Orden del Dragón | 1 | 3 |

Balance del lote: **3 completas nuevas**, **5 cláusulas** y **11 pruebas**
`test_cNNNN_*` en `tests/test_lote_dracula_11.py`.

## Decisiones

- **1239:** `n: 2` de Fuerza a hasta dos Aliados; activada que paga un Oro y
  silencia; Fase Final con la condición de Reserva (el propio Snagov cuenta si
  está allí, por eso el caso válido lo sitúa en el Oro Pagado).
- **1217:** el control se toma de una carta oponente (`de: "rival"`), lectura
  conservadora de «gana el control».
- **1238:** elección Arma/Tótem con dos opciones de `elegir_entre` y `mostrar`
  del tipo; conversión `fin_de_turno`.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_11
  Ran 11 tests ... OK

python tests/run_all.py --perfil nuevo --jobs 6
  13/13 suites | pared 1,0 s

python tests/run_all.py --perfil lote --jobs 6
  328/328 suites | pared 322,4 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 62 completas | 1 parcial | 177 pendientes
  125 cláusulas | 214 tests | 0 completas sin test por cláusula
```

No se tocó `myl/engine/*`, `datos/programas/` ni `myl_vigilantes.sqlite`.
