# Lote 22 de Drácula — Las Novias de Drácula

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1071 | Las Novias de Drácula | 3 | 6 |

Balance: **1 completa nueva**, **3 cláusulas** y **6 pruebas**
`test_c1071_*` en `tests/test_lote_dracula_23.py`.

## Cambio de motor

- `myl/engine/filtros.py`: `nombre_dracula` (el nombre contiene la raíz
  «Drácula») y `nombre_las_novias` (nombre exacto). El primero no es una raza
  ni un arquetipo de la base de Ángeles y Demonios: se interpreta como
  concordancia literal del nombre, tal como el texto de la carta.

## Decisiones

- «Cuando entra en juego o ataca»: disparadores separados (`etb` para el
  Destierro del fondo, `ataque` para el mismo efecto, y otro `etb` para la
  búsqueda). El Castillo se elige entre propio y rival con `elegir_entre`,
  siguiendo #0092 Samael.
- «Busca una carta Drácula»: filtro por nombre con la raíz «Drácula»; incluye
  El Conde, Castillo, Prisionero y Las Novias.
- «Si es Las Novias, juégala sin pagar su coste»: `registro_pasos` + `buscar` a
  la Mano + `carta_cumple` + `jugar` con `sin_coste`, el mismo contrato que
  #0271 Eva.
- Si el Castillo elegido no tiene cartas, el Destierro no hace nada y el resto
  del efecto continúa (Anexo 2).

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_23
  Ran 6 tests ... OK

python -B -m unittest tests.test_lote_dracula_23 tests.test_filtros tests.test_catalogo_fragmentos tests.test_dracula_terreno tests.test_dracula_cobertura
  Ran 30 tests ... OK
  243 aserciones, 0 fallos

python tests/run_all.py --perfil completo --jobs 10
  341/341 suites | suma 2268,8 s | pared 1390,0 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 87 completas | 2 parciales | 151 pendientes
  175 cláusulas | 302 tests | 0 completas sin test por cláusula
  0 textos divergentes
  Manifiesto al dia.
```

**L4 obligatoria por cambio en `myl/engine/filtros.py`.** Sin regresiones, con
regresión, robustez, fuzz y determinismo verdes.
