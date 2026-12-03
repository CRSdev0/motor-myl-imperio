# Lote 96 de Drácula — Retrato de la Condesa

**Fecha:** 2026-11-23
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas | Estado |
|---:|---|---:|---:|---|
| 1206 | Retrato de la Condesa | 3 | 23 | **Parcial** |

Balance: **1 parcial nueva**, **3 cláusulas** y **23 pruebas** en
`tests/test_lote_dracula_96.py`, con **cambio de motor acotado**.

## Implementación

- Oro sin coste: al entrar en la Reserva busca un Oro en el Castillo propio y
  lo pone en la Mano (admite fallo voluntario por ser zona privada).
- Los jugadores no pueden ganar el control de cartas de las que no sean dueño
  (restricción de jugador copiada de #1146; recuperar lo propio se permite).
- Protección plena del controlador frente a efectos oponentes mientras el
  Retrato esté en juego (Botar/Descartar/Robar forzado/Mirar Mano/Desterrar de
  Mano). **Parcial:** el pago alternativo «Desterrar una carta del tope de su
  Castillo» no está modelado; misma desviación conservadora que #254/#292
  (AMB-175/AMB-205).
- Motor: `_proteccion_jugador_omite` consulta restricciones continuas de
  jugador; precedencia `controlador_fuente_capturado` → `controlador_previo` →
  `en_curso` → `fuente`; `desterrar` con `cada_jugador: true` sin `a` se trata
  como paso a ambos jugadores. Se eliminó la definición duplicada muerta.
- Limitaciones de la protección: no cubre restricciones continuas de acción
  del oponente (#1213), `mirar de: "elegir"` (#1108) ni búsquedas con Castillo
  elegido al resolver.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_96
  Ran 23 tests ... OK

python -B -m unittest tests.test_lote_dracula_96 tests.test_programas \
    tests.test_catalogo_fragmentos tests.test_costes \
    tests.test_dracula_cobertura tests.test_dracula_terreno
  Ran 47 tests ... OK
  2701 aserciones, 0 fallos
  242 aserciones, 0 fallos (costes)

Suites de protección (#274, verificación fc274ea, Matusalén, Garras)
  Ran 61 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 192 | parciales 1 | pendientes 47
  Clausulas: 411 | tests: 1043
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  98/98 suites | pared 3,5 s

python tests/run_all.py --perfil lote --jobs 6
  413/413 suites | pared 348,4 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  414/414 suites | pared 1662,6 s (EXIT=0)
```

L4 obligatoria por los cambios en `myl/engine/game.py`. Los avisos de tiempos
fueron por carga; en solitario quedan en baseline `determinismo_hashseed`
103,7 s (116,8 s), `robustez_f1` 203,6 s (207,0 s), `jugar_cartas` 14,7 s,
`paso_d` 20,9 s, `batalla` 51,6 s y `verificacion_fc274ea` 14,2 s.
