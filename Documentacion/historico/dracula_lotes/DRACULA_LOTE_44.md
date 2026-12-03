# Lote 44 de Drácula — Imbloqueables y ataque forzado

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1240 | Espada Ceremonial | 3 | 8 |
| 1067 | Elijah | 3 | 8 |
| 1060 | Sânziana | 2 | 6 |

Balance: **3 completas nuevas**, **8 cláusulas** y **22 pruebas** en
`tests/test_lote_dracula_45.py`.

## Cambios de motor (`myl/engine/*`)

- **`Aura.bloquea_imbloqueables`** (`continuas.py`): excepción al veto de
  bloqueo de Aliados Imbloqueables. Se consulta con
  `continuas.puede_bloquear_imbloqueables(game, carta)`.
- **`Aura.debe_atacar`** (`continuas.py`): obligación continua de atacar.
  `Game.atacantes_obligados` suma los Aliados alcanzados por un aura con esta
  marca a los que ya tenían el estado temporal `debe_atacar`.
- **Bloqueo** (`game.py`): `_validar_bloqueo` admite la excepción; la oferta de
  bloqueos y las combinaciones de bloqueo múltiple solo ofrecen un atacante
  Imbloqueable a los bloqueadores autorizados. El bloqueo forzado
  (`efectos.py`) aplica la misma excepción.
- **`carta_en_zona`** (`condiciones.py`): soporta `negar` y `excluir_fuente`.
  Esto corrige la condición «si no tienes Oros en Reserva» de **#1221 Bastón de
  la Bestia**, que hasta ahora era inerte porque `negar` no se aplicaba; se
  añade `excluir_fuente` para no contar la propia carta (un Oro en la Reserva).

## Cartas

- **#1240 Espada Ceremonial:** ETB baraja hasta dos cartas del Cementerio y
  roba una. Continua: si no tienes Oros en tu Reserva (sin contar la Espada),
  tus Aliados pueden bloquear Imbloqueables y ganan 1 de Fuerza al bloquear.
- **#1067 Elijah:** Indestructible; jugable al comienzo del Bloqueo; ETB
  opcional roba una y un Aliado gana 2 de Fuerza por el turno; puede bloquear
  Imbloqueables; el oponente debe atacar cada turno si puede.
- **#1060 Sânziana:** Indestructible; ETB roba una y baraja hasta una de tu
  mano; los Aliados oponentes pierden 1 de Fuerza y deben atacar si pueden.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_45
  Ran 22 tests ... OK

python -B -m unittest tests.test_lote_dracula_45 tests.test_lote_dracula_44 \
    tests.test_lote_dracula_40 tests.test_condiciones_declarativas \
    tests.test_continuas tests.test_continuas_ampliadas tests.test_batalla \
    tests.test_costes
  EXIT=0

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 133 completas | 0 parciales | 107 pendientes
  279 cláusulas | 530 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
python tests/run_all.py --perfil lote --jobs 6
  362/362 suites | pared 364,2 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  363/363 suites | pared 1680,1 s (EXIT=0)
  (aviso de tiempos: regresion +28 %, sin fallos)
```

L4 obligatoria por tocar `myl/engine/*`.
