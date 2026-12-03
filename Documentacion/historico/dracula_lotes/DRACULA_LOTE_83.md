# Lote 83 de Drácula — Linaje Maldito

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1202 | Linaje Maldito | 3 | 11 |

Balance: **1 completa nueva**, **3 cláusulas** y **11 pruebas** en
`tests/test_lote_dracula_83.py`, con **un cambio de motor acotado**.

## Implementación

- **Tirada y ramas:** `tirar_dados` (1d6) + constructor `si` con la condición
  nueva `dados_paridad` (`par`/`impar`), que lee el último `tirar_dados` de la
  misma resolución.
- **Par:** `suprimir_dano` de combate con `vigencia="inicio_turno_propio"` y
  `desterrar` de las cuatro primeras cartas del Castillo rival
  (`zonas=["tope_castillo"]`, `a="rival"`); si hay menos de cuatro, Destierra
  las disponibles.
- **Impar:** `suprimir_dano` de daño directo con la misma vigencia; hasta dos
  Aliados de cualquier lado ganan +2 de Fuerza por el turno
  (`modificar_fuerza`) y Furia indefinida (`conceder_keyword`,
  `duracion="permanente"`, DAR 7.5).
- **Duda registrada:** el motor captura los objetivos en el Paso A, así que la
  ranura del buff (`minimo: 0`) se ofrece antes de conocer la paridad; si sale
  par no se aplica. Ver `DRACULA_DECISIONES.md`, lote 83.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_83
  Ran 11 tests ... OK

Dirigidas (83 y 82, terreno y cobertura)
  Ran 32 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 179 completas | 0 parciales | 61 pendientes
  374 cláusulas | 879 tests
  0 completas sin test por cláusula | 0 textos divergentes
  Manifiesto al día.

python tests/run_all.py --perfil nuevo --jobs 6
  85/85 suites | pared 3,2 s
```

```text
python tests/run_all.py --perfil lote --jobs 6
  400/400 suites | pared 317,1 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  401/401 suites | pared 1549,1 s (EXIT=0)
```

L4 obligatoria por el cambio en `myl/engine/condiciones.py`. Avisos de tiempos
por carga; en solitario `partidas_forzadas` 4,6 s, `paso_d` 20,6 s y
`f3_cierre` 66,6 s (baseline 99,6 s), sin regresión funcional.
