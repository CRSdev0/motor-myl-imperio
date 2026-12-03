# Lote 19 de Drácula — Hy Brasil

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1176 | Hy Brasil | 2 | 4 |

## Decisión

- Activada de Vigilia: `botar` con cantidad dinámica (`conteo` de Tótems en
  juego de ambos jugadores) y `desterrar` hasta tres cartas de un Cementerio
  elegido.
- Activada de respuesta: coste Desterrar una carta de la mano; dos opciones
  (Talismán o Tótem) con `respuesta: anular` y objetivo `jugada_en_curso`.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_20
  Ran 4 tests ... OK

python tests/run_all.py --perfil nuevo --jobs 6
  22/22 suites | pared 1,1 s

python tests/run_all.py --perfil lote --jobs 6
  337/337 suites | pared 304,0 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 83 completas | 3 parciales | 154 pendientes
  167 cláusulas | 281 tests | 0 completas sin test por cláusula
```

No se tocó `myl/engine/*`, `datos/programas/` ni `myl_vigilantes.sqlite`.
