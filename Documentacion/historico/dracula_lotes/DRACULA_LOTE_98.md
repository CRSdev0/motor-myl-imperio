# Lote 98 de Drácula — Núcleo: Oro `jugar_o_activar`

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Alcance

Conectar la acción de Oro `jugar_o_activar` en la ruta de activación y cerrar
#1042 Los Altos Solomonari. Sin cambios de catálogo de cartas (solo el estado
de #1042, que pasa a completa).

## Implementación

- `RestriccionOroVirtual` admite `jugar_o_activar`; `compatible(..., accion)`
  separa jugar/activar. `serializar` emite la acción real.
- Propagación de `accion` por planes, créditos, Subir/Poner, consulta, oferta,
  elección de créditos y cobro.
- Helper `_contexto_oro_activacion(inst)` (tipo de la fuente + `"activar"`);
  aplicado en `_evaluar_activacion`, `_activar_habilidad_en_marco` y
  `_acciones_habilidad_activada`.
- Los créditos `jugar_carta` existentes siguen rechazados en activaciones.

## Cierre de #1042

El ETB genera un Oro `jugar_o_activar` (Aliados/Tótems). Se prueba jugar un
Aliado con el crédito, activar un Tótem (#1033) con el crédito, que no paga un
Talismán ni otro tipo, y que un crédito `jugar_carta` no paga activaciones.

## Verificación

```text
python -B -m unittest tests.test_oro_jugar_o_activar tests.test_lote_dracula_97
  Ran 18 tests ... OK

python -B -m unittest [núcleo Oro, costes, activación, programas, catálogo]
  Ran 201 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)
  54 aserciones, 0 fallos (límite de activación)

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 193 | parciales 1 | pendientes 46
  Clausulas: 417 | tests: 1055
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  99/99 suites | pared 3,7 s

python tests/run_all.py --perfil lote --jobs 6
  415/415 suites | pared 323,1 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  416/416 suites | pared 1843,9 s (EXIT=0)
```

L4 obligatoria por el cambio de núcleo. Los avisos de tiempos fueron por
carga; en solitario quedan en baseline `determinismo_hashseed` 117,4 s,
`robustez_f1` 228,8 s, `batalla` 59,1 s, `paso_d` 24,0 s y `f3_cierre` 75,0 s.
