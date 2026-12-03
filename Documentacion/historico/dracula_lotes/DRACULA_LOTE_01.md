# Lote 0 de Drácula — ocho cartas de calibración

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`
**Alcance:** primera conexión de cartas reales de la edición (sin tocar el
motor ni el catálogo de Ángeles y Demonios).

## Cartas cerradas (8/8)

| # | Carta | Tipo | Cláusulas | Pruebas |
|---:|---|---|---|---:|
| 1164 | Llamar a la Manada | Talismán | Única; roba tres | 3 |
| 1159 | Bola de Fuego | Talismán | destruye carta en juego no Oro | 5 |
| 1165 | Guillatín | Talismán | Única; busca y sube a la mano | 4 |
| 1149 | Sir Persival | Aliado | ETB: baraja Aliado oponente | 4 |
| 1154 | Dragón de Magma | Aliado | ETB: destruye Aliado oponente | 4 |
| 1161 | Favor de la Corte | Talismán | sube carta oponente no Oro a la mano de su dueño | 5 |
| 1158 | Draco Conjurador | Aliado | ETB opcional: busca un Oro | 4 |
| 1162 | Espada Larga | Arma | portador +1 Fuerza; ETB roba dos | 4 |

Total: **9 cláusulas** (1162 cuenta programa + continua) y **35 pruebas**
`test_cNNNN_*` en `tests/test_lote_dracula_01.py`.

## Decisiones interpretativas

Registradas en `Documentacion/jugabilidad/DRACULA_DECISIONES.md`. Las tres
consultas al subagente especialista fueron:

- **#1159:** «en juego» son las cinco zonas de los dos jugadores; objetivo
  obligatorio en el Paso A; sin candidata legal no se juega. Confianza alta.
- **#1165:** el fallo voluntario en Castillo es texto literal del Glosario
  «Buscar» (08:67-70), no una concesión del motor; el Castillo se baraja una
  vez. Confianza alta.
- **#1161:** «oponente» se mide por el controlador y el destino por el dueño;
  una carta propia controlada por el rival es objetivo legal y vuelve a la
  mano de su dueño. Confianza alta (alta-media en el borde de carta robada).

Las respuestas son **criterio del subagente especialista**, no verificación
oficial independiente del DAR.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_01
  Ran 35 tests ... OK

python -B -m unittest tests.test_dracula_terreno tests.test_dracula_cobertura
  Ran 14 tests ... OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Manifiesto al dia.

python tests/run_all.py --perfil nuevo --jobs 6
  3/3 suites | pared 0.4 s

python tests/run_all.py --perfil lote --jobs 6
  318/318 suites | suma 754,8 s | pared 304,7 s
```

Manifiesto: **240 cartas, 8 completas, 232 pendientes, 9 cláusulas, 35 tests,
0 completas sin test por cláusula, 0 textos divergentes**.

No se ejecutó L4: el lote no toca `myl/engine/*` ni cierra una pieza. No hubo
cambios en `myl_vigilantes.sqlite` ni en `datos/programas/`.

## Pendientes

Ninguno en las ocho cartas. El resto del catálogo (232 cartas) sigue con su
`pendiente` genérico y se cubrirá por lotes. Siguiente lote propuesto: cartas
cortas de Oro/Tótem y Talismanes de un solo verbo, manteniendo la consulta al
especialista ante cualquier interacción no escrita.
