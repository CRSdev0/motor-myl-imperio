# Auditoria de hallazgos R01 / R11 / R16 y no determinismo del auditor

Resultado: los tres hallazgos y el no determinismo eran **defectos de la
herramienta (`tools/auditar_partidas.py`)**, no del motor. No se cambio codigo
del motor. Sin dudas reglamentarias abiertas.

## No determinismo
- Causa: `bot_aleatorio` (`myl/bot/__init__.py`) usa el `random` GLOBAL sin
  semilla; el auditor lo usaba en las partidas pares. Variaba incluso con
  `PYTHONHASHSEED` fijo (0 y 0 daban 18 y 21 hallazgos en 150 partidas).
- `tests/test_regresion.py` reporta 80/80 porque su prueba de determinismo usa
  un bot de primera accion (`acc[0]`), no `bot_aleatorio`: no ejercita el azar.
- Descartado el motor: el log completo (tipo, jugador, datos) de 24 partidas
  es identico con `PYTHONHASHSEED` = 0, 1, 12345 y aleatorio.
- Correccion: bot sembrado por partida (`random.Random(7_000_000 + s)`) y la
  partida se extrajo a `jugar_partida(s)` para poder reproducir una semilla.
- Prueba: `tests/test_determinismo_hashseed.py` (roja al volver a
  `random.choice` global: 12/24 partidas difieren por subproceso; verde ahora).

## R01 (evento tras `fin`)
- Escenarios: semillas del auditor 1, 10, 206 (`programa_interrumpido`,
  `etb_efecto`, `carta_jugada`, `oro_turno_puesto`) y 276 (`mostrar_resuelto`).
- Causa: la derrota se fija en mitad de una resolucion y el motor termina de
  escribir esa misma resolucion en el mismo punto de control (turno, tp);
  `programa_interrumpido` esta exigido por `tests/test_programas.py`. No hay
  jugadas nuevas. (Observacion cosmetica, no corregida: se registra dos veces,
  con paso 1 de 1, por el anidamiento `_aplicar_lista`/`aplicar_programa`.)
- Correccion: R01 ahora marca `accion`, `inicio_turno`, `fin_turno`,
  `inicio_vigilia`, `declarar_*`, `agrupar`, o cualquier evento en otro
  (turno, tp) posterior a `fin`. Antes enmascaraba tras el primer evento.

## R11 (Indestructible destruido)
- Escenario: semilla 9 (tambien 82, 93, 103). Alicia en Wonderland (uid 5) fue
  Indestructible en los turnos 6-7 por el aura de Libro de Enoc (Oro Pagado);
  en el turno 13 el Libro estaba en Reserva (la Agrupacion devuelve los Oros) y
  la destruccion en combate es correcta.
- Causa: el auditor trataba el evento `indestructible` como permanente.
- Correccion: la marca se limpia en `inicio_turno` y cuando sale una carta de
  Oro Pagado o Linea de Apoyo (fuentes de auras).

## R16 (motivo de fin)
- Causa: la lista blanca omitia motivos que el motor emite legitimamente
  (`state.py`, `costes.py`, `game.py`): `castillo_vacio_al_mirar`,
  `castillo_vacio_por_botar_como_coste`, `castillo_vacio_por_desterrar`.
- Correccion: constante `MOTIVOS_FIN` con los seis motivos reales.

## Pruebas y resultados
- `tests/test_auditor.py`: nuevos casos R01/R11/R16 y 8 partidas reales
  (67 aserciones). `tests/test_determinismo_hashseed.py` registrado en
  `tests/run_all.py`.
- Auditor, 1500 partidas, sin hallazgos y reproducible.
