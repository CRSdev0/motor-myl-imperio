# Lote 124 de Dracula - Señal de la Bestia y Pan de Muerto

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1099 | Señal de la Bestia | 3 | 12 |
| 1212 | Pan de Muerto | 3 | 15 |

Balance: **2 completas nuevas**, **27 pruebas** y un **cambio de nucleo
compartido** en el tope de Botar/Desterrar por Castillo.

## Cambio de nucleo

- `myl/engine/zones.py`: contador
  `botadas_desterradas_castillo_este_turno` por Castillo.
- `myl/engine/state.py`: `limites_botar_desterrar_castillo` y recorte/
  incremento en `botar_castillo` y `danar_castillo` (incluye daño de combate y
  Escudos).
- `myl/engine/game.py`: callback, reinicio al avanzar turno, filtro en
  `desterrar_varias` y helpers `restante_/conceder_limite_botar_desterrar_castillo`.
- `myl/engine/continuas.py`: `limite_botar_desterrar_castillo` (restricciones
  + topes temporales, el más estricto).
- `myl/engine/efectos.py`: verbo `limitar_botar_desterrar_castillo`.
- `myl/engine/costes.py`: el cupo hace impagables los costes de Botar/Desterrar
  de Castillo que no caben, y el Botar de coste consume cupo.
- `myl/engine/filtros.py`: `talisman_o_totem_coste_2_o_mas`.
- No se toca `GameState.mover`. Por tocar `myl/engine/*`, daño, movimiento y
  costes se ejecuta **L4**.

## Implementacion

- **#1099**: dos modos; modo 1 (Aliado −3, debe bloquear, robar) y modo 2
  (Furia a los Aliados actuales + tope 10).
- **#1212**: activada de Vigilia que paga la propia carta y busca un
  Talismán/Tótem de coste 2+ con −1; tope continuo 15; Indestructible mientras
  bloquean.
- Decisiones: `DRACULA_DECISIONES.md` (lote 124) y AMB-277…AMB-285.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_124
  Ran 27 tests ... OK

dirigidas (lote 123, costes, botar, desterrar, combate, continuas,
programas, catalogo, cobertura)
  test_lote_dracula_123 20 OK
  test_costes           242 aserciones, 0 fallos
  test_cartas_botar_nivel1 7 OK
  test_desterrar        78 aserciones, 0 fallos
  test_combate_eventos  29 OK
  test_continuas_ampliadas 34 OK
  test_programas        2701 aserciones, 0 fallos
  test_catalogo_fragmentos 10 OK
  test_dracula_cobertura 6 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 222 | parciales 1 | pendientes 17
  Clausulas: 485 | tests: 1460
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.
```

python tests/run_all.py --perfil lote --jobs 6
  445/445 suites | pared 339,0 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  446/446 suites | pared 1699,5 s (EXIT=0)
```

L4 obligatoria por tocar dano, movimiento y costes. Avisos de tiempos por carga: en solitario `partidas_forzadas` mide 4,4 s (igual que su baseline) al cerrar el lote 125, sin regresion atribuible.

## Estado del catalogo

- **222/240 completas**, **1 parcial** (#1206) y **17 pendientes**.
- 485 clausulas, 1460 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1099, #1212)
- `myl/engine/zones.py`, `state.py`, `game.py`, `continuas.py`, `efectos.py`,
  `costes.py`, `filtros.py`
- `tests/test_lote_dracula_124.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_124.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
