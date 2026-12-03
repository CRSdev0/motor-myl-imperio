# Lote 58 de Drácula — Niebla de Muerte

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1234 | Niebla de Muerte | 2 estructurales (4 literales) | 11 |

Balance: **1 completa nueva**, **2 cláusulas estructurales** y **11 pruebas**
en `tests/test_lote_dracula_58.py`, con **cambios de motor acotados**.

## Implementación

- **Regla del Cementerio:** `sin_habilidad_en_cementerio` con el nuevo filtro
  comodín `cualquier_carta`. Silencia durante el turno a las copias que están
  en un Cementerio y caduca al cambiar de turno (misma primitiva que #070
  Danel, AMB-110).
- **Destruir:** `destruir` con `n: 1`, `hasta: true`, filtro
  `coste_3_o_menos` y `a: "todos"`, igual que #0106 Cuarto Sello.
- **Botar:** `botar` con `n: 7` y `a: "rival"`.
- **Disparada de descarte:** nueva metadata `requiere_fuente_controlador`
  (`propio`/`rival`) capturada junto a `fuente_controlador` en
  `disparar_descarte`. El coste declarado `{tipo: "oro", n: 1}` se paga con
  `pagar_coste_disparador` y después se juega la propia carta desde el
  Cementerio con `sin_coste: true`.
- La disparada usa la forma `op: "secuencia"` + `pasos` dentro del paso con
  `evento`; una clave anidada `programa` no la consume el coordinador.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_58
  Ran 11 tests ... OK

Dirigidas (descarte, Danel, triggers, límites, Paso D y lote 58)
  Ran 56 tests ... OK

python -B -m unittest tests.test_dracula_terreno tests.test_dracula_cobertura
  Ran 14 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 149 completas | 0 parciales | 91 pendientes
  309 cláusulas | 648 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  60/60 suites | pared 1,7 s

python tests/run_all.py --perfil completo --jobs 10
  376/376 suites | suma 2251,4 s | pared 1401,8 s (EXIT=0)
```

L4 obligatoria por el cambio en `myl/engine/*` (`filtros.py` y `game.py`).
