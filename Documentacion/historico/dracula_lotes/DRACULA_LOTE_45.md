# Lote 45 de Drácula — coste impreso y Zâna

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Cartas

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1111 | Gusano Rojo | 2 | 6 |
| 1056 | Zmeu Abismal | 2 | 6 |
| 1125 | Ama del Tyn | 2 | 6 |
| 1093 | Zâna | 2 | 6 |

Balance: **4 completas nuevas**, **8 cláusulas** y **24 pruebas** en
`tests/test_lote_dracula_46.py`.

## Cambios de motor (`myl/engine/*`)

- **`solo_coste_impreso` ampliado.** Antes solo rechazaba reducciones de
  efecto. Ahora también:
  - rechaza jugar **gratis** (`sin_coste` y `sin_pagar_coste_impreso`) en
    `_jugar_carta` y `puede_jugar_por_efecto`;
  - ignora **todas** las reducciones en `coste_efectivo` (propias, continuas y
    de efecto), manteniendo aumentos y costes adicionales;
  - bloquea la entrada directa por `poner_en_juego` y por
    `mostrar` con destino `juego`.
- **Filtro `totem_coste_3_o_menos`** (`filtros.py`) para #1125.

## Cartas

- **#1111 Gusano Rojo:** Furia/Imbloqueable; solo entra pagando su coste
  impreso; una vez por turno busca un Oro en un Castillo y lo pone en tu Oro
  Pagado; su daño de combate va al Destierro.
- **#1056 Zmeu Abismal:** Furia; solo entra pagando su coste impreso; ETB
  opcional convierte un Oro en Oro sin habilidad y gana su control; al atacar,
  hasta una carta que no sea Oro pierde su habilidad y es Destruida.
- **#1125 Ama del Tyn:** solo entra pagando su coste impreso; ETB busca un
  Tótem de coste 3 o menos y lo juega sin pagar; los Aliados de coste 1 o menos
  no disparan sus ETB.
- **#1093 Zâna:** observador de `entrada` con `cuando.filtro: "coste_1_o_mas"`,
  una vez por turno y opcional; los jugadores roban una y barajan una de su
  mano; baraja hasta dos de tu Cementerio; los Aliados oponentes pierden 1 de
  Fuerza. Sin primitivas nuevas.

**#1119 No Más Magia queda pendiente**: exige una restricción por carta de
«solo desde tu mano» y un recargo permanente desde el Destierro que el motor no
tiene. No se declara completa.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_46
  Ran 24 tests ... OK

Dirigidas (lotes 44-46, Miguel, batchN, A9, costes, batalla, continuas,
condiciones declarativas, terreno y cobertura)
  EXIT=0

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 137 completas | 0 parciales | 103 pendientes
  287 cláusulas | 554 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
python tests/run_all.py --perfil lote --jobs 6
  363/363 suites | pared 319,9 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  364/364 suites | pared 1418,7 s (EXIT=0)
  (aviso de tiempos: catalogo_fragmentos +202 %, sin fallos)
```

L4 obligatoria por tocar `myl/engine/*`.
