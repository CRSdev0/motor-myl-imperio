# Lote 115 de Dracula - Mordida de Vampiro

**Fecha:** 2026-11-24
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Clausulas impresas | Pruebas |
|---:|---|---:|---:|
| 1015 | Mordida de Vampiro | 4 | 17 |

Balance: **1 completa nueva**, **17 pruebas** y un **cambio de nucleo
pequeno** en `buscar_castillo`.

## Cambio de nucleo

- `myl/engine/efectos.py`: `buscar_castillo` admite `nombre_de_paso`
  (`{"paso": clave}`): busca una copia por el NOMBRE de la carta movida por el
  paso registrado y excluye la propia carta (AMB-060). Se combina con el
  `filtro` declarado.
- `myl/engine/filtros.py`: filtro `copia_de_mordida_de_vampiro` (copia por
  nombre).
- Por tocar `myl/engine/*` se ejecuta **L4**.

## Implementacion

- **Destierro al jugarse**: `destino_final: "destierro"`.
- **Baraja o Destierra una carta de coste 2 o menos**: cuatro modos de Paso A
  (Barajar/Destierra × Castillo propio/rival), porque CP-081 prohibe
  `elegir_entre` del controlador en un Talisman.
- **Busca una copia de esa carta y la destierra**: `buscar` con
  `nombre_de_paso` sobre el paso registrado y `origenes` con los dos Castillos.
- **Fondo**: `desterrar` del `fondo_castillo` elegido, `n = 1 +` otras
  Mordidas en el Destierro propio.
- Decisiones: `DRACULA_DECISIONES.md` (lote 115) y AMB-233…AMB-237.

## Verificacion

```text
python -B -m unittest tests.test_lote_dracula_115
  Ran 17 tests ... OK

dirigidas (programas, catalogo, costes, cobertura, auditoria_buscar)
  test_programas         2701 aserciones, 0 fallos
  test_catalogo_fragmentos  10 OK
  test_costes            242 aserciones, 0 fallos
  test_dracula_cobertura 6 OK
  test_auditoria_buscar  49 OK

python -B tools/manifiesto_cobertura_dracula.py --check-actualizado
  Dracula: 240 cartas | completas 212 | parciales 1 | pendientes 27
  Clausulas: 457 | tests: 1310
  completas sin test por clausula: 0 | textos divergentes: 0
  Manifiesto al dia.
```

python tests/run_all.py --perfil lote --jobs 6
  436/436 suites | pared 358,6 s (EXIT=0)

python tests/run_all.py --perfil completo --jobs 10
  437/437 suites | pared 1531,9 s (EXIT=0)
```

L4 obligatoria por tocar `myl/engine/*` y `buscar_castillo`. Avisos de tiempos por carga; en solitario: `partidas_forzadas` 4,3 s, `verificacion_fc274ea` 13,2 s y `jugar_cartas` 16,0 s.

## Estado del catalogo

- **212/240 completas**, **1 parcial** (#1206) y **27 pendientes**.
- 457 clausulas, 1310 pruebas, 0 completas sin test por clausula y 0 textos
  divergentes.

## Ficheros del lote

- `datos/programas_dracula/dracula.json` (#1015)
- `myl/engine/efectos.py`
- `myl/engine/filtros.py`
- `tests/test_lote_dracula_115.py`
- `tests/run_all.py`
- `Documentacion/jugabilidad/DRACULA_DECISIONES.md`
- `Documentacion/jugabilidad/AMBIGUEDADES_Y_DEFAULTS.md`
- `Documentacion/jugabilidad/DRACULA_COBERTURA.{json,md}`
- `Documentacion/jugabilidad/DRACULA_LOTE_115.md`
- `Documentacion/TRASPASO_ARQUITECTO.md`
