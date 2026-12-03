# Lote 77 de Drácula — Locura de Renfield

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1012 | Locura de Renfield | 2 | 8 |

Balance: **1 completa nueva**, **2 cláusulas** y **8 pruebas** en
`tests/test_lote_dracula_77.py`, con **cambios de núcleo**.

## Implementación

- **Reparto Mano/Destierro:** nuevo compuesto `mano_o_destierro` en `mirar`.
  Cada carta se asigna después de verla a la Mano o al Destierro de su dueño;
  se permiten 3/0, 2/1, 1/2 y 0/3.
- **Activada desde el Cementerio:** coste Desterrar la fuente + 1 Oro; condición
  de historial del rival (2+ Oros puestos en juego en su turno anterior) y de
  Oro rival en juego; baraja un Oro oponente al Castillo de su dueño.
- **Condición de Oro rival:** `controlas_al_menos` con filtro para usar la ruta
  declarativa que respeta `jugador: "rival"`.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_77
  Ran 8 tests ... OK

Mirar y lotes 76/77
  Ran 43 tests ... OK

Dirigidas (77 y 76, terreno y cobertura)
  Ran 32 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 172 completas | 0 parciales | 68 pendientes
  364 cláusulas | 830 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  79/79 suites | pared 3,5 s

python tests/run_all.py --perfil lote --jobs 6
  394/394 suites | pared 324,3 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  395/395 suites | pared 1556,5 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/efectos.py` y `game.py`. Avisos
de tiempos por carga; en solitario `jugar_cartas` 15,5 s y `partidas_forzadas`
4,5 s, en baseline o por debajo, sin regresi?n funcional.
