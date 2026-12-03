# Lote 62 de Drácula — Milena

**Fecha:** 2026-11-22
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1184 | Milena | 3 | 10 |

Balance: **1 completa nueva**, **3 cláusulas** y **10 pruebas** en
`tests/test_lote_dracula_62.py`, con **un cambio de motor acotado**.

## Implementación

- **Activada 1/turno:** `jugar` un Arma de Mano o Cementerio con
  `reduccion_coste: {cantidad: 1, minimo: 0}`.
- **Aura de Furia:** `portando_arma: true` + `furia_ajena: false` → Furia.
- **Aura de Imbloqueable:** `portando_arma: true` + `furia_ajena: true` →
  Imbloqueable.
- **Motor:** nuevo filtro de aura `furia_ajena` y contexto
  `_furia_ajena_orden` en `auras_que_afectan`. Calcula la Furia de fuentes
  anteriores en el orden de entrada (DAR 7.4), excluyendo la propia aura y las
  posteriores. Si una copia no tiene `orden_entrada` (fixtures), usa el UID.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_62
  Ran 10 tests ... OK

Dirigidas (lotes 62 y 61, terreno y cobertura)
  Ran 33 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 153 completas | 0 parciales | 87 pendientes
  321 cláusulas | 687 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.
```

```text
python tests/run_all.py --perfil nuevo --jobs 6
  64/64 suites | pared 2,0 s

python tests/run_all.py --perfil lote --jobs 6
  379/379 suites | pared 315,0 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  380/380 suites | suma 2391,9 s | pared 1486,4 s (EXIT=0)
```

L4 obligatoria por el cambio en `myl/engine/continuas.py`. Aviso de tiempos
en `partidas_forzadas` (+43 % sobre 5,2 s), sin fallos.
