# Lote 97 de Drácula — Los Altos Solomonari

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas | Estado |
|---:|---|---:|---:|---|
| 1042 | Los Altos Solomonari | 3 | 9 | **Parcial** |

Balance: **1 parcial nueva**, **3 cláusulas** y **9 pruebas** en
`tests/test_lote_dracula_97.py`, sin cambios de motor (solo datos y pruebas).

## Implementación

- ETB: genera un Oro virtual restringido a **jugar** Aliados/Tótems
  (`accion: "jugar_carta"`). **Parcial:** falta el Oro para **activar**
  habilidades de Aliados/Tótems; requiere `jugar_o_activar` y el cableado de
  la ruta de activaciones (~16 puntos), diferido a un sub-lote de núcleo.
- Salida: busca un Tótem en el Castillo propio y lo pone en la Mano o en el
  Destierro (elección; fallo voluntario por zona privada).
- Continua: los demás Aliados y Tótems del controlador no pueden ser
  convertidos ni cambiar de controlador (cuatro restricciones con
  `excluye_fuente`; cesan al salir/perder la habilidad).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_97
  Ran 9 tests ... OK

python -B -m unittest tests.test_lote_dracula_97 tests.test_programas \
    tests.test_catalogo_fragmentos tests.test_costes \
    tests.test_dracula_cobertura tests.test_dracula_terreno
  Ran 33 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 192 | parciales 2 | pendientes 46
  Clausulas: 417 | tests: 1052
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  99/99 suites | pared 3,8 s

python tests/run_all.py --perfil lote --jobs 6
  414/414 suites | pared 370,6 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  415/415 suites | pared 1563,1 s (EXIT=0)
```

L4 al cierre del lote (datos y pruebas, sin cambios de motor). Los avisos de
tiempos fueron por carga; en solitario quedan en baseline `partidas_forzadas`
4,3 s, `verificacion_fc274ea` 13,2 s, `jugar_cartas` 14,6 s y `paso_d` 20,2 s.

> **Nota (lote 98):** #1042 se cerró al conectar la acción de Oro
> `jugar_o_activar`. El estado actual del catálogo es **completa**; esta
> verificación es la del cierre parcial histórico.
