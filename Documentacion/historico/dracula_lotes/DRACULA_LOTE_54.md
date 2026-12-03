# Lote 54 de Drácula — Ajo Protector

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1087 | Ajo Protector | 2 | 9 |

Balance: **1 completa nueva**, **2 cláusulas** y **9 pruebas** en
`tests/test_lote_dracula_55.py`.

## Cambio de motor

- **Protección de habilidad fuera de juego por restricción de otra carta.**
  `_protegida_fuera_de_juego` ahora consulta también las restricciones activas
  con `prohibe: "perder_habilidad"` y `objetivo_zona` (Cementerio/Destierro), no
  solo las declaraciones propias de la carta. Permite «las cartas en tu
  Cementerio no pierden su habilidad» mientras la fuente esté en juego y se
  cumpla su condición.

## Carta

- **Oro Inicial.**
- **Una vez por turno:** baraja tu Castillo, Bota una carta y, si esa carta
  tiene coste 1 o más, Bota tantas cartas como su coste. El registro de pasos
  captura la carta botada y su coste.
- **Con Bestias, Dragones o Sombras:** las cartas de tu Cementerio no pierden
  su habilidad. La protección cesa si dejas de controlar esas razas o si Ajo
  sale del juego.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_55
  Ran 9 tests ... OK

Dirigidas (lotes 55 y 54, continuas, continuas ampliadas, costes,
terreno y cobertura)
  EXIT=0

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 146 completas | 0 parciales | 94 pendientes
  305 cláusulas | 623 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
python tests/run_all.py --perfil lote --jobs 6
  372/372 suites | pared 323,9 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  373/373 suites | pared 1376,6 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*`.
