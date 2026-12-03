# Lote 48 de Drácula — Hija del Caos

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1102 | Hija del Caos | 1 | 6 |

Balance: **1 completa nueva**, **1 cláusula** (con cinco ramas) y **6 pruebas**
en `tests/test_lote_dracula_49.py`.

## Cambios de motor (`myl/engine/*`)

- **Verbo `barajar_castillo`**: reordena el Castillo sin mover cartas
  (`state.barajar_castillo`), con `de: propio|rival`. Cubre «Baraja tu Castillo».
- **`poner_en_oro_pagado` con `desde: "mostradas"`**: restringe las candidatas
  a `game._referencia_mostradas` y usa la Mano, de modo que mueve exactamente
  la carta que el `mostrar` anterior puso en la Mano.
- **`mostrar` desde Castillo con `deja_referencia`**: ahora fija
  `_referencia_mostrada` igual que la rama de Mano, para que `coste_mostrada`
  funcione al mostrar del tope del Castillo.

## Carta

- Baraja tu Castillo y muestra la primera carta, que va a tu Mano.
- Si es un **Oro**, va a tu Oro Pagado.
- Si es de **coste 2 o menos**, robas tantas cartas como su coste.
- Si es de **coste 3 o más**, tu oponente destierra tantas cartas del tope de su
  Castillo como su coste.
- El Talismán se resuelve a su destino normal (Cementerio).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_49
  Ran 6 tests ... OK

Dirigidas (lotes 49, 48, 47, terreno y cobertura)
  Ran 36 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 140 completas | 0 parciales | 100 pendientes
  293 cláusulas | 576 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
python tests/run_all.py --perfil lote --jobs 6
  366/366 suites | pared 332,5 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  367/367 suites | pared 1450,3 s (EXIT=0)
  (aviso de tiempos: paso_d +22 %, sin fallos)
```

L4 obligatoria por tocar `myl/engine/*`.
