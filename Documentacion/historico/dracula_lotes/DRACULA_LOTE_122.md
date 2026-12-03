# Lote 122 de Dracula - Capitán del Demeter

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1054 | Capitán del Demeter | 3 | 14 |

Balance: **1 completa nueva**, **14 pruebas** y un **cambio de nucleo
acotado** en `mostrar` y el historial.

## Cambio de nucleo

- `myl/engine/efectos.py`:
  - `mostrar` admite `al_azar` (solo Mano, sin `todas`/`seleccion`/
    `requisitos`; muestreo sin reemplazo con el RNG de la partida);
  - verbo `prohibir_jugar_mostradas` (prohibición por nombre hasta tu próximo
    turno en el almacén persistente existente).
- `myl/engine/state.py`: `turno_historial` admite el scope `anterior`
  (turno global previo).
- `myl/engine/condiciones.py`: valida `turno: "anterior"` en `historial`.
- Por tocar `myl/engine/*` se ejecuta **L4**.

## Implementacion

- **Furia** impresa.
- **Reduce su coste en 1 Oro** si controlas o jugaste Armas desde tu turno
  anterior (condición `alguna` con los tres ámbitos).
- **Al entrar o atacar**: el oponente muestra 2 cartas al azar de su Mano y no
  puede jugarlas hasta tu próximo turno (prohibición por nombre, AMB-266).
- Decisiones: `DRACULA_DECISIONES.md` (lote 122) y AMB-265…AMB-269.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_122
  Ran 14 tests ... OK

dirigidas (mostrar, nombrar, costes, programas, catalogo, cobertura)
  test_mostrar           74 aserciones, 0 fallos
  test_nombrar           26 OK
  test_costes            242 aserciones, 0 fallos
  test_programas         2701 aserciones, 0 fallos
  test_catalogo_fragmentos 10 OK
  test_dracula_cobertura 6 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 219 | parciales 1 | pendientes 20
  Clausulas: 478 | tests: 1413
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.
```

python tests/run_all.py --perfil lote --jobs 6
  443/443 suites | pared 323,0 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  444/444 suites | pared 1799,6 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*`. La ejecucion registro 39 avisos de
tiempos con incrementos anomalos en suites pequenas (hasta +665 %); la causa
fue contencion de CPU por procesos de validacion del especialista en paralelo
(6 procesos lanzados a las 21:28), no una regresion del lote. No se pudo
obtener un baseline limpio en esa ventana.

## Estado del catalogo

- **219/240 completas**, **1 parcial** (#1206) y **20 pendientes**.
- 478 clausulas, 1413 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1054)
- `myl/engine/efectos.py`
- `myl/engine/state.py`
- `myl/engine/condiciones.py`
- `tests/test_lote_dracula_122.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_122.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
