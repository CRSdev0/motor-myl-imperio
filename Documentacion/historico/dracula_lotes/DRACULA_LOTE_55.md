# Lote 55 de Drácula — Toque Helado

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1098 | Toque Helado | 1 | 8 |

Balance: **1 completa nueva**, **1 cláusula** (con seis modos) y **8 pruebas**
en `tests/test_lote_dracula_56.py`.

## Cambios de motor

- **Estados `no_ataque` / `no_bloquea`.** Se añaden a `ESTADOS_TEMPORALES` y
  `Game.es_no_atacable`/`es_no_bloqueable` los consultan antes del silencio. A
  diferencia de las keywords, **no desaparecen cuando la carta pierde su
  habilidad**, que es justo lo que exige «pierde su habilidad y no puede atacar
  ni bloquear mientras esté en juego».
- **Verbo `limitar_atacantes`.** Tope temporal de atacantes por jugador
  (`state.limites_atacantes`) consultado por `Game.limite_atacantes`; con `n=0`
  y `a="ambos"` implementa «no se puede atacar hasta tu próximo turno».

## Carta

«Elige hasta dos efectos» se modela con **seis modos** de Talismán (tres
simples y tres parejas):

1. Un Aliado pierde su habilidad y no puede atacar ni bloquear mientras esté en
   juego (`convertir` sin habilidad + estados permanentes).
2. Nombra una carta que no puede jugarse hasta tu próximo turno.
3. No se puede atacar hasta tu próximo turno (global).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_56
  Ran 8 tests ... OK

Dirigidas (lotes 56 y 55, keywords, reglas de keywords, kwtemp,
silenciar, batalla, terreno y cobertura)
  EXIT=0

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 147 completas | 0 parciales | 93 pendientes
  306 cláusulas | 631 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
python tests/run_all.py --perfil lote --jobs 6
  373/373 suites | pared 324,2 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  374/374 suites | pared 1380,2 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*`.
