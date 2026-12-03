# Lote 63 de Drácula — Los Szgany y Ghul Leal

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1062 | Los Szgany | 3 | 5 |
| 1114 | Ghul Leal | 3 | 7 |

Balance: **2 completas nuevas**, **6 cláusulas** y **12 pruebas** en
`tests/test_lote_dracula_63.py`, con **un cambio de motor**.

## Implementación

- **Evento `salida_aliado`:** observa la salida de un Aliado desde las cartas
  en juego (incluida la propia carta que sale). Filtro `cuando` con `jugador`,
  `tipos` y `excluir_fuente`; mismos bloques APNAP y límites por turno.
- **#1062:** Furia impresa; al atacar, `elegir_bloqueador` con dos objetivos
  (`bloqueador` rival y `atacante` propio); salida propia una vez por turno
  que hace Botar 3.
- **#1114:** Furia impresa; salida propia hasta tres veces por turno que hace
  Botar 1; restricciones `ser_convertido` y `ganar_control` para Aliados con
  `con_furia`.
- **#1006/#1025:** quedan pendientes con bloqueo documentado: falta dictamen
  sobre la zona de «Baraja hasta una carta de coste 3 o menos» y el alcance de
  «una vez en tu turno».

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_63
  Ran 12 tests ... OK

Dirigidas (lotes 63 y 62, terreno y cobertura)
  Ran 36 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 155 completas | 0 parciales | 85 pendientes
  326 cláusulas | 699 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  65/65 suites | pared 2,4 s

python tests/run_all.py --perfil lote --jobs 6
  380/380 suites | pared 326,8 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  381/381 suites | suma 2277,6 s | pared 1416,1 s (EXIT=0)
```

L4 obligatoria por el cambio en `myl/engine/game.py` y
`myl/engine/movimientos.py`; sin avisos de tiempos.
