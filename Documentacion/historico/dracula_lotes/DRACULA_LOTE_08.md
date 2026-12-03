# Lote 8 de Drácula — descartes, nombres y restricciones de portador

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1053 | Húsar Cazador | 4 | 5 |
| 1200 | Carmilla | 2 | 3 |
| 1216 | Ianthe | 4 | 4 |
| 1204 | Hatchet | 4 | 4 |

Balance del lote: **4 completas nuevas**, **14 cláusulas** y **16 pruebas**
`test_cNNNN_*` en `tests/test_lote_dracula_09.py`.

## Decisiones

- **1053:** jugar el Arma del Cementerio pagando su coste se modela con
  `buscar` (`destino: "jugar"`, sin `sin_pagar_coste`); «Arma adicional» =
  `capacidad_armas: 2`.
- **1200:** `nombrar` con `excluir_tipo: "Oro"`; copia buscada en mano
  (`mirar` + `desterrar` con `nombre_nombrado`) o Castillo (`buscar` con
  `nombre_nombrado`), con elección de zona.
- **1216:** `mirar` tres, una a la mano y el resto queda para ordenar; aura
  -2 y quita Indestructible/Indesterrable; restricciones sobre la propia carta.
- **1204:** Oro de cualquier jugador + carta oponente distinta opcional;
  silencio hasta tu próximo turno y robo de dos.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_09
  Ran 16 tests ... OK

python tests/run_all.py --perfil nuevo --jobs 6
  11/11 suites | pared 1,0 s

python tests/run_all.py --perfil lote --jobs 6
  326/326 suites | pared 320,3 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 57 completas | 1 parcial | 182 pendientes
  117 cláusulas | 196 tests | 0 completas sin test por cláusula
```

No se tocó `myl/engine/*`, `datos/programas/` ni `myl_vigilantes.sqlite`.
