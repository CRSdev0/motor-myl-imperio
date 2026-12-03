# Lote 24 de Drácula — Fortaleza Hoshi

**Fecha:** 2026-11-21
**Rama:** `edicion-dracula`

## Carta

| # | Carta | Cláusulas | Pruebas |
|---:|---|---:|---:|
| 1226 | Fortaleza Hoshi | 2 | 6 |

Balance: **#1226 pasa de parcial a completa**, **2 cláusulas** y **6 pruebas**
`test_c1226_*` en `tests/test_lote_dracula_25.py`.

## Cambios de motor (`myl/engine/efectos.py`)

- `mostrar` admite `distinto: "nombre"` en `requisitos`: dos cartas del mismo
  nombre no pueden cubrir dos plazas del mismo grupo.
- `mostrar` admite `destino: "castillo"`: revela las cartas y las deja en el
  Castillo; el cierre baraja el mazo como en cualquier Mostrar. Sirve para
  «muéstralas y juégalas» sin pasar por la Mano.
- `buscar` admite `de_mostradas: true`: restringe las candidatas al conjunto
  que dejó `mostrar(deja_referencia_conjunto=True)`, exige un único origen de
  Castillo y, si no hay selección explícita, juega exactamente esas cartas.
  Así el paso siguiente juega **desde el Castillo** con el pipeline común de
  Buscar/Jugar (ETB, ventanas y continuaciones incluidas).

## Programa

- ETB: `mostrar` con `requisitos` de 2 Tótems de coste ≤ 2, `distinto:
  "nombre"`, `destino: "castillo"` y `deja_referencia_conjunto`; después
  `buscar` con `destino: "jugar"`, `de_mostradas`, `autorizar_jugar_desde_origen`
  y `sin_pagar_coste_impreso`.
- Activada: elige Castillo propio o rival y Destierra N del tope, con N =
  Tótems que controlas. Se conserva la implementación previa.

## Verificación

```text
python -B -m unittest tests.test_lote_dracula_25
  Ran 6 tests ... OK

python -B -m unittest tests.test_mostrar tests.test_mostrar_auditoria tests.test_buscar_jugar tests.test_buscar_jugar_armas tests.test_buscar_jugar_talismanes tests.test_auditoria_buscar
  Ran 232 tests ... OK

python -B -m unittest tests.test_lote_dracula_17 tests.test_lote_dracula_25
  Ran 12 tests ... OK

python tests/run_all.py --perfil completo --jobs 10
  343/343 suites | suma 2204,5 s | pared 1370,5 s

python tools/manifiesto_cobertura_dracula.py --check-actualizado
  240 cartas | 89 completas | 1 parcial | 150 pendientes
  178 cláusulas | 315 tests | 0 completas sin test por cláusula
  0 textos divergentes
```

La primera L4 dio 342/343 porque `test_lote_dracula_17` seguía exigiendo
`completo_carta=False` para #1226; se actualizó la expectativa sin retirar
pruebas y la pasada final quedó 343/343 con regresión, robustez, fuzz y
determinismo verdes.
