# Lote 39 de Drácula — protección por fuente, Reserva y costes mostrados

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1032 | Estaca y Martillo | 3 | 5 |
| 1221 | Bastón de la Bestia | 2 | 5 |
| 1079 | Miedo en Whitby | 1 | 2 |

Balance: **3 completas nuevas**, **6 cláusulas** y **12 pruebas** en
`tests/test_lote_dracula_40.py`.

## Cambios de motor

- `continuas.py`: `fuentes_bloqueadas` admite `aliado_oponente` (solo efectos
  cuya fuente sea un Aliado del rival).
- `condiciones.py`: `carta_en_zona` admite `negar`; nueva condición
  `mostradas_cumplen` (filtro, cantidad y atributo distinto sobre las cartas
  mostradas).
- `game.py`: `cancelar_ataque` acepta referencias de objetivo del Paso A.
- `efectos.py`: fórmulas `coste_max_mostradas` y `coste_min_mostradas`.

## Cartas

- **#1032 Estaca y Martillo:** jugable al comienzo de cualquier Fase o en
  Guerra; el portador gana 2 de Fuerza y no puede ser afectado por Aliados
  oponentes; una vez por turno baraja un Aliado de coste 2 o menos o busca una
  carta no Talismán del Castillo a la mano.
- **#1221 Bastón de la Bestia:** una vez por turno paga un Oro para subir un
  Aliado o Tótem del Cementerio a la mano. En Guerra, sin Oros en Reserva,
  descarta una carta para cancelar un ataque o dar +1 a hasta tres Aliados.
- **#1079 Miedo en Whitby:** el oponente muestra del tope de su Castillo hasta
  dos Aliados de distinto coste; Bota el mayor coste y el jugador del Talismán
  Roba el menor. Si no aparecen dos Aliados de distinto coste, no hay Botar ni
  Robar.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_40
  Ran 12 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 123 completas | 0 parciales | 117 pendientes
  254 cláusulas | 466 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
  42/42 suites | pared 2,6 s

python tests/run_all.py --perfil lote --jobs 6
  357/357 suites | pared 321,6 s (EXIT=0)
```

La primera L3 falló 16 suites por un `UnboundLocalError` de `CardType` en
`_resolver_cantidad_dinamica`; se corrigió con un alias local y la segunda L3
quedó verde. **L4 obligatoria por cambios en `myl/engine/*`.** Resultado final: **358/358
suites**, EXIT=0, pared **1495,2 s** (suma 2382,7 s).
