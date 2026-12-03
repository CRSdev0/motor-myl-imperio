# Lote 18 de Drácula — cantidades y costes dinámicos

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1167 | Capturar Cerbero | 1 | 3 |
| 1168 | Carpa Dragón | 1 | 4 |

Balance del lote: **2 completas nuevas**, **2 cláusulas** y **7 pruebas**
`test_cNNNN_*` en `tests/test_lote_dracula_19.py`.

## Cambios de motor

- `_resolver_cantidad_dinamica` incorpora `hasta_mano_rival`: roba la
  diferencia entre la mano rival y la propia, descontando la fuente que aún está
  en la Mano. Se trata como cantidad por destinatario (como `hasta_mano`), de
  modo que un resultado 0 no consulta el Castillo ni provoca derrota.
- `modcoste.CONTADORES_COSTE` incorpora `aliados_en_juego`: cuenta los Aliados
  en juego de ambos jugadores para el coste de Carpa Dragón.

La primera L4 detectó que un descarte general de robos 0 alteraba las partidas
de referencia de `paso_d`. Se retiró ese descarte y se limitó el cero a las
fórmulas `hasta_mano`/`hasta_mano_rival`; `Equivalencia` volvió a pasar.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_19
  Ran 7 tests ... OK

python -B -m unittest tests.test_paso_d.Equivalencia
  Ran 6 tests ... OK

python tests/run_all.py --perfil completo --jobs 10
  337/337 suites | suma 2162,1 s | pared 1355,5 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 82 completas | 3 parciales | 155 pendientes
  165 cláusulas | 277 tests | 0 completas sin test por cláusula
```

**L4 obligatoria ejecutada por tocar `myl/engine/*`.** Sin regresiones, con
regresión, robustez, fuzz y determinismo verdes.
