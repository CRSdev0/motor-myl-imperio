# Lote 108 de Dracula - Mina Murray

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1068 | Mina Murray | 3 | 10 |

Balance: **1 completa nueva**, **10 pruebas** y un **cambio de nucleo
acotado** en el dano directo (aura).

## Cambio de nucleo

- `myl/engine/continuas.py`: `Aura.bonus_dano_directo` y su efecto
  declarativo (`{"tipo": "bonus_dano_directo", "valor": N}`), incluido en la
  lista de auras utiles.
- `myl/engine/game.py`: `bonus_dano_fuente` suma las auras que alcanzan a la
  fuente; el incremento puntual de Sello (#140) sigue igual.
- Por tocar `myl/engine/*` y el calculo del dano directo se ejecuta **L4**.

## Implementacion

- Limite `controlar_copias`.
- ETB y salida: un Aliado o Totem propio gana Indestructible o Indesterrable
  mientras siga en juego (eleccion de modo y objetivo).
- Aura: el dano directo de tus Totems aumenta en 2 (solo Totems propios en
  juego).
- Decisiones: `DRACULA_DECISIONES.md` (lote 108) y AMB-217.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_108
  Ran 10 tests ... OK

dirigidas (108, programas, catalogo, costes, cobertura y terreno)
  Ran 34 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 205 | parciales 1 | pendientes 34
  Clausulas: 441 | tests: 1206
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  109/109 suites | pared 4,8 s

python tests/run_all.py --perfil lote --jobs 6
  429/429 suites | pared 362,3 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  430/430 suites | pared 1502,3 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*` y el cálculo del daño directo. Avisos de
tiempos por carga; en solitario `jugar_cartas` 15,6 s, `partidas_forzadas`
4,4 s, `verificacion_fc274ea` 13,2 s, `determinismo_hashseed` 108,8 s y
`robustez_f1` 226,9 s.
