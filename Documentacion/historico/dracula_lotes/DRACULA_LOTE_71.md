# Lote 71 de Drácula — Muñeco Vudú

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1227 | Muñeco Vudú | 4 | 9 |

Balance: **1 completa nueva**, **4 cláusulas** y **9 pruebas** en
`tests/test_lote_dracula_71.py`, con **cambios de motor acotados**.

## Implementación

- **Vigilia + Furia:** activada con `momentos: ["vigilia_propia"]`, condición
  `controlas_al_menos` de Aliado con `filtro: {"tipo": "con_furia"}` y coste
  `pagar` la propia carta (`fuente: true`).
- **Mirar y barajar:** `mirar` la Mano rival completa (privado) y `barajar`
  con `objetivo: "mano_rival"` y el nuevo filtro `talisman_o_totem`; la carta
  va al Castillo de su dueño.
- **Inmunidad:** `inmunidades: ["cancelar", "prevenir"]` en la activada.
- **Segunda habilidad:** en tu Vigilia, una vez por turno, un Aliado de
  cualquier lado gana 2 de Fuerza `permanente` (precedente de #1067 Elijah).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_71
  Ran 9 tests ... OK

Dirigidas (lotes 71 y 70, terreno y cobertura)
  Ran 29 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 165 completas | 0 parciales | 75 pendientes
  344 cláusulas | 771 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  73/73 suites | pared 2,8 s

python tests/run_all.py --perfil lote --jobs 6
  388/388 suites | pared 348,7 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  389/389 suites | pared 1762,8 s (EXIT=0)
```

L4 obligatoria por el cambio en `myl/engine/filtros.py`. Avisos de tiempos por
carga; en solitario `partidas_forzadas` 4,6 s, `paso_d` 20,6 s, `f3_cierre`
67,1 s y `fuzz` 19,0 s, en baseline o por debajo, sin regresi?n funcional.
